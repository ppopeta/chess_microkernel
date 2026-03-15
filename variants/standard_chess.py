import chess
from core.base_variant import ChessVariant

class StandardChess(ChessVariant):
    def __init__(self):
        self.logic_board = chess.Board()
        self.move_history = [] # <-- Lista para el panel
        self.selected_sq = None
        self.last_move = None

    def get_name(self):
        return "Ajedrez Estándar (Reglas Reales)"
    
    def get_move_history(self):
        # Por ahora devuelve una lista vacía para que no de error
        # Luego la llenaremos con self.logic_board.san(move)
        return getattr(self, "move_history", [])

    def get_last_move_squares(self):
        if self.last_move:
            # Convertimos de índice 0-63 a fila/columna de Pygame
            orig = self.last_move.from_square
            dest = self.last_move.to_square
            return (7 - chess.square_rank(orig), chess.square_file(orig),
                    7 - chess.square_rank(dest), chess.square_file(dest))
        return None

    def get_possible_moves_squares(self):
        """Devuelve una lista de (fila, col) de movimientos legales para la pieza seleccionada."""
        squares = []
        if self.selected_sq is not None:
            # Filtramos todos los movimientos legales que empiecen en la casilla seleccionada
            for move in self.logic_board.legal_moves:
                if move.from_square == self.selected_sq:
                    dest = move.to_square
                    squares.append((7 - chess.square_rank(dest), chess.square_file(dest)))
        return squares



    def get_piece_at(self, row, col):
        square = chess.square(col, 7 - row)
        piece = self.logic_board.piece_at(square)
        if piece is None: return "--"
        color = 'w' if piece.color == chess.WHITE else 'b'
        return color + piece.symbol().upper()

    def handle_click(self, row, col):
        square = chess.square(col, 7 - row)
        
        if self.selected_sq is None:
            piece = self.logic_board.piece_at(square)
            if piece and piece.color == self.logic_board.turn:
                self.selected_sq = square
                return True
        else:
            move = chess.Move(self.selected_sq, square)
            # Manejo de coronación...
            
            if move in self.logic_board.legal_moves:
                # 1. Detectar captura y sonido antes de mover
                is_capture = self.logic_board.is_capture(move)
                san_move = self.logic_board.san(move) # Genera "e4", "Bxf7+", etc.
                
                # 2. Ejecutar movimiento
                self.logic_board.push(move)
                self.move_history.append(san_move)
                self.last_move = move
                self.selected_sq = None
                
                # 3. Retornar el tipo de sonido para el motor
                if self.logic_board.is_check(): return "check"
                if is_capture: return "capture"
                return "move"
            
            self.selected_sq = None
            return True
        return False
    def is_game_over(self):
        if self.logic_board.is_checkmate(): return "¡Jaque Mate!"
        if self.logic_board.is_stalemate(): return "Tablas"
        return None