"""Lokale meting zonder enginezoekactie of wijziging aan de database."""
from pathlib import Path
from statistics import median
from src.openings import headers
from time import perf_counter

from src.pgn import parse_game


def benchmark():
    pgn = Path("tests/repetition.pgn").read_text()
    game = parse_game(pgn)
    headers(game)
    for name, run in [("PGN lezen", lambda: parse_game(pgn)),
                      ("Opening zoeken", lambda: headers(game))]:
        times = []
        for _ in range(50):
            start = perf_counter()
            run()
            times.append((perf_counter() - start) * 1000)
        print(name, round(median(times), 2), "ms mediaan over 50 runs")


if __name__ == "__main__":
    benchmark()
