from abc import ABC, abstractmethod

class ChessVariant(ABC):
    """
    Esta es la interfaz que todas las variantes deben implementar.
    El Microkernel solo conoce estos métodos.
    """

    @abstractmethod
    def get_name(self):
        """Devuelve el nombre de la variante (ej. 'Ajedrez Estándar')"""
        pass

    @abstractmethod
    def get_piece_at(self, row, col):
        """Devuelve qué pieza hay en una posición (ej. 'wP' para peón blanco)"""
        pass

    @abstractmethod
    def handle_click(self, row, col):
        """
        Gestiona la lógica cuando el usuario hace clic. 
        Retorna True si el tablero cambió y debe redibujarse.
        """
        pass

    @abstractmethod
    def is_game_over(self):
        """Retorna un mensaje si el juego terminó, o None si sigue."""
        pass