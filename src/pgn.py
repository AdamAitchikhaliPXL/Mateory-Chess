"""Strict single-game PGN ingestion. Only the main line is analysed."""
import hashlib
import json
import re

import chess
import chess.pgn


MAX_BYTES = 256 * 1024
MAX_PLIES = 500
RESULTS = {"1-0", "0-1", "1/2-1/2"}
TOKEN = re.compile(
    r"(?P<space>\s+|;[^\n]*|^%[^\n]*|\{[^}]*\})"
    r"|(?P<nag>\$\d+|[!?]+)|(?P<number>\d+\.{1,3}|\.\.\.)"
    r"|(?P<variation>[()])|(?P<move>[^\s(){};$!?]+)", re.MULTILINE
)


def parse_game(text: str) -> chess.pgn.Game:
    if len(text.encode("utf-8")) > MAX_BYTES or "\0" in text:
        raise ValueError("Gebruik één PGN-tekstbestand van maximaal 256 KiB.")
    tags = {}
    body = []
    for line in text.lstrip("\ufeff").splitlines():
        if not body and (not line.strip() or line.startswith((";", "%"))):
            continue
        if not body and line.lstrip().startswith("["):
            match = chess.pgn.TAG_REGEX.fullmatch(line.strip())
            if not match or len(line) > 1024 or len(tags) >= 128:
                raise ValueError("Ongeldige PGN-kopregel.")
            key, value = match.groups()
            if key in tags:
                raise ValueError("Dubbele PGN-kopregel.")
            tags[key] = value
        else:
            body.append(line)
    game = chess.pgn.Game()
    game.headers.update(tags)
    if tags.get("Variant", "Standard").lower() not in ("standard", "chess", "normal"):
        raise ValueError("Alleen standaardschaak wordt ondersteund.")
    try:
        board = game.board()
        if not board.is_valid() or board.chess960 or board.fullmove_number > 9999:
            raise ValueError
    except ValueError:
        raise ValueError("Ongeldige beginstelling.") from None

    text = "\n".join(body)
    node = game
    end = depth = 0
    result = None
    for match in TOKEN.finditer(text):
        if match.start() != end:
            raise ValueError("Controleer de accolades in het commentaar.")
        end = match.end()
        token = match.group()
        if match.lastgroup == "space":
            if not depth and node is not game and token.startswith("{"):
                clock = re.search(r"\[%clk (\d{1,3}:[0-5]\d:[0-5]\d(?:\.\d+)?)\]", token)
                if clock:
                    node.comment = clock[0]
            continue
        if result is not None:
            raise ValueError("Importeer precies één partij per keer.")
        if match.lastgroup == "variation":
            depth += 1 if token == "(" else -1
            if depth < 0:
                raise ValueError("Controleer de haakjes rond de varianten.")
            continue
        if depth or match.lastgroup != "move":
            continue
        if token in RESULTS or token == "*":
            result = token
            continue
        if len(board.move_stack) >= MAX_PLIES:
            raise ValueError(f"Maximaal {MAX_PLIES} halve zetten per partij.")
        if board.is_game_over():
            raise ValueError("Er staan zetten na het einde van de partij.")
        try:
            move = board.parse_san(token)
            if not move:
                raise ValueError
        except ValueError:
            raise ValueError(f"Ongeldige zet bij halve zet {len(board.move_stack) + 1}.") from None
        node = node.add_main_variation(move)
        board.push(move)
    if depth or end != len(text) or not board.move_stack:
        raise ValueError("Geen geldige zettenreeks. Controleer de PGN.")
    if result and "Result" in tags and result != tags["Result"]:
        raise ValueError("Uitslag in de kop en zettenlijst verschilt.")
    result = result or tags.get("Result") or board.result()
    if result not in RESULTS:
        raise ValueError("Alleen afgelopen partijen met uitslag zijn toegestaan.")
    if board.is_game_over() and board.result() != result:
        raise ValueError("De uitslag klopt niet met de eindstelling.")
    game.headers["Result"] = result
    return game


def fingerprint(game: chess.pgn.Game) -> str:
    """Ignore notation, annotations and header order, keep game identity."""
    fields = [game.headers.get(key, "").casefold() for key in
              ("White", "Black", "Date", "Result", "TimeControl", "UTCTime")]
    fields.append(game.board().fen())
    fields.extend(move.uci() for move in game.mainline_moves())
    return hashlib.sha256(json.dumps(fields).encode()).hexdigest()


OPENINGS = {
    "e4 e5 Nf3 Nc6 Bb5": "Spaans",
    "e4 e5 Nf3 Nc6 Bc4": "Italiaans",
    "e4 e5 Nc3": "Weense opening",
    "e4 e5 Nf3 Nf6": "Russisch",
    "e4 e5": "Open spel",
    "e4 c5": "Siciliaans",
    "e4 e6": "Frans",
    "e4 c6": "Caro-Kann",
    "e4 d5": "Scandinavisch",
    "e4 Nf6": "Aljechin",
    "d4 d5 c4": "Damegambiet",
    "d4 Nf6": "Indisch",
    "c4": "Engels",
    "Nf3": "Réti",
    "e4": "Koningspion",
    "d4": "Damepion",
}


def opening(game: chess.pgn.Game) -> str:
    if game.headers.get("Opening"):
        return game.headers["Opening"][:100]
    if game.board().fen() == chess.STARTING_FEN:
        start = " ".join(node.san() for _, node in zip(range(5), game.mainline())) + " "
        for line, name in OPENINGS.items():
            if start.startswith(line + " "):
                return name
    return game.headers.get("ECO", "Onbekend")

