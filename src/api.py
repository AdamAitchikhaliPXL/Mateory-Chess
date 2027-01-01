"""Mateory local HTTP interface. Run with a single uvicorn worker."""
from contextlib import asynccontextmanager
import os
import re

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, Response
from .insights import csv_text, profile
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.middleware.gzip import GZipMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from . import database as db
from .chesscom import recent
from .variation import Variation, variation
from .jobs import ImportRequest, Jobs

load_dotenv(db.ROOT / ".env")


@asynccontextmanager
async def lifespan(app):
    url = os.getenv("DB_URL", f"sqlite:///{db.ROOT / 'data/mateory.db'}")
    app.state.engine = db.connect(url)
    app.state.jobs = Jobs(app.state.engine)
    try:
        yield
    finally:
        app.state.jobs.close()
        app.state.engine.dispose()


app = FastAPI(title="Mateory Chess", version="1.0", lifespan=lifespan)
app.add_middleware(GZipMiddleware, minimum_size=4096)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"])


@app.middleware("http")
async def local_only(request: Request, call_next):
    origin = request.headers.get("origin")
    if origin and not re.fullmatch(r"http://(?:localhost|127\.0\.0\.1)(?::[0-9]{1,5})?", origin):
        return JSONResponse({"detail": "Alleen lokale toegang."}, 403)
    if request.method == "POST":
        if request.headers.get("content-type", "").split(";")[0] != "application/json":
            return JSONResponse({"detail": "Gebruik JSON."}, 415)
        # 256 KiB PGN, with space for JSON escapes. Reject unbounded bodies.
        size = request.headers.get("content-length", "")
        if not size.isdecimal() or len(size) > 7 or int(size) > 1_600_000:
            return JSONResponse({"detail": "Te groot verzoek. Maximaal 256 KiB PGN."}, 413)
    response = await call_next(request)
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    return JSONResponse({"detail": "Controleer je invoer, de PGN en de analysetijd (20–2000 ms)."}, 422)


@app.get("/api/health")
def health():
    return {"ok": True}


@app.post("/api/variation")
def analyze_variation(request: Variation):
    return variation(app.state.engine, request)


@app.get("/api/games")
def games():
    with Session(app.state.engine) as session:
        return db.library(session)


@app.get("/api/profile")
def personal_profile():
    return profile(games())


@app.get("/api/export.csv")
def export_csv():
    return Response(csv_text(games()), media_type="text/csv",
                    headers={"Content-Disposition": "attachment; filename=mateory.csv"})


@app.delete("/api/games/{game_id}")
def delete_game(game_id: int):
    jobs = app.state.jobs
    with jobs.lock, Session(app.state.engine) as session, session.begin():
        if jobs.active:
            raise HTTPException(409, "Wacht tot de analyse klaar is.")
        game = session.get(db.Game, game_id)
        if not game:
            raise HTTPException(404, "Geen partij gevonden.")
        session.delete(game)
    return {"ok": True}


@app.post("/api/jobs")
def submit(request: ImportRequest):
    return app.state.jobs.submit(request)


@app.get("/api/jobs/{job_id}")
def status(job_id: str):
    return app.state.jobs.get(job_id).status()


@app.delete("/api/jobs/{job_id}")
def cancel(job_id: str):
    jobs = app.state.jobs
    with jobs.lock:
        job = jobs.get(job_id)
        job.stop.set()
        return job.status()


@app.get("/api/chess/{username}")
def chess_games(username: str, month: str = ""):
    return recent(username, month)


class Attempt(BaseModel):
    game: int
    ply: int
    correct: bool


@app.get("/api/attempts")
def attempts():
    with Session(app.state.engine) as session:
        rows = session.scalars(select(db.Attempt).order_by(db.Attempt.id))
        return [Attempt(game=a.game, ply=a.ply, correct=a.correct) for a in rows]


@app.post("/api/attempts")
def practice(attempt: Attempt):
    with Session(app.state.engine) as session, session.begin():
        puzzle = session.get(db.Puzzle, (attempt.game, attempt.ply))
        if not puzzle or not puzzle.category:
            raise HTTPException(404, "Deze puzzel is niet beschikbaar.")
        session.add(db.Attempt(**attempt.model_dump()))
    return attempt


dist = db.ROOT / "web/dist"
if dist.is_dir():
    app.mount("/", StaticFiles(directory=dist, html=True), name="web")

