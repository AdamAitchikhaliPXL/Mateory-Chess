"""Independent single-PV scan of both supplied games. Run from repository root."""
from pathlib import Path
import chess.engine
import chess.pgn


def scan(engine, game, ms=400):
    board = game.board()
    for move in game.mainline_moves():
        info = engine.analyse(board, chess.engine.Limit(time=ms/1000), game=game)
        pv = info['pv']
        print(board.ply()+1, board.fullmove_number, board.san(move),
              info['score'].white(), info['depth'], board.variation_san(pv[:9]), flush=True)
        board.push(move)
    print("Final", engine.analyse(board, chess.engine.Limit(time=ms/1000))['score'].white())


if __name__ == '__main__':
    with chess.engine.SimpleEngine.popen_uci(str(next(Path("engines/sf19").rglob("*.exe")))) as engine:
        engine.configure({"Threads": 2, "Hash": 128})
        for name in ['repetition', 'timeout']:
            print(name)
            with open(f'tests/{name}.pgn', encoding='utf8') as file:
                scan(engine, chess.pgn.read_game(file))

