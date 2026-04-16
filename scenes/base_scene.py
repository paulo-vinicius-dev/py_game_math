# ============================================================
#  scenes/base_scene.py
#  Classe abstrata que todas as cenas devem herdar.
# ============================================================

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from engine.game import Game


class BaseScene(ABC):
    """
    Interface que toda cena do jogo deve implementar.

    Ciclo de vida:
        on_enter()  — chamado quando a cena vira a ativa (push ou replace)
        on_exit()   — chamado antes de ser removida da pilha
        on_pause()  — chamado quando outra cena é empilhada sobre esta
        on_resume() — chamado quando a cena do topo é removida e esta volta ao foco

    Loop por frame (apenas quando cena está no topo):
        handle_event(event)
        update(dt)
        draw(surface)

    Atributos:
        transparent: Se True, o SceneManager desenha as cenas abaixo desta
                     antes de desenhar esta. Útil para pause menus e overlays.
    """

    def __init__(self, game: "Game") -> None:
        self.game = game
        self.transparent: bool = False

    # ----------------------------------------------------------
    #  Ciclo de vida
    # ----------------------------------------------------------

    def on_enter(self) -> None:
        """Chamado uma vez quando a cena se torna ativa. Override para setup."""

    def on_exit(self) -> None:
        """Chamado uma vez antes de a cena ser destruída. Override para limpeza."""

    def on_pause(self) -> None:
        """Chamado quando uma cena é empilhada sobre esta."""

    def on_resume(self) -> None:
        """Chamado quando esta cena volta ao topo (pop da cena acima)."""

    # ----------------------------------------------------------
    #  Loop principal
    # ----------------------------------------------------------

    @abstractmethod
    def handle_event(self, event: pygame.event.Event) -> None:
        """Trata eventos pygame (teclado, mouse, janela, etc.)."""

    @abstractmethod
    def update(self, dt: float) -> None:
        """
        Atualiza a lógica da cena.

        Args:
            dt: Delta time em segundos desde o último frame.
        """

    @abstractmethod
    def draw(self, surface: pygame.Surface) -> None:
        """
        Desenha a cena na superfície fornecida.

        Args:
            surface: Superfície nativa (320×180) do Game.
        """
