"""Serial access to completed games in the Chess.com Published Data API."""
import re
import time
from threading import Lock

import httpx
from fastapi import HTTPException

from .pgn import MAX_BYTES

BASE = "https://api.chess.com/pub/player/"
UA = "MateoryChess/1.0 (+https://github.com/AdamAitchikhaliPXL/Mateory-Chess)"
USERNAME = r"^[A-Za-z0-9_-]{1,32}$"
LINK = re.compile(r"https://(?:www\.)?chess\.com/game/(?:live|daily)/[0-9]+")
_cache = {}
_serial = Lock()
_next_request = 0


def fetch(client, url, key):
    with client.stream("GET", url) as response:
        if response.status_code == 404:
            raise HTTPException(404, "Deze speler of dit archief is niet gevonden.")
        if response.status_code == 429:
            raise HTTPException(429, "Chess.com is tijdelijk overbelast. Probeer later opnieuw.")
        response.raise_for_status()
        data = bytearray()
        for block in response.iter_bytes(65536):
            data.extend(block)
            if len(data) > 16 * 1024 * 1024:
                raise HTTPException(502, "Dit maandarchief is te groot. Importeer een PGN.")
        import json
        items = json.loads(data)[key]
        if not isinstance(items, list):
            raise ValueError
        return items


def recent(username: str):
    global _next_request
    username = username.lower()
    if not re.fullmatch(USERNAME, username):
        raise HTTPException(422, "Ongeldige Chess.com-gebruikersnaam.")
    with _serial:
        now = time.monotonic()
        if username in _cache and now - _cache[username][0] < 300:
            return _cache[username][1]
        if now < _next_request:
            raise HTTPException(429, "Wacht even voor je opnieuw zoekt.")
        _next_request = now + 2
        prefix = BASE + username + "/games/"
        try:
            with httpx.Client(timeout=12, headers={"User-Agent": UA}, follow_redirects=False) as client:
                archives = fetch(client, prefix + "archives", "archives")
                result = []
                for archive in reversed(archives[-2:]):
                    # Never follow arbitrary links returned by a third party.
                    if not re.fullmatch(re.escape(prefix) + r"[0-9]{4}/[0-9]{2}", archive.lower()):
                        raise ValueError
                    for game in reversed(fetch(client, archive.lower(), "games")):
                        if game.get("rules") != "chess" or not game.get("end_time"):
                            continue
                        pgn = game.get("pgn", "")
                        if not pgn or len(pgn.encode()) > MAX_BYTES or not LINK.fullmatch(game["url"]):
                            continue
                        result.append(dict(pgn=pgn, white=game["white"]["username"],
                                           black=game["black"]["username"], url=game["url"]))
                        if len(result) == 50:
                            break
                    if result:
                        break
        except (httpx.HTTPError, KeyError, TypeError, ValueError, AttributeError) as error:
            raise HTTPException(502, "Chess.com is niet bereikbaar of gaf een ongeldig antwoord.") from error
        if len(_cache) >= 8:
            del _cache[next(iter(_cache))]
        _cache[username] = (now, result)
        return result

