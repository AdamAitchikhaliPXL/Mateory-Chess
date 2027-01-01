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
