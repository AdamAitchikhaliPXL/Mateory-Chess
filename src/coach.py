"""Transparent heuristics. Scores are stored from White's point of view."""
from math import exp

import chess

VALUES = (0, 1, 3, 3, 5, 9, 0)
NAMES = ("", "pion", "paard", "loper", "toren", "dame", "koning")


def material(board):
    return sum(VALUES[p.piece_type] * (1 if p.color else -1)
               for p in board.piece_map().values())


def phase(board):
    heavy = sum(VALUES[p.piece_type] for p in board.piece_map().values()
                if p.piece_type != chess.PAWN)
    if heavy <= 20:
        return "Eindspel"
    return "Opening" if board.fullmove_number <= 10 else "Middenspel"


def score(value):
    """Convert chess.engine.Score including MateGiven (also reports mate=0)."""
    return dict(cp=value.score(), mate=value.mate(),
                winner=("white" if value > chess.engine.Cp(0) else "black")
                if value.is_mate() else None)


def chance(s, white):
    if s["mate"] is not None:
        return float(s["winner"] == ("white" if white else "black"))
    x = s["cp"] * (1 if white else -1)
    return 1 / (1 + exp(-max(-4000, min(4000, x)) / 250))


def classify(before, after, white, forced, best, equivalent=False):
    start, end = chance(before, white), chance(after, white)
    drop = max(0, start - end)
    loss = None
    if before["cp"] is not None and after["cp"] is not None:
        loss = max(0, (before["cp"] - after["cp"]) * (1 if white else -1))

    if forced or best:
        # Twee zoekacties kunnen afwijken, ook als je de beste zet speelde.
        drop = 0
        if loss is not None:
            loss = 0

    missed = start == 1 and end != 1 and not best
    allowed = end == 0 and start != 0 and not best
    delayed = start == end == 1 and not best and abs(after["mate"]) >= abs(before["mate"])
    if forced:
        label = "Geforceerde zet"
    elif best:
        label = "Beste zet"
    elif missed:
        label = "Gemiste schaakmat"
    elif delayed:
        label = "Gemiste kans"
    elif equivalent and not allowed and drop <= .03:
        label = "Gelijkwaardig"
    elif allowed or drop >= .25:
        label = "Blunder"
    elif start >= .7 and end < .55:
        label = "Gemiste kans"
    elif drop >= .12:
        label = "Fout"
    elif drop >= .05:
        label = "Onnauwkeurigheid"
    elif drop < .015:
        label = "Uitstekend"
    else:
        label = "Goede zet"

    penalty = drop
    if loss is not None:
        penalty = max(drop, min(.06, loss / 5000))
    if delayed:
        penalty = max(penalty, .03)
    if missed:
        penalty = max(penalty, .12)
    if allowed:
        penalty = max(penalty, .25)
    accuracy = 100 if best or forced else round(100 * exp(-4 * penalty), 1)
    return dict(loss=loss, accuracy=accuracy, label=label, missedMate=missed,
                delayedMate=delayed, allowedMate=allowed, drop=round(drop * 100, 2))


def capture(board, move):
    if board.is_en_passant(move):
        return chess.PAWN
    return board.piece_type_at(move.to_square)


def explain(board, move, result, reply):
    """Only assert tactics visible on the board or in the engine line."""
    best = chess.Move.from_uci(result["pv"][0])
    after = board.copy(stack=False)
    after.push(move)
    if after.is_checkmate():
        return "Schaakmat. De koning staat schaak en er is geen legale verdediging."
    if after.is_stalemate():
        return "Pat. De tegenstander heeft geen legale zet en staat niet schaak. Dat is remise."
    if after.is_insufficient_material():
        return "Remise. Er is te weinig materiaal over om mat te zetten."

    parts = []
    if result["missedMate"]:
        n = abs(result["before"]["mate"])
        parts.append(f"Stockfish vond mat in {n} met {result['best']}. Na de gespeelde zet vindt de engine die winst niet meer.")
    elif result["delayedMate"]:
        parts.append(f"Met {result['best']} zag Stockfish mat in {abs(result['before']['mate'])}. Nu duurt het nog {abs(result['after']['mate'])} zetten.")
    elif result["allowedMate"]:
        n = abs(result["after"]["mate"])
        parts.append(f"De tegenstander kan nu volgens Stockfish mat geven in {n}.")
    elif result["label"] == "Geforceerde zet":
        parts.append("Dit was de enige legale zet.")
    elif move == best:
        parts.append("Dit is de eerste keuze van Stockfish.")
    elif result["label"] == "Gelijkwaardig":
        parts.append("Stockfish beoordeelt deze zet vrijwel even goed als de eerste keuze.")
    elif result["drop"] >= 5:
        parts.append(f"De geschatte score daalt met {result['drop']:.0f} procentpunten.")

    if after.is_check():
        parts.append("De koning staat schaak en moet uit de aanval komen.")
    elif board.is_castling(move):
        parts.append("Bij deze rokade verplaatst ook de toren zich.")
    elif move.promotion:
        parts.append(f"De pion promoveert tot {NAMES[move.promotion]}.")
    elif board.is_capture(move):
        parts.append(f"De gespeelde zet slaat een {NAMES[capture(board, move)]}.")

    if reply and after.is_en_passant(reply):
        piece = capture(after, reply)
        target = reply.to_square
        loose = not after.is_en_passant(reply) and not after.is_attacked_by(board.turn, target)
        parts.append(f"Met {after.san(reply)} kan de tegenstander een "
                     f"{'ongedekte ' if loose else ''}{NAMES[piece]} slaan.")
    elif reply and after.gives_check(reply):
        parts.append(f"Met {after.san(reply)} kan de tegenstander schaak geven.")

    if move != best and not (result["missedMate"] or result["delayedMate"]):
        action = ""
        if board.is_capture(best):
            action += f" en slaat een {NAMES[capture(board, best)]}"
        if board.gives_check(best):
            action += " en geeft schaak"
        parts.append(f"Stockfish kiest {result['best']}{action}.")
    return " ".join(parts)


def puzzle(board, result, line):
    """Use a legal engine PV only. Require actual checkmate for multi-step tasks."""
    if result["label"] not in {"Gemiste schaakmat", "Blunder", "Fout", "Gemiste kans", "Onnauwkeurigheid"}:
        return None
    if result["missedMate"] or result["delayedMate"]:
        n = abs(result["before"]["mate"])
        if n <= 3:
            test = board.copy(stack=False)
            for move in line[:2*n-1]:
                test.push(move)
            if test.is_checkmate() and test.turn != board.turn:
                return f"Mat in {n}"
    if board.is_check() or result["allowedMate"]:
        return "Verdedigende zetten"
    if board.is_capture(line[0]):
        test = board.copy(stack=False)
        for move in line[:4]:
            test.push(move)
        if (material(test) - material(board)) * (1 if board.turn else -1) > 0:
            return "Gemiste materiaalwinst"
    if result["phase"] == "Eindspel":
        return "Eindspel"
    if result["label"] == "Blunder":
        return "Blunders verbeteren"
    return "Tactische kansen"

