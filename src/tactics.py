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
    test = board.copy(stack=False)
    test.push(line[0])
    if not test.is_capture(line[1]) or test.is_en_passant(line[1]):
        return 0
    test.push(line[1])
    sign = 1 if board.turn else -1
    cost = sign * (material(board) - material(test))
    test.push(line[2])
    return max(0, min(cost, sign * (material(board) - material(test))))


def annotate(board, move, row, line, reply_line):
    after = board.copy()
    after.push(move)
    kind, sentence, marks = attack_pattern(board, after, move)
    row["lost"] = 0
    row["offer"] = accepted_offer(board, [move] + reply_line)
    if after.is_checkmate():
        kind = "Schaakmat"
        king = after.king(after.turn)
        if len(after.attackers(board.turn, king)) > 1:
            sentence = "Dubbel schaak geeft mat."
        elif after.knights & after.checkers().mask and not (chess.BB_KING_ATTACKS[king] & ~after.occupied_co[after.turn]):
            sentence = "Stikmat. Eigen stukken sluiten de koning in en een paard geeft schaak."
        else:
            sentence = ""
    elif after.is_stalemate():
        kind, sentence = "Pat", ""
    elif after.is_repetition(3) or after.is_fifty_moves():
        sentence = "De stelling laat een remiseclaim toe."
    elif reply_line:
        reply = reply_line[0]
        if after.is_capture(reply) and not after.is_en_passant(reply):
            target = reply.to_square
            piece = after.piece_type_at(target)
            defended = after.is_attacked_by(board.turn, target)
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
    if row["offer"] >= 2 and row["verified"] and move == line[0] and len(row["lines"]) > 1:
        best, second = row["lines"][:2]
        winner = "white" if board.turn else "black"
        test = board.copy(stack=False)
        for m in line:
            test.push(m)
        if (best["score"]["winner"] == winner and second["score"]["winner"] != winner
                and test.is_checkmate() and test.turn != board.turn
                and line[1:3] == reply_line[:2] and row["after"]["winner"] == winner):
            row["label"] = "Briljant"
            sentence = "In de berekende matvariant offer je materiaal. De tweede keuze toont geen mat voor jou."
    row.update(pattern=kind, marks=marks, detail=sentence.strip())
