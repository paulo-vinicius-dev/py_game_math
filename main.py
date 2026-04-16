# ============================================================
#  main.py
#  Ponto de entrada do jogo.
#  Execute: python3 main.py
# ============================================================

from engine.game import Game
from scenes.demo_scene import DemoScene


def main() -> None:
    game = Game()
    game.scenes.push(DemoScene(game))
    game.run()


if __name__ == "__main__":
    main()
