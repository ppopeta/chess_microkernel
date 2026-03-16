import chess
from core.base_variant import ChessVariant

class StandardChess(ChessVariant):
    def __init__(self):
        self.logic_board = chess.Board()
        self.move_history = [] 
        self.selected_sq = None
        self.last_move = None
        self.pending_promotion = None

    def get_name(self):
        return "Ajedrez Estándar (Reglas Reales)"
    
    def get_move_history(self):
        return getattr(self, "move_history", [])
    
    def get_formatted_history(self):
        formatted = []
        moves = self.move_history

        for i in range(0, len(moves), 2):
            move_number = i // 2 + 1
            white = moves[i]
            black = moves[i+1] if i+1 < len(moves) else ""

            formatted.append(f"{move_number:>2}. {white:<5} {black}")
        return formatted
    def export_pgn(self):
        pgn = ""
        moves = self.move_history
        for i in range(0, len(moves), 2):
            move_number = i // 2 + 1
            white = moves[i]
            black = moves[i+1] if i+1 < len(moves) else ""
            pgn += f"{move_number}. {white} {black} "
        return pgn

    def get_last_move_squares(self):
        if self.last_move:
            orig = self.last_move.from_square
            dest = self.last_move.to_square
            return (7 - chess.square_rank(orig), chess.square_file(orig),
                    7 - chess.square_rank(dest), chess.square_file(dest))
        return None

    def get_possible_moves_squares(self):
        squares = []
        if self.selected_sq is not None:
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
            piece = self.logic_board.piece_at(self.selected_sq)
            

            if piece and piece.piece_type == chess.PAWN:
                if chess.square_rank(square) in [0, 7]:
                    # Verificamos legalidad simulando con Dama
                    if chess.Move(self.selected_sq, square, promotion=chess.QUEEN) in self.logic_board.legal_moves:
                        self.pending_promotion = (self.selected_sq, square)
                        return "PROMOTION_REQUIRED"

            # --- MOVIMIENTO NORMAL ---
            if move in self.logic_board.legal_moves:
                return self.execute_move(move)
            
            self.selected_sq = None
            return True
        return False

    def complete_promotion(self, piece_type):
        """Ejecuta el movimiento de promoción con la pieza elegida (Q, R, B o N)"""
        if self.pending_promotion:
            start, end = self.pending_promotion
            move = chess.Move(start, end, promotion=piece_type)
            self.pending_promotion = None
            return self.execute_move(move)
        return False

    def execute_move(self, move):
        is_capture = self.logic_board.is_capture(move)
        san_move = self.logic_board.san(move)
        print(f"Movimiento: {san_move}")

        self.logic_board.push(move)
        self.move_history.append(san_move)
        self.last_move = move
        self.selected_sq = None
        
        game_result = self.is_game_over()
        if game_result:
            return game_result

        if self.logic_board.is_check():
            return "move"   # SOFIA BUSCA EL SONIDO DE CHECK PARA AGREGARLO

        return "capture" if is_capture else "move"
    

    def is_game_over(self):
        if self.logic_board.is_checkmate(): 
            print("¡Jaque Mate! " + ("Blancas ganan" if self.logic_board.turn == chess.BLACK else "Negras ganan"))
            return "notify"

        if self.logic_board.is_stalemate(): 
            print("¡Tablas por ahogado!")
            return "notify"
        return None