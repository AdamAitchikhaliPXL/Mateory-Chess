from concurrent.futures import CancelledError
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
import time

import chess
import httpx
import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from src import chesscom, jobs
from src.api import app
from src.database import ROOT
from src.pgn import fingerprint, parse_game

SHORT = '[White "Ada"]\n[Black "Bob"]\n\n1.f3 e5 2.g4 Qh4# 0-1'
REQUEST = dict(pgn=SHORT, username="ada", ms=20)


@pytest.fixture
def database(monkeypatch):
    (ROOT / "data").mkdir(exist_ok=True)
    with TemporaryDirectory(dir=ROOT / "data") as folder:
        monkeypatch.setenv("DB_URL", f"sqlite:///{folder}/temporary.db")
        yield


@pytest.fixture
def client(database):
    with TestClient(app) as client:
        yield client


@pytest.mark.parametrize("pgn", [
    "", "1. e4 e5 *", "1. e4 rubbish 1-0", "1. e5 0-1", "1. -- 1-0",
    SHORT + " 1. e4 1-0", SHORT.replace("0-1", "1-0"), SHORT + " {unterminated",
    '[Result "1-0"]\n' + SHORT, '[Variant "Atomic"]\n' + SHORT,
    '[FEN "invalid"]\n1.e4 1-0', '[White "abc]\n1.e4 1-0', " " * 262145,
], ids=lambda pgn: pgn[:32])
def test_bad_input(pgn):
    with pytest.raises(ValueError):
        parse_game(pgn)


def test_annotations_and_duplicate_key():
    game = parse_game(SHORT)
    annotated = SHORT.replace("f3", "f3?! {[%clk 10:00]} (1.e4 (1.d4) e5) $2")
    assert game.end().board().is_checkmate()
    assert fingerprint(game) == fingerprint(parse_game(annotated))


def test_real_games():
    repetition, timeout = [parse_game(Path(__file__).with_name(f"{name}.pgn").read_text())
                           for name in ("repetition", "timeout")]
    assert repetition.end().board().is_repetition(3)
    assert repetition.headers["Result"] == "1/2-1/2"
    assert "herhaling" in repetition.headers["Termination"]
    assert timeout.headers["Result"] == "1-0"
    assert "tijd" in timeout.headers["Termination"]
    assert not timeout.end().board().is_game_over()


def test_special_moves():
    castle = parse_game("1.e4 e5 2.Nf3 Nc6 3.Bb5 a6 4.Ba4 Nf6 5.O-O 1-0")
    assert castle.end().board().king(chess.WHITE) == chess.G1
    ep = parse_game("1.e4 h6 2.e5 d5 3.exd6 1-0")
    assert ep.end().board().piece_at(chess.D5) is None
    promotion = parse_game('[FEN "7k/P7/8/8/8/8/8/K7 w - - 0 1"]\n1.a8=R+ 1-0')
    assert promotion.end().board().piece_type_at(chess.A8) == chess.ROOK
    pat = parse_game('[FEN "7k/5K2/8/5Q2/8/8/8/8 w - - 0 1"]\n1.Qg6 1/2-1/2')
    assert pat.end().board().is_stalemate()


def simulate(game, ms, update, cancelled):
    board = game.board()
    moves = []
    for move in game.mainline_moves():
        row = dict(san=board.san(move), uci=move.uci(), white=board.turn, puzzle=None)
        board.push(move)
        moves.append(dict(**row, fen=board.fen()))
    moves[2].update(puzzle="Blunder verbeteren", pv=["g1h3"])
    update(len(moves), len(moves))
    return moves


def submit(client, **request):
    response = client.post("/api/jobs", json=REQUEST | request)
    assert response.status_code == 200, response.text
    return response.json()


def wait(client, job):
    for _ in range(300):
        status = client.get("/api/jobs/" + job["id"]).json()
        if status["game"] or status["error"]:
            return status
        time.sleep(0.03)
    pytest.fail("Job timeout")


def test_library(database, monkeypatch):
    monkeypatch.setattr(jobs, "run_engine", simulate)
    with TestClient(app) as client:
        assert client.get("/api/games").json() == []
        status = wait(client, submit(client))
        assert status["game"] and not status["error"], status
        assert status["done"] == status["total"]
        assert submit(client)["cached"]
        assert client.post("/api/jobs", json=REQUEST | {"white": False}).status_code == 409
        attempt = dict(game=status["game"], ply=3, correct=False)
        assert client.post("/api/attempts", json=attempt).json() == attempt
        assert client.post("/api/attempts", json=attempt | {"ply": 2}).status_code == 404
        assert wait(client, submit(client, force=True, ms=50))["game"] == status["game"]
    with TestClient(app) as client:
        game, = client.get("/api/games").json()
        assert game["id"] == status["game"] and game["ms"] == 50 and game["white"]
        assert game["moves"][3]["san"] == "Qh4#"
        assert game["moves"][2]["pv"] == ["g1h3"]
        assert client.get("/api/attempts").json() == [attempt]
        assert client.delete(f"/api/games/{game['id']}").is_success
        assert client.get("/api/games").json() == client.get("/api/attempts").json() == []


def test_api_validation(client):
    assert client.get("/api/health").is_success
    assert client.get("/openapi.json").is_success
    assert client.get("/api/jobs/missing").status_code == 404
    assert client.get("/api/games", headers={"Origin": "https://example.com"}).status_code == 403
    assert client.get("/api/games", headers={"Host": "example.com"}).status_code == 400
    assert client.post("/api/jobs", content="bad").status_code == 415
    for extra in [dict(ms=2001), dict(pgn="1. e4 *"), dict(username="unknown"),
                  dict(pgn="x"*262145)]:
        assert client.post("/api/jobs", json=REQUEST | extra).status_code == 422


def test_cancel_and_limit(client, monkeypatch):
    started = Event()

    def hold(game, ms, update, cancelled):
        started.set()
        for _ in range(500):
            if cancelled():
                raise CancelledError
            time.sleep(.01)
        raise TimeoutError

    monkeypatch.setattr(jobs, "run_engine", hold)
    job = submit(client)
    assert started.wait(2)
    assert client.post("/api/jobs", json=REQUEST).status_code == 409
    assert client.delete("/api/jobs/" + job["id"]).is_success
    assert "geannuleerd" in wait(client, job)["error"]
    assert client.get("/api/games").json() == []


def test_engine_failure(client, monkeypatch):
    def missing(*_):
        raise FileNotFoundError

    monkeypatch.setattr(jobs, "run_engine", missing)
    assert "Stockfish" in wait(client, submit(client))["error"]
    assert client.get("/api/games").json() == []


def test_chesscom(monkeypatch):
    calls = []

    def serve(request):
        calls.append(request.url)
        if str(request.url).endswith("archives"):
            return httpx.Response(200, json={"archives": [chesscom.BASE + "ada/games/2026/12"]})
        game = dict(pgn=SHORT, white={"username": "Ada"}, black={"username": "Bob"},
                    end_time=1, rules="chess", url="https://www.chess.com/game/live/1")
        return httpx.Response(200, json={"games": [game, game | {"rules": "atomic"}]})

    original = httpx.Client
    monkeypatch.setattr(chesscom, "_cache", {})
    monkeypatch.setattr(chesscom, "_next_request", 0)
    monkeypatch.setattr(httpx, "Client", lambda **kw: original(transport=httpx.MockTransport(serve), **kw))
    with pytest.raises(HTTPException):
        chesscom.recent("../example.com")
    assert chesscom.recent("ADA")[0]["white"] == "Ada"
    assert len(chesscom.recent("ada")) == 1
    assert len(calls) == 2


def test_stockfish_round_trip(client):
    from src.analysis import engine_path
    try:
        engine_path()
    except FileNotFoundError:
        pytest.skip("Install Stockfish for the full integration test.")
    status = wait(client, submit(client, username="bob"))
    assert not status["error"]
    game, = client.get("/api/games").json()
    assert not game["white"]
    assert game["moves"][-1]["after"]["mate"] == 0
    assert game["moves"][-1]["best"] == "Qh4#"



def test_variation_and_export(client):
    pgn = SHORT.replace("Ada", "=1+2").replace("f3", "f3 {[%clk 00:00:25.5]}")
    status = wait(client, submit(client, pgn=pgn, white=True))
    data = {"game": status["game"], "ply": 0, "moves": ["e2e4"]}
    response = client.post("/api/variation", json=data).json()
    assert len(response["lines"]) == 3
    assert client.post("/api/variation", json=data).json() == response
    for moves in [["0000"], ["e2e5"], ["e2e4"] * 41]:
        assert client.post("/api/variation", json=data | {"moves": moves}).status_code == 422
    assert client.get("/api/games").json()[0]["moves"][0]["san"] == "f3"
    assert client.get("/api/profile").json()["pressure"] == 1
    csv = client.get("/api/export.csv").text
    assert "25.5" in csv and "verlies_cp" in csv
    assert submit(client, pgn='[UTCTime "12:00:00"]\n'+pgn, white=True)["cached"]
    assert client.get("/api/chess/adam?month=2026-99").status_code == 422


def test_backup(database):
    import os
    from backup import copy_database
    from sqlalchemy.engine import make_url
    with TestClient(app) as client:
        wait(client, submit(client))
    path = Path(make_url(os.environ["DB_URL"]).database)
    copy = path.with_name("copy.db")
    assert copy_database(path, copy) == 1
    assert copy_database(copy, path.with_name("restored.db")) == 1
    with pytest.raises(ValueError):
        copy_database(copy, path)
