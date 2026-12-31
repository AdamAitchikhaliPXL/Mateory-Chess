from concurrent.futures import CancelledError
from pathlib import Path

import chess.engine as ce
import pytest

from src.analysis import analyze, engine_path
from src.coach import chance, classify, score
from src.pgn import parse_game


def cp(value):
    return score(ce.Cp(value))


def test_perspective():
    assert chance(cp(300), False) < 0.5 < chance(cp(300), True)
    for white, end in [(True, -310), (False, 310)]:
        row = classify(cp(0), cp(end), white, False, False)
        assert row["loss"] == 310 and row["label"] == "Blunder"
        assert 0 < row["accuracy"] < 100
        assert classify(cp(end), cp(0), white, False, False)["loss"] == 0
        assert classify(cp(0), cp(end), white, True, False)["accuracy"] == 100


def test_mates():
    assert score(ce.MateGiven)["winner"] == "white"
    assert score(ce.Mate(0))["winner"] == "black"
    mate = score(ce.Mate(-2))
    assert classify(mate, cp(-300), False, False, False)["missedMate"]
    assert classify(cp(-400), mate, True, False, False)["allowedMate"]
    slow = classify(mate, score(ce.Mate(-4)), False, False, False)
    assert slow["delayedMate"] and not slow["missedMate"] and slow["loss"] is None


def test_stop_and_path(monkeypatch):
    monkeypatch.setenv("STOCKFISH_PATH", "nonexistent-file")
    with pytest.raises(FileNotFoundError):
        engine_path()
    with pytest.raises(CancelledError):
        analyze(parse_game("1. e4 1-0"), 50, print, lambda: True)


@pytest.mark.parametrize("name,n,result", [("repetition",101,"1/2-1/2"), ("timeout",63,"1-0")])
def test_regression(name,n,result):
    game = parse_game(Path(f"tests/{name}.pgn").read_text(encoding="utf8"))
    assert game.headers["Result"] == result
    assert game.end().board().is_repetition() == (n == 101)
    try:
        engine_path()
    except FileNotFoundError:
        pytest.skip("Install Stockfish first")
    rows = analyze(game, 60, lambda *_: None, lambda: False)
    assert len(rows) == n
    assert all(a["after"] == b["before"] for a,b in zip(rows, rows[1:]))
    if n == 101:
        assert rows[88]["before"]["mate"] == 2 and rows[88]["best"] == "Qc2+"
        assert rows[88]["puzzle"] == "Mat in 2"
        assert rows[-1]["after"]["cp"] == 0
    else:
        assert any(m["before"]["mate"] for m in rows)
