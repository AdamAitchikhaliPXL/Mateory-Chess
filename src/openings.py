"""Zoek de langste bekende beginreeks uit de lokale CC0-lijst."""
import csv
from functools import lru_cache
from pathlib import Path

import chess


@lru_cache(maxsize=1)
def catalogue():
    entries = {}
    folder = Path(__file__).resolve().parents[1] / "resources/openings"
    for path in sorted(folder.glob("*.tsv")):
        with path.open(encoding="utf-8") as file:
            for row in csv.DictReader(file, delimiter="\t"):
                moves = [token for token in row["pgn"].split() if not token.endswith(".")]
                entries[tuple(moves)] = row["eco"], row["name"]
    return entries


def headers(game):
    result = dict(game.headers)
    if game.board().fen() == chess.STARTING_FEN:
        prefix = []
        board = game.board()
        for move in game.mainline_moves():
            prefix.append(board.san(move))
            board.push(move)
            match = catalogue().get(tuple(prefix))
            if match:
                code, name = match
                if "ECO" not in game.headers:
                    result["ECO"] = code
                if "Opening" not in game.headers:
                    result["Opening"] = name
            if len(prefix) >= 60:
                break
    result.setdefault("Opening", result.get("ECO", "Onbekend"))
    return result
