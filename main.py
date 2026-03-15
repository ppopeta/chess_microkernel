import sys
from core.game_engine import GameEngine
from variants.standard_chess import StandardChess

def main():
    # 1. Elegimos la variante (Plug-in)
    # En el futuro, podrías hacer que el usuario elija esto
    variant = StandardChess()

    # 2. Pasamos la variante al Microkernel (Motor)
    # El motor no sabe qué reglas tiene, solo sabe jugar lo que le pases
    engine = GameEngine(variant)

    # 3. ¡A jugar!
    print(f"Iniciando: {variant.get_name()}")
    engine.start()

if __name__ == "__main__":
    main()
