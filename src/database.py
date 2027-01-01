"""One local library. A new review replaces the current analysis atomically."""
from pathlib import Path
from datetime import datetime, timezone

from sqlalchemy import (JSON, ForeignKey, ForeignKeyConstraint, create_engine,
                        delete, event, select)
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column
from sqlalchemy.pool import StaticPool

from .openings import headers
from .pgn import fingerprint, parse_game

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_VERSION = 1


class Base(DeclarativeBase):
    pass


class Profile(Base):
    __tablename__ = "profiles"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str]
    settings: Mapped[dict] = mapped_column(JSON)


class Game(Base):
    __tablename__ = "games"
    __table_args__ = {"sqlite_autoincrement": True}
    id: Mapped[int] = mapped_column(primary_key=True)
    profile_id: Mapped[int] = mapped_column(ForeignKey("profiles.id"))
    fingerprint: Mapped[str] = mapped_column(unique=True)
    pgn: Mapped[str]
    headers: Mapped[dict] = mapped_column(JSON)
    initial: Mapped[str]
    white: Mapped[bool]


class Move(Base):
    __tablename__ = "moves"
    game: Mapped[int] = mapped_column(ForeignKey("games.id", ondelete="CASCADE"), primary_key=True)
    ply: Mapped[int] = mapped_column(primary_key=True)
    san: Mapped[str]
    uci: Mapped[str]
    fen: Mapped[str]
    white: Mapped[bool]


class Analysis(Base):
    __tablename__ = "analyses"
    game: Mapped[int] = mapped_column(ForeignKey("games.id", ondelete="CASCADE"), primary_key=True)
    ms: Mapped[int]
    created: Mapped[datetime]


MOVE_KEY = ["moves.game", "moves.ply"]


class Evaluation(Base):
    __tablename__ = "evaluations"
    __table_args__ = (ForeignKeyConstraint(["game", "ply"], MOVE_KEY, ondelete="CASCADE"),)
    game: Mapped[int] = mapped_column(ForeignKey("analyses.game", ondelete="CASCADE"), primary_key=True)
    ply: Mapped[int] = mapped_column(primary_key=True)
    details: Mapped[dict] = mapped_column(JSON)


class Puzzle(Base):
    __tablename__ = "puzzles"
    __table_args__ = (ForeignKeyConstraint(["game", "ply"], MOVE_KEY, ondelete="CASCADE"),)
    game: Mapped[int] = mapped_column(primary_key=True)
    ply: Mapped[int] = mapped_column(primary_key=True)
    category: Mapped[str | None]


class Attempt(Base):
    __tablename__ = "attempts"
    __table_args__ = (ForeignKeyConstraint(["game", "ply"], ["puzzles.game", "puzzles.ply"],
                                          ondelete="CASCADE"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    game: Mapped[int]
    ply: Mapped[int]
    correct: Mapped[bool]
    created: Mapped[datetime] = mapped_column(default=lambda: datetime.now(timezone.utc))


def connect(url: str):
    (ROOT / "data").mkdir(exist_ok=True)
    options = {"poolclass": StaticPool} if url.endswith((":memory:", "sqlite://")) else {}
    engine = create_engine(url, connect_args={"check_same_thread": False}, **options)

    @event.listens_for(engine, "connect")
    def enable_keys(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")

    with engine.begin() as conn:
        version = conn.exec_driver_sql("PRAGMA user_version").scalar()
        if version > SCHEMA_VERSION:
            raise RuntimeError("Deze database vereist een nieuwere versie van Mateory.")
        if version == 0:
            Base.metadata.create_all(conn)
            conn.exec_driver_sql("PRAGMA user_version=1")
    return engine


def find(session: Session, key: str):
    return session.scalar(select(Game).where(Game.fingerprint == key))


def resolve_key(session, parsed):
    key = fingerprint(parsed)
    if find(session, key):
        return key
    # Een handmatige PGN bevat vaak geen starttijd, het maandarchief wel.
    h = parsed.headers
    without_time = fingerprint(parsed, ignore_time=True)
    query = select(Game).where(Game.headers["Date"].as_string() == h["Date"])
    for game in session.scalars(query):
        if game.headers.get("UTCTime") and h.get("UTCTime"):
            continue
        if any(game.headers[side].casefold() != h[side].casefold() for side in ("White", "Black")):
            continue
        if fingerprint(parse_game(game.pgn), ignore_time=True) == without_time:
            return game.fingerprint
    return key


def save(engine, key, parsed, request, white, moves) -> int:
    if len(moves) != len(list(parsed.mainline_moves())):
        raise ValueError("Onvolledige analyse.")
    with Session(engine) as session, session.begin():
        session.merge(Profile(id=1, username=request.username,
                              settings={"ms": request.ms, "white": request.white}))
        session.flush()
        game = find(session, key)
        fresh = game is None
        if fresh:
            game = Game(profile_id=1, fingerprint=key, pgn=request.pgn, white=white,
                        headers=headers(parsed),
                        initial=parsed.board().fen())
            session.add(game)
            session.flush()
        else:
            game.headers = headers(parsed)
        game.white = white
        gid = game.id
        if fresh:
            session.add_all(Move(game=gid, ply=i, san=m["san"], uci=m["uci"],
                                 fen=m["fen"], white=m["white"])
                            for i, m in enumerate(moves, 1))
        else:
            session.execute(delete(Evaluation).where(Evaluation.game == gid))
        session.merge(Analysis(game=gid, ms=request.ms, created=datetime.now(timezone.utc)))
        session.flush()
        puzzles = {p.ply: p for p in session.scalars(select(Puzzle).where(Puzzle.game == gid))}
        for ply, move in enumerate(moves, 1):
            details = {k: v for k, v in move.items() if k not in ("san", "uci", "fen", "white")}
            session.add(Evaluation(game=gid, ply=ply, details=details))
            if ply in puzzles:
                puzzles[ply].category = move["puzzle"]
            elif move["puzzle"]:
                session.add(Puzzle(game=gid, ply=ply, category=move["puzzle"]))
        return gid


def library(session: Session):
    # Explicit read transaction keeps the two queries consistent on SQLite.
    session.connection().exec_driver_sql("BEGIN")
    games = {}
    for g, ms in session.execute(select(Game, Analysis.ms).join(Analysis).order_by(Game.id.desc())):
        games[g.id] = dict(id=g.id, headers=g.headers, white=g.white, initial=g.initial,
                           pgn=g.pgn, ms=ms, moves=[])
    for m, details in session.execute(select(Move, Evaluation.details).join_from(
            Move, Evaluation).order_by(Move.game, Move.ply)):
        games[m.game]["moves"].append(dict(san=m.san, uci=m.uci, fen=m.fen, white=m.white,
                                           **details))
    return list(games.values())

