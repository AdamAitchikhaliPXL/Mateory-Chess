"""Maak een tijdelijke referentie met de lokale engine, zonder de bibliotheek te openen."""
import json
from pathlib import Path

from src.analysis import analyze
from src.pgn import parse_game


def reference():
    data = {}
    for name in ("repetition", "timeout"):
        game = parse_game(Path(f"tests/{name}.pgn").read_text(encoding="utf-8"))
        rows = analyze(game, 50, lambda *_: None, lambda: False)
        data[name] = rows
        print(name, len(rows))
    Path("data").mkdir(exist_ok=True)
    Path("data/browser-reference.json").write_text(json.dumps(data), encoding="utf-8")


if __name__ == "__main__":
    reference()
