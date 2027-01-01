"""Maak en controleer lokale SQLite-kopieën. Herstellen schrijft altijd een nieuw bestand."""
import argparse
from datetime import datetime
from pathlib import Path
import sqlite3
from contextlib import closing

from dotenv import load_dotenv
from sqlalchemy.engine import make_url
import os

ROOT = Path(__file__).resolve().parent


def copy_database(source, destination):
    if not source.is_file() or destination.exists():
        raise ValueError("Controleer het bronbestand en kies een nieuwe bestemming.")
    with closing(sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.execute("SELECT id FROM games LIMIT 1")
        if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise ValueError("Database is beschadigd.")
        destination.touch(exist_ok=False)
        with closing(sqlite3.connect(destination)) as output:
            db.backup(output)
            if output.execute("PRAGMA foreign_key_check").fetchone():
                raise ValueError("Fout in de verwijzingen. Gebruik deze kopie niet.")
        return db.execute("SELECT count(*) FROM games").fetchone()[0]


if __name__ == "__main__":
    load_dotenv(ROOT / ".env")
    parser = argparse.ArgumentParser()
    parser.add_argument("--herstel", type=Path)
    args = parser.parse_args()
    source = ROOT / make_url(os.getenv("DB_URL", "sqlite:///data/mateory.db")).database
    prefix = "backup"
    if args.herstel:
        source = args.herstel
        prefix = "hersteld"
    path = ROOT / "data" / f"{prefix}-{datetime.now():%Y%m%d-%H%M%S}.db"
    count = copy_database(source, path)
    print(f"{count} partijen gekopieerd naar {path}")
