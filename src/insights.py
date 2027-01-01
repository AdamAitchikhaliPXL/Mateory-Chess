"""Kleine dataset per eigen zet. Ook bruikbaar zonder Vue."""
from collections import Counter, defaultdict
import csv
from io import StringIO
from statistics import mean

FIELDS = ["partij", "datum", "kleur", "tegenstander", "rating", "uitslag", "tempo", "eco",
          "opening", "halfzet", "zet", "fase", "score", "verlies_cp", "klasse", "patroon",
          "materiaalverlies", "klok", "puzzel", "gemiste_mat"]


def rows(games):
    for game in games:
        h = game["headers"]
        white = game["white"]
        for ply, move in enumerate(game["moves"], 1):
            if move["white"] != white:
                continue
            yield dict(partij=game["id"], datum=h["Date"], kleur="wit" if white else "zwart",
                       tegenstander=h["Black" if white else "White"],
                       rating=h.get("WhiteElo" if white else "BlackElo"),
                       uitslag=h["Result"], tempo=h.get("TimeControl"), eco=h.get("ECO"),
                       opening=h.get("Opening"), halfzet=ply, zet=move["san"], fase=move["phase"],
                       score=move["accuracy"], verlies_cp=move["loss"], klasse=move["label"],
                       patroon=move.get("pattern"), materiaalverlies=move.get("lost"),
                       klok=move.get("clock"), puzzel=move["puzzle"], gemiste_mat=move["missedMate"])


def csv_text(games):
    stream = StringIO()
    writer = csv.DictWriter(stream, fieldnames=FIELDS)
    writer.writeheader()
    for row in rows(games):
        for key, value in row.items():
            # Voorkom dat een spelersnaam als spreadsheetformule wordt uitgevoerd.
            if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
                row[key] = "'" + value
        writer.writerow(row)
    return stream.getvalue()


def profile(games):
    phases = defaultdict(list)
    patterns, tasks = Counter(), Counter()
    clocks, losses = [], []
    missed = 0
    for row in rows(games):
        phases[row["fase"]].append(row["score"])
        if row["puzzel"]:
            tasks[row["puzzel"]] += 1
            if row["patroon"]:
                patterns[row["patroon"]] += 1
        if row["klok"] is not None:
            clocks.append(row["klok"])
        if row["materiaalverlies"] is not None:
            losses.append(row["materiaalverlies"])
        missed += row["gemiste_mat"]
    scores = [{"phase": name, "n": len(values), "score": round(mean(values), 1)}
              for name, values in phases.items()]
    scores.sort(key=lambda item: item["score"])
    plan = [{"category": name, "count": min(n, 5)} for name, n in tasks.most_common(3)]
    return dict(phases=scores, patterns=patterns.most_common(3), plan=plan, missed=missed,
                losses=sum(losses) if losses else None, clocks=len(clocks),
                pressure=sum(seconds < 30 for seconds in clocks))
