"""One bounded UCI session per game, one search per unique ply."""
from concurrent.futures import CancelledError
from contextlib import contextmanager, suppress
import os
from pathlib import Path
import shutil
import threading

import chess.engine
import chess.pgn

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


def search(engine, board, ms):
    if board.is_checkmate():
        value = chess.engine.Mate(0) if board.turn else chess.engine.MateGiven
        return score(value), [], 0
    if board.is_game_over():
        return score(chess.engine.Cp(0)), [], 0
    info = engine.analyse(board, chess.engine.Limit(time=ms / 1000))
    if not info.get("pv") or "score" not in info:
        raise chess.engine.EngineError("Stockfish gaf geen bruikbare variant.")
    return score(info["score"].white()), info["pv"][:12], info.get("depth", 0)


def analyze(game: chess.pgn.Game, ms: int, progress, cancelled) -> list[dict]:
    moves = list(game.mainline_moves())
    if not 1 <= ms <= 5000 or not 1 <= len(moves) <= 500:
        raise ValueError("Ongeldige analysegrootte.")
    if cancelled():
        raise CancelledError
    board = game.board()
    results = []
    with session() as engine:
        before, line, depth = search(engine, board, ms)
        for i, move in enumerate(moves, 1):
            if cancelled():
                raise CancelledError
            white = board.turn
            board.push(move)
            repetition = (i == len(moves) and game.headers["Result"] == "1/2-1/2"
                          and board.is_repetition(3))
            if repetition:
                after, next_line, next_depth = score(chess.engine.Cp(0)), [], 0
            else:
                after, next_line, next_depth = search(engine, board, ms)
            if cancelled():
                raise CancelledError
            row = dict(fen=board.fen(), material=material(board), white=white,
                       uci=move.uci(), before=before, after=after, depth=depth,
                       nextDepth=next_depth, pv=[m.uci() for m in line])
            board.pop()
            row.update(best=board.san(line[0]), san=board.san(move), phase=phase(board))
            row.update(classify(before, after, white, board.legal_moves.count() == 1,
                                move == line[0]))
            row["coach"] = explain(board, move, row, next_line[0] if next_line else None)
            if repetition:
                row["coach"] = "De stelling komt voor de derde keer voor. De partij eindigt in remise. " + row["coach"]
            category = row["puzzle"] = puzzle(board, row, line)
            if category:
                length = 2 * int(category[-1]) - 1 if category.startswith("Mat in ") else 1
                row["puzzlePv"] = row["pv"][:length]
            results.append(row)
            board.push(move)
            before, line, depth = after, next_line, next_depth
            progress(i, len(moves))
    return results

