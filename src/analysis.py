"""One bounded UCI session per game, one search per unique ply."""
from concurrent.futures import CancelledError
from dataclasses import dataclass
from contextlib import contextmanager, suppress
import os
from pathlib import Path
import shutil
import threading

import chess.engine
import chess.pgn

from .candidates import candidates, verify
from .tactics import annotate
from .coach import classify, explain, material, phase, puzzle, score

ROOT = Path(__file__).resolve().parents[1]
SLOT = threading.Lock()


def engine_path() -> str:
    custom = os.getenv("STOCKFISH_PATH")
    if custom:
        path = ROOT / custom
        if not path.is_file():
            raise FileNotFoundError("Controleer STOCKFISH_PATH.")
        return str(path)
    local = ROOT / "engines" / "sf19" / "stockfish" / "stockfish-windows-x86-64-universal.exe"
    if local.is_file():
        return str(local)
    found = shutil.which("stockfish")
    if found:
        return found
    raise FileNotFoundError("Stockfish ontbreekt. Voer install-engine.ps1 uit.")


@contextmanager
def session():
    if not SLOT.acquire(blocking=False):
        raise RuntimeError("Er loopt al een analyse.")
    try:
        engine = chess.engine.SimpleEngine.popen_uci(engine_path(), timeout=12)
        try:
            engine.configure({
                "Threads": max(1, min(int(os.getenv("THREADS", 2)), 8)),
                "Hash": max(16, min(int(os.getenv("HASH_MB", 128)), 512)),
            })
            yield engine
        finally:
            with suppress(chess.engine.EngineError, TimeoutError):
                engine.quit()
            engine.close()
    finally:
        SLOT.release()


def check_engine():
    with session() as engine:
        print(engine.id["name"])


@dataclass
class Position:
    score: dict
    moves: list
    depth: int
    lines: list
    verified: bool


def search(engine, board, ms, check_again=False):
    if board.is_checkmate():
        value = chess.engine.Mate(0) if board.turn else chess.engine.MateGiven
        return Position(score(value), [], 0, [], False)
    if board.is_game_over():
        return Position(score(chess.engine.Cp(0)), [], 0, [], False)
    lines = candidates(engine, board, ms)
    lines, verified = verify(engine, board, ms, lines, check_again)
    first = lines[0]
    moves = [chess.Move.from_uci(uci) for uci in first["pv"]]
    return Position(first["score"], moves, first["depth"], lines, verified)


def describe(board, move, previous, following, repetition):
    before, after = previous.score, following.score
    line, next_line = previous.moves, following.moves
    lines = previous.lines
    white = board.turn
    board.push(move)
    row = dict(lines=lines, verified=previous.verified, fen=board.fen(), material=material(board), white=white,
               uci=move.uci(), before=before, after=after, depth=previous.depth,
               nextDepth=following.depth, pv=[m.uci() for m in line])

    board.pop()
    row.update(best=board.san(line[0]), san=board.san(move), phase=phase(board))
    equivalent = any(c["equal"] and c["pv"][0] == move.uci() for c in lines)
    row.update(classify(before, after, white, board.legal_moves.count() == 1,
                        move == line[0], equivalent))
    row["coach"] = explain(board, move, row, next_line[0] if next_line else None)
    if repetition:
        row["coach"] = "De stelling komt voor de derde keer voor. De partij eindigt in remise. " + row["coach"]
    category = row["puzzle"] = puzzle(board, row, line)
    if category:
        length = 2 * int(category[-1]) - 1 if category.startswith("Mat in ") else 1
        row["puzzlePv"] = row["pv"][:length]
    annotate(board, move, row, line, next_line)
    return row


def analyze(game: chess.pgn.Game, ms: int, progress, cancelled) -> list[dict]:
    moves = list(game.mainline_moves())
    if not 1 <= ms <= 5000 or not 1 <= len(moves) <= 500:
        raise ValueError("Ongeldige analysegrootte.")
    if cancelled():
        raise CancelledError
    board = game.board()
    clocks = [node.clock() for node in game.mainline()]
    results = []
    with session() as engine:
        previous = search(engine, board, ms)
        for i, move in enumerate(moves, 1):
            if cancelled():
                raise CancelledError
            board.push(move)
            repetition = (i == len(moves) and game.headers["Result"] == "1/2-1/2"
                          and board.is_repetition(3))
            if repetition:
                following = Position(score(chess.engine.Cp(0)), [], 0, [], False)
            else:
                following = search(
                    engine, board, ms, previous.score["mate"] is not None)
            if cancelled():
                raise CancelledError
            board.pop()
            row = describe(board, move, previous, following, repetition)
            row["clock"] = clocks[i-1]
            results.append(row)
            board.push(move)
            previous = following
            progress(i, len(moves))
    return results

