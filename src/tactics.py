"""Benoem alleen patronen die we op het bord of in een legale variant zien."""
import chess

from .coach import material, NAMES

square = chess.square_name


def attack_pattern(board, after, move):
    source = move.to_square
    targets = []
    for target in after.attacks(source):
        piece = after.piece_at(target)
        if piece and piece.color != board.turn and piece.piece_type != chess.PAWN:
            targets.append(square(target))
    if len(targets) >= 2 and not after.is_pinned(board.turn, source):
        kind = "Vork" if after.piece_type_at(source) in (chess.PAWN, chess.KNIGHT) else "Dubbele aanval"
        return kind, f"{kind} vanaf {square(source)} op {' en '.join(targets)}.", targets

    for target in chess.scan_forward(after.occupied_co[after.turn]):
        if after.is_pinned(after.turn, target) and not board.is_pinned(after.turn, target):
            return "Penning", f"Het stuk op {square(target)} staat nu gepend aan de koning.", [square(target)]
        if after.piece_type_at(target) == chess.PAWN:
            continue
        for attacker in after.attackers(board.turn, target):
            if board.piece_at(attacker) != after.piece_at(attacker):
                continue
            if move.from_square not in chess.SquareSet(chess.between(attacker, target)):
                continue
            if not after.is_pinned(board.turn, attacker):
                return "Ontdekte aanval", f"Door {square(move.from_square)} vrij te maken valt het stuk op {square(attacker)} nu {square(target)} aan.", [square(attacker), square(target)]
    return "", "", []


def accepted_offer(board, line):
    """Het verplaatste stuk wordt genomen en ook na de reactie blijft materiaal weg."""
    if len(line) < 3 or line[1].to_square != line[0].to_square:
        return 0
    offer, capture, response = line[:3]
    test = board.copy(stack=False)
    if not test.is_legal(offer):
        return 0
    test.push(offer)
    if not test.is_legal(capture) or not test.is_capture(capture) or test.is_en_passant(capture):
        return 0
    test.push(capture)
    if not test.is_legal(response):
        return 0
    sign = 1 if board.turn else -1
    initial = material(board)
    cost = sign * (initial - material(test))
    test.push(response)
    remaining = sign * (initial - material(test))
    return max(0, min(cost, remaining))


def brilliant(board, move, row, line, replies):
    """Alleen een bevestigd offer met een uitgespeelde, unieke mat onder de kandidaten."""
    if row["offer"] < 2 or not row["verified"] or not line or move != line[0]:
        return False
    if len(row["lines"]) < 2 or line[1:3] != replies[:2]:
        return False
    winner = "white" if board.turn else "black"
    best = row["lines"][0]["score"]
    if best["winner"] != winner or row["after"]["winner"] != winner:
        return False
    for other in row["lines"][1:]:
        if other["score"]["winner"] == winner:
            return False
    distance = abs(best["mate"])
    if len(line) != 2 * distance - 1 or abs(row["after"]["mate"]) != distance - 1:
        return False
    test = board.copy(stack=False)
    for step in line:
        if not test.is_legal(step):
            return False
        test.push(step)
    return test.is_checkmate() and test.turn != board.turn


def annotate(board, move, row, line, reply_line):
    after = board.copy()
    after.push(move)
    kind, sentence, marks = attack_pattern(board, after, move)
    row["lost"] = 0
    row["offer"] = accepted_offer(board, [move] + reply_line)
    if after.is_checkmate():
        kind, marks = "Schaakmat", []
        king = after.king(after.turn)
        if len(after.attackers(board.turn, king)) > 1:
            sentence = "Dubbel schaak geeft mat."
        elif after.knights & after.checkers().mask and not (chess.BB_KING_ATTACKS[king] & ~after.occupied_co[after.turn]):
            sentence = "Stikmat. Eigen stukken sluiten de koning in en een paard geeft schaak."
        else:
            sentence = ""
    elif after.is_stalemate():
        kind, sentence, marks = "Pat", "", []
    elif after.is_repetition(3) or after.is_fifty_moves():
        sentence = "De stelling laat een remiseclaim toe."
    elif reply_line:
        reply = reply_line[0]
        if after.is_capture(reply) and not after.is_en_passant(reply):
            target = reply.to_square
            piece = after.piece_type_at(target)
            response = after.copy(stack=False)
            response.push(reply)
            defended = any(m.to_square == target for m in response.legal_moves)
            name = NAMES[after.piece_type_at(reply.from_square)]
            kind = "Gedekt doel" if defended else "Ongedekt doel"
            cover = "gedekt" if defended else "ongedekt"
            sentence = f"De {name} op {square(reply.from_square)} kan je {NAMES[piece]} op {square(target)} slaan. Dat veld is {cover}."
            marks = [square(target), square(reply.from_square)]
            test = after.copy(stack=False)
            for m in reply_line[:2]:
                test.push(m)
            sign = 1 if board.turn else -1
            row["lost"] = max(0, sign * (material(board) - material(test)))
            if row["lost"]:
                sentence += f" In dit korte vervolg verlies je netto {row['lost']} materiaalpunten."
        elif after.gives_check(reply) and row["drop"] >= 5:
            kind = "Koningsveiligheid"
            marks = [square(after.king(board.turn))]
            sentence = f"Je koning op {marks[0]} is kwetsbaar voor {after.san(reply)}."
    if row["puzzle"] == "Gemiste materiaalwinst":
        sentence += f" Met {row['best']} win je in de berekende variant materiaal."
    if brilliant(board, move, row, line, reply_line):
        row["label"] = "Briljant"
        sentence = "In de berekende matvariant offer je materiaal. De andere kandidaten tonen geen mat voor jou."
    row.update(pattern=kind, marks=marks, detail=sentence.strip())
