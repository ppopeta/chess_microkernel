import chess
import pygame
import time
from core.board_renderer import BoardRenderer, WIDTH, HEIGHT, BOARD_SIZE


class GameEngine:

    def __init__(self, variant):
        pygame.init()
        pygame.mixer.init()

        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Chess Microkernel")

        self.renderer = BoardRenderer()
        self.variant = variant
        self.running = True

        # --- RELOJ ---
        self.white_time = 300
        self.black_time = 300
        self.increment = 3
        self.last_frame_time = time.time()

        # --- CONTROL ---
        self.waiting_for_promotion = False

        self.clock = pygame.time.Clock()

        # --- SONIDOS ---
        self.sounds = {
            "move": pygame.mixer.Sound("assets/sonidos/move.mp3"),
            "capture": pygame.mixer.Sound("assets/sonidos/capture.mp3"),
            "notify": pygame.mixer.Sound("assets/sonidos/notify.mp3")
        }

    # ---------------------------
    # LOOP PRINCIPAL
    # ---------------------------

    def start(self):
        while self.running:
            self.update_clock()
            self.handle_events()
            self.draw()
            pygame.display.flip()
            self.clock.tick(60)

    # ---------------------------
    # RELOJ
    # ---------------------------
    def format_time(self, seconds):
        minutes = int(seconds // 60)
        seconds = int(seconds % 60)
        return f"{minutes}:{seconds:02}"
    def update_clock(self):
        now = time.time()
        elapsed = now - self.last_frame_time
        self.last_frame_time = now
        if self.variant.logic_board.turn == chess.WHITE:
            self.white_time -= elapsed
        else:
            self.black_time -= elapsed
        self.white_time = max(0, self.white_time)
        self.black_time = max(0, self.black_time)

        if self.white_time <= 0:
            print("Negras ganan por tiempo")
            self.running = False

        if self.black_time <= 0:
            print("Blancas ganan por tiempo")
            self.running = False

    # ---------------------------
    # EVENTOS
    # ---------------------------

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                self.handle_mouse_click()

    # ---------------------------
    # CLICK
    # ---------------------------

    def handle_mouse_click(self):
        location = pygame.mouse.get_pos()
        if self.waiting_for_promotion:
            self.handle_promotion_click(location)
        else:
            self.handle_board_click(location)

    # ---------------------------
    # CLICK EN TABLERO
    # ---------------------------

    def handle_board_click(self, location):
        if location[0] >= BOARD_SIZE:
            return
        col = location[0] // (BOARD_SIZE // 8)
        row = location[1] // (BOARD_SIZE // 8)
        result = self.variant.handle_click(row, col)
        if result == "PROMOTION_REQUIRED":
            self.waiting_for_promotion = True
            return
        if result in self.sounds:
            self.sounds[result].play()
            if self.variant.logic_board.turn == chess.WHITE:
                self.black_time += self.increment
            else:
                self.white_time += self.increment

    # ---------------------------
    # CLICK PROMOCIÓN
    # ---------------------------

    def handle_promotion_click(self, location):
        for rect, opt in self.renderer.promotion_option_rects:
            if rect.collidepoint(location):
                piece_type = {
                    'Q': chess.QUEEN,
                    'R': chess.ROOK,
                    'B': chess.BISHOP,
                    'N': chess.KNIGHT
                }[opt]
                result = self.variant.complete_promotion(piece_type)
                if result in self.sounds:
                    self.sounds[result].play()
                self.waiting_for_promotion = False
                break

    # ---------------------------
    # DIBUJAR
    # ---------------------------

    def draw(self):
        self.renderer.draw_game_state(self.screen, self.variant,self)
        if self.waiting_for_promotion:
            white_promotes = self.variant.logic_board.turn
            self.renderer.draw_promotion_menu(self.screen, white_promotes)

