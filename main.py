"""Punto de entrada principal del juego Neon Rhythm - Guitar Hero ED1."""

from controller.controller import GameController


def principal():
    """Inicializa y ejecuta el controlador principal del juego."""
    controller = GameController()
    controller.ejecutar()


if __name__ == "__main__":
    principal()
