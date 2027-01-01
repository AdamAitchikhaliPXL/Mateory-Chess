import chess

board = chess.Board()

moves = ["e4", "e5", "Bc4", "Nc6", "Qh5", "Nf6", "Qxf7#"]

for move in moves:
    board.push_san(move)

print(board)

print("Schaak:", board.is_check())
print("Schaakmat:", board.is_checkmate())
print("Pat:", board.is_stalemate())
print("Game over:", board.is_game_over())
print("Aantal legale zetten:", board.legal_moves.count())