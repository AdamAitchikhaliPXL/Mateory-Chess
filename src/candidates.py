"""Vergelijk maximaal drie legale zetten met dezelfde zoekopdracht."""
import chess.engine

from .coach import score


def equal_scores(first, other):
    if first["mate"] is not None or other["mate"] is not None:
        return first == other
    return abs(first["cp"] - other["cp"]) <= 20


def candidates(engine, board, ms):
    count = min(3, board.legal_moves.count())
    info = engine.analyse(board, chess.engine.Limit(time=ms / 1000), multipv=count)
    lines = []
    for item in info:
        if not item.get("pv") or "score" not in item:
            continue
        moves = item["pv"][:12]
        value = score(item["score"].white())
        lines.append(dict(san=board.san(moves[0]), score=value, depth=item.get("depth", 0),
                          pv=[m.uci() for m in moves], equal=not lines or equal_scores(lines[0]["score"], value)))
    if not lines:
        raise chess.engine.EngineError("Stockfish gaf geen bruikbare variant.")
    return lines


def verify(engine, board, ms, lines, check_again):
    # Een tweede, langere zoekactie bij een matmelding of net erna.
    if not check_again and lines[0]["score"]["mate"] is None:
        return lines, False
    extra = min(3000, max(120, ms * 2))
    checked = candidates(engine, board, extra)
    first, second = lines[0], checked[0]
    same_move = first["pv"][0] == second["pv"][0]
    same_mate = first["score"]["mate"] is not None and first["score"] == second["score"]
    return checked, same_move and same_mate
