import pygame
import os

BOARD_SIZE = 800  
PANEL_WIDTH = 400 
WIDTH = BOARD_SIZE + PANEL_WIDTH 
HEIGHT = BOARD_SIZE 
DIMENSION = 8
SQ_SIZE = BOARD_SIZE // DIMENSION 

IMAGES = {}

class BoardRenderer:
    def __init__(self):
        pygame.font.init() 
        
        self.font_main = pygame.font.SysFont("Arial", 28, bold=True)
        self.font_moves = pygame.font.SysFont("Consolas", 18)
        self.load_images()
        

        self.highlight_surf = pygame.Surface((SQ_SIZE, SQ_SIZE))
        self.highlight_surf.set_alpha(100) 
        self.highlight_surf.fill(pygame.Color("#DEF395"))
        

        self.dot_surf = pygame.Surface((SQ_SIZE, SQ_SIZE), pygame.SRCALPHA)

    def load_images(self):
        pieces = ['wP', 'wR', 'wN', 'wB', 'wK', 'wQ', 'bP', 'bR', 'bN', 'bB', 'bK', 'bQ']
        for piece in pieces:
            path = os.path.join("assets", "pieces_png", f"{piece}.png")
            if os.path.exists(path):
                IMAGES[piece] = pygame.transform.scale(
                    pygame.image.load(path), (SQ_SIZE, SQ_SIZE)
                )
            else:
                print(f"⚠️ Advertencia: No se encontró {path}")

    def draw_game_state(self, screen, variant,engine):

        self.draw_board(screen)
        self.draw_highlights(screen, variant)
        self.draw_possible_moves(screen, variant)
        self.draw_pieces(screen, variant)
        self.draw_side_panel(screen, variant, engine) 

    def draw_board(self, screen):
        colors = [pygame.Color("#FFFFFE"), pygame.Color("#FFB2B6")]
        for r in range(DIMENSION):
            for c in range(DIMENSION):
                color = colors[((r + c) % 2)]
                pygame.draw.rect(screen, color, pygame.Rect(c * SQ_SIZE, r * SQ_SIZE, SQ_SIZE, SQ_SIZE))

    def draw_side_panel(self, screen, variant, engine):
        """Dibuja el recuadro oscuro y el historial de jugadas."""
        BOARD_WIDTH = BOARD_SIZE 
        # 1. Fondo del panel
        panel_rect = pygame.Rect(BOARD_WIDTH, 0, PANEL_WIDTH, HEIGHT)
        pygame.draw.rect(screen, pygame.Color("#262522"), panel_rect)
        
        # 2. Borde separador entre tablero e historial
        pygame.draw.line(screen, pygame.Color("#3d3c39"), (BOARD_WIDTH, 0), (BOARD_WIDTH, HEIGHT), 2)

        # 3. Título
        title_surf = self.font_main.render("HISTORIAL", True, pygame.Color("#bababa"))
        screen.blit(title_surf, (BOARD_WIDTH + 20, 20))

        # 4. Dibujar movimientos (SAN) desde la variante
        history = variant.get_formatted_history()
        visible_moves = history[-26:]  # últimos 26 pares
        for i, move in enumerate(visible_moves):
            col_x = BOARD_WIDTH + 25 if i < 13 else BOARD_WIDTH + 210
            row_y = 70 + (i % 13) * 35
            move_surf = self.font_moves.render(move, True, pygame.Color("#FFFFFE"))
            screen.blit(move_surf, (col_x, row_y))
        white_time = engine.format_time(engine.white_time)
        black_time = engine.format_time(engine.black_time)

        black_clock = self.font_main.render(black_time, True, pygame.Color("#FFFFFE"))
        white_clock = self.font_main.render(white_time, True, pygame.Color("#FFFFFE"))

        screen.blit(black_clock, (BOARD_WIDTH + 220, 20))
        screen.blit(white_clock, (BOARD_WIDTH + 220, 60))

    def draw_highlights(self, screen, variant):
        """Dibuja el resaltado amarillo de la última jugada realizada."""
        last_move = variant.get_last_move_squares()
        if last_move:
            orig_row, orig_col, dest_row, dest_col = last_move
            screen.blit(self.highlight_surf, (orig_col * SQ_SIZE, orig_row * SQ_SIZE))
            screen.blit(self.highlight_surf, (dest_col * SQ_SIZE, dest_row * SQ_SIZE))

    def draw_possible_moves(self, screen, variant):
        """Dibuja círculos guía para movimientos legales."""
        possible_squares = variant.get_possible_moves_squares()
        if possible_squares:
            for row, col in possible_squares:
                pos_x = (col * SQ_SIZE) + (SQ_SIZE // 2)
                pos_y = (row * SQ_SIZE) + (SQ_SIZE // 2)
                # Dibujamos un círculo gris semitransparente
                pygame.draw.circle(screen, (47, 62, 76, 100), (pos_x, pos_y), SQ_SIZE // 6)

    def draw_pieces(self, screen, variant):
        """Dibuja las piezas en sus posiciones actuales."""
        for r in range(DIMENSION):
            for c in range(DIMENSION):
                piece = variant.get_piece_at(r, c)
                if piece != "--" and piece in IMAGES:
                    screen.blit(IMAGES[piece], pygame.Rect(c * SQ_SIZE, r * SQ_SIZE, SQ_SIZE, SQ_SIZE))

    def draw_promotion_menu(self, screen, color_white):
        # 1. Fondo semi-transparente sobre el tablero
        overlay = pygame.Surface((BOARD_SIZE, BOARD_SIZE))
        overlay.set_alpha(160)
        overlay.fill((30, 30, 30))
        screen.blit(overlay, (0, 0))
        
        # 2. Rectángulo del contenedor
        menu_rect = pygame.Rect(BOARD_SIZE // 2 - 200, BOARD_SIZE // 2 - 60, 400, 120)
        pygame.draw.rect(screen, pygame.Color("#312e2b"), menu_rect)
        pygame.draw.rect(screen, pygame.Color("#bababa"), menu_rect, 3)
        
        # 3. Dibujar las 4 opciones de piezas
        p_color = 'w' if color_white else 'b'
        options = ['Q', 'R', 'B', 'N']
        self.promotion_option_rects = [] # Para detectar clics luego
        
        for i, opt in enumerate(options):
            piece_img = IMAGES[f"{p_color}{opt}"]
            x = menu_rect.x + (i * 100) + 10
            y = menu_rect.y + 10
            rect = pygame.Rect(x, y, 80, 80)
            screen.blit(pygame.transform.scale(piece_img, (80, 80)), rect)
            self.promotion_option_rects.append((rect, opt))