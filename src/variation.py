"""Varianten beginnen altijd vanuit een lokaal opgeslagen partij."""
from functools import lru_cache

from fastapi import HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from .analysis import session, search
from .database import Game
from .pgn import parse_game


class Variation(BaseModel):
    game: int
    ply: int = Field(ge=0, le=500)
    moves: list[str] = Field(min_length=1, max_length=40)


@lru_cache(maxsize=128)
def evaluate(pgn, ply, moves):
    game = parse_game(pgn)
    board = game.board()
    played = list(game.mainline_moves())
    if ply > len(played):
        raise ValueError
    for move in played[:ply]:
        board.push(move)
    for uci in moves:
        if board.is_game_over() or len(uci) not in (4, 5) or uci in {"0000", "Z0", "null", "@@@@"}:
            raise ValueError
        board.push_uci(uci)
    with session() as engine:
        result = search(engine, board, 150)
        return dict(score=result.score, depth=result.depth, lines=result.lines, verified=result.verified)


def variation(engine, request):
    with Session(engine) as db:
        game = db.get(Game, request.game)
        if not game:
            raise HTTPException(404, "Partij niet gevonden.")
        pgn = game.pgn
    try:
        return evaluate(pgn, request.ply, tuple(request.moves))
    except ValueError:
        raise HTTPException(422, "Ongeldige variant.") from None
    except (OSError, RuntimeError, TimeoutError):
        raise HTTPException(409, "Stockfish is bezet of niet bereikbaar.") from None
