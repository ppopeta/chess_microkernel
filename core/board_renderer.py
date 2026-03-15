import pygame
import os

# 1. Definimos las constantes globales del renderizador
BOARD_SIZE = 800  # Tamaño del área de juego (800x800)
PANEL_WIDTH = 400 # Espacio para el historial
WIDTH = BOARD_SIZE + PANEL_WIDTH # 1200px totales
HEIGHT = BOARD_SIZE # 800px totales
DIMENSION = 8
SQ_SIZE = BOARD_SIZE // DIMENSION # 100px por casilla

IMAGES = {}

class BoardRenderer:
    def __init__(self):
        pygame.font.init() # Inicializa fuentes para el historial
        
        # SOLUCIÓN AL ERROR: Definimos font_main que es la que usa draw_side_panel
        self.font_main = pygame.font.SysFont("Arial", 28, bold=True)
        self.font_moves = pygame.font.SysFont("Consolas", 18)
        
        # Cargar imágenes de piezas
        self.load_images()
        
        # Superficie para el resaltado de última jugada
        self.highlight_surf = pygame.Surface((SQ_SIZE, SQ_SIZE))
        self.highlight_surf.set_alpha(100) 
        self.highlight_surf.fill(pygame.Color("#dbc458"))
        
        # Superficie para movimientos posibles (círculos)
        self.dot_surf = pygame.Surface((SQ_SIZE, SQ_SIZE), pygame.SRCALPHA)

    def load_images(self):
        pieces = ['wP', 'wR', 'wN', 'wB', 'wK', 'wQ', 'bP', 'bR', 'bN', 'bB', 'bK', 'bQ']
        for piece in pieces:
            # os.path.join asegura compatibilidad entre Windows/Linux
            path = os.path.join("assets", "pieces_png", f"{piece}.png")
            if os.path.exists(path):
                IMAGES[piece] = pygame.transform.scale(
                    pygame.image.load(path), (SQ_SIZE, SQ_SIZE)
                )
            else:
                print(f"⚠️ Advertencia: No se encontró {path}")

    def draw_game_state(self, screen, variant):
        """Dibuja todos los elementos del juego en orden."""
        self.draw_board(screen)
        self.draw_highlights(screen, variant)
        self.draw_possible_moves(screen, variant)
        self.draw_pieces(screen, variant)
        self.draw_side_panel(screen, variant) # Dibuja el historial a la derecha

    def draw_board(self, screen):
        """Dibuja los cuadros claros y oscuros del tablero."""
        colors = [pygame.Color("#eeeed2"), pygame.Color("#769656")]
        for r in range(DIMENSION):
            for c in range(DIMENSION):
                color = colors[((r + c) % 2)]
                pygame.draw.rect(screen, color, pygame.Rect(c * SQ_SIZE, r * SQ_SIZE, SQ_SIZE, SQ_SIZE))

    def draw_side_panel(self, screen, variant):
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
        history = variant.get_move_history() 
        for i, move in enumerate(history[-26:]): # Mostramos los últimos 26 movimientos
            # Organizamos en dos columnas dentro del panel
            col_x = BOARD_WIDTH + 25 if i < 13 else BOARD_WIDTH + 210
            row_y = 70 + (i % 13) * 35
            
            # El número de jugada total (puedes ajustar el índice si prefieres pares)
            move_text = f"{i + 1}. {move}"
            move_surf = self.font_moves.render(move_text, True, pygame.Color("#ffffff"))
            screen.blit(move_surf, (col_x, row_y))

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