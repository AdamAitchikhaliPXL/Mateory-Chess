"""Oefen op een eigen CSV zonder de database of de app te veranderen."""
import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean
import sys


def read_moves(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def phase_scores(moves):
    phases = defaultdict(list)
    for move in moves:
        phases[move["fase"]].append(float(move["score"]))
    return {phase: round(mean(scores), 1) for phase, scores in phases.items()}


if __name__ == "__main__":
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/mateory.csv")
    if not path.is_file():
        raise SystemExit("Exporteer via Statistieken en plaats de CSV in data/mateory.csv.")
    moves = read_moves(path)
    print("Aantal eigen zetten", len(moves))
    for phase, score in phase_scores(moves).items():
        print(phase, score)
