import pygame
# Importamos las constantes que acabamos de definir
from core.board_renderer import BoardRenderer, WIDTH, HEIGHT, BOARD_SIZE

class GameEngine:
    def __init__(self, variant):
        pygame.init()
        pygame.mixer.init()

        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.renderer = BoardRenderer()
        self.variant = variant
        self.running = True

        # PATHS CORREGIDOS: Sin ".." al inicio
        self.sounds = {
            "move": pygame.mixer.Sound("assets/sonidos/move.mp3"),
            "capture": pygame.mixer.Sound("assets/sonidos/capture.mp3"),
            "notify": pygame.mixer.Sound("assets/sonidos/notify.mp3")
        }

    def start(self):
        while self.running:
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    self.running = False
                
                elif e.type == pygame.MOUSEBUTTONDOWN:
                    location = pygame.mouse.get_pos()
                    
                    # Solo procesar si el clic es dentro del tablero (0-800)
                    if location[0] < BOARD_SIZE:
                        col = location[0] // (BOARD_SIZE // 8)
                        row = location[1] // (BOARD_SIZE // 8)
                        
                        resultado = self.variant.handle_click(row, col)
                        
                        if resultado in self.sounds:
                            self.sounds[resultado].play()
            
            # Dibujamos todo
            self.renderer.draw_game_state(self.screen, self.variant)
            pygame.display.flip()