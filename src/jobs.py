"""One worker per local application, no unbounded queue or partial reviews."""
from concurrent.futures import CancelledError, ThreadPoolExecutor
from dataclasses import dataclass, field
import logging
from threading import Event, Lock
from uuid import uuid4

from fastapi import HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from . import database
from .pgn import MAX_BYTES, parse_game


class ImportRequest(BaseModel):
    pgn: str = Field(min_length=1, max_length=MAX_BYTES)
    white: bool | None = None
    username: str = Field(default="", max_length=64)
    ms: int = Field(default=150, ge=20, le=2000)
    force: bool = False


@dataclass
class Job:
    total: int
    done: int = 0
    game: int | None = None
    error: str | None = None
    stop: Event = field(default_factory=Event)

    def update(self, done, total):
        self.done, self.total = done, total

    def status(self):
        return dict(done=self.done, total=self.total, game=self.game, error=self.error)


def run_engine(*args):
    from .analysis import analyze
    return analyze(*args)


class Jobs:
    def __init__(self, engine):
        self.engine = engine
        self.lock = Lock()
        self.pool = ThreadPoolExecutor(max_workers=1)
        self.recent: dict[str, Job] = {}
        self.active: Job | None = None

    def close(self):
        with self.lock:
            if self.active:
                self.active.stop.set()
        self.pool.shutdown(wait=True)

    def get(self, job_id):
        job = self.recent.get(job_id)
        if not job:
            raise HTTPException(404, "Deze analyse is niet meer beschikbaar.")
        return job

    def submit(self, request: ImportRequest):
        try:
            game = parse_game(request.pgn)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
        white = request.white
        if white is None:
            name = request.username.strip().casefold()
            matches = [game.headers[side].casefold() == name for side in ("White", "Black")]
            if not name or sum(matches) != 1:
                raise HTTPException(422, "Kleur niet herkend. Kies zelf wit of zwart.")
            white = matches[0]
        job = Job(total=len(list(game.mainline_moves())))
        with self.lock, Session(self.engine) as session:
            if self.active:
                raise HTTPException(409, "Er loopt al een analyse. Wacht tot die klaar is.")
            key = database.resolve_key(session, game)
            existing = database.find(session, key)
            if existing and not request.force:
                if existing.white != white:
                    raise HTTPException(409, "Partij bestaat al met de andere kleur.")
                job.game, job.done = existing.id, job.total
            if len(self.recent) >= 100:
                del self.recent[next(iter(self.recent))]
            job_id = uuid4().hex
            self.recent[job_id] = job
            if not job.game:
                self.active = job
                self.pool.submit(self._run, job, key, game, request, white)
        return {"id": job_id, "cached": bool(existing and not request.force)}

    def _run(self, job, key, game, request, white):
        try:
            moves = run_engine(game, request.ms, job.update, job.stop.is_set)
            with self.lock:
                if job.stop.is_set():
                    raise CancelledError
                job.game = database.save(self.engine, key, game, request, white, moves)
                job.done = job.total
        except CancelledError:
            job.error = "Analyse geannuleerd."
        except FileNotFoundError:
            job.error = "Stockfish ontbreekt. Voer setup.ps1 uit."
        except TimeoutError:
            job.error = "Stockfish reageert niet op tijd. Probeer een sneller profiel."
        except Exception:
            logging.exception("Analyse mislukt")
            job.error = "Analyse mislukt. Controleer Stockfish en de lokale database."
        finally:
            with self.lock:
                self.active = None

