import chess
from src.candidates import equal_scores
from src.tactics import attack_pattern, accepted_offer
from src.analysis import session, search


def pattern(fen, san):
    board = chess.Board(fen)
    after = board.copy()
    move = after.push_san(san)
    return attack_pattern(board, after, move)[0]


def test_patterns():
    assert pattern("4q1k1/8/8/3N4/8/8/8/K7 w - - 0 1", "Nf6") == "Vork"
    assert pattern("4k3/4n3/8/8/8/8/8/K2R4 w - - 0 1", "Re1") == "Penning"
    assert pattern("4k3/8/8/8/8/8/4B3/K3R3 w - - 0 1", "Bb5") == "Ontdekte aanval"


def test_offer():
    board = chess.Board()
    for san in "e4 e5 Nf3 Nc6 Bc4 Bc5".split():
        board.push_san(san)
    line = [chess.Move.from_uci(m) for m in "c4f7 e8f7 f3e5".split()]
    assert accepted_offer(board, line) == 1
    assert not accepted_offer(board, line[:2])


def test_three_lines():
    with session() as engine:
        result = search(engine, chess.Board(), 100)
    assert len({c["san"] for c in result.lines}) == 3
    for line in result.lines:
        board = chess.Board()
        for uci in line["pv"]:
            board.push_uci(uci)
    assert equal_scores(dict(mate=None, cp=-40), dict(mate=None, cp=-20))
    assert not equal_scores(dict(mate=2), dict(mate=3))


def test_queen_sacrifice_and_smothered_mate():
    from src.pgn import parse_game
    from src.analysis import analyze
    game = parse_game('[FEN "5r1k/6pp/7N/3Q4/8/8/8/K7 w - - 0 1"]\n1.Qg8+ Rxg8 2.Nf7# 1-0')
    rows = analyze(game, 100, lambda *_: None, lambda: False)
    assert rows[0]["offer"] == 9
    assert rows[0]["verified"] and rows[0]["before"]["mate"] == 2
    assert "Stikmat" in rows[-1]["detail"]


def test_opening_and_safe_csv():
    from src.openings import headers
    from src.pgn import parse_game
    from src.insights import csv_text
    assert headers(parse_game("1.e4 c5 1-0"))["ECO"] == "B20"
    game = dict(id=1, white=True, headers=dict(Date="?", Black="=1+2",Result="1-0"),
                moves=[dict(white=True, san="e4", phase="Opening", accuracy=92, loss=5,
                            label="Goed", puzzle=None, missedMate=False)])
    assert "'=1+2" in csv_text([game])


def test_illegal_recapture_is_not_an_offer():
    board = chess.Board()
    moves = [chess.Move.from_uci(m) for m in "e2e4 d7e4 g1f3".split()]
    assert accepted_offer(board, moves) == 0


def test_changed_mate_is_not_verified(monkeypatch):
    from src.candidates import verify
    first = dict(pv=["e2e4"], score=dict(mate=2))
    other = dict(pv=["d2d4"], score=dict(mate=2))
    monkeypatch.setattr("src.candidates.candidates", lambda *_: [other])
    assert verify(None, None, 100, [first], False) == ([other], False)


def test_pinned_knight_cannot_recapture():
    from src.tactics import annotate
    board = chess.Board("k3r3/8/8/2b5/8/8/4N3/3RK3 w - - 0 1")
    move = board.parse_san("Rd4")
    row = dict(puzzle=None, drop=0)
    annotate(board, move, row, [move], [chess.Move.from_uci("c5d4")])
    assert row["pattern"] == "Ongedekt doel"


def test_brilliant_requires_unique_mate_and_matching_reply():
    from src.tactics import brilliant
    board = chess.Board("5r1k/6pp/7N/3Q4/8/8/8/K7 w - - 0 1")
    line = [chess.Move.from_uci(m) for m in "d5g8 f8g8 h6f7".split()]
    mate = dict(score=dict(winner="white", mate=2))
    other = dict(score=dict(winner=None, mate=None))
    row = dict(offer=9, verified=True, lines=[mate, other], after=dict(winner="white", mate=1))
    assert brilliant(board, line[0], row, line, line[1:])
    assert not brilliant(board, line[0], row, line, [])
    row["lines"].append(mate)
    assert not brilliant(board, line[0], row, line, line[1:])


def test_incomplete_mate_is_not_a_mate_puzzle():
    from src.coach import puzzle
    row = dict(label="Gemiste schaakmat", missedMate=True, before=dict(mate=2),
               allowedMate=False, phase="Opening")
    board = chess.Board()
    assert puzzle(board, row, [board.parse_san("e4")]) == "Tactische kansen"
