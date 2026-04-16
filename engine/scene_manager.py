# ============================================================
#  engine/scene_manager.py
#  Pilha de cenas com push / pop / replace e callbacks de ciclo de vida.
# ============================================================

from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from engine.game import Game
    from scenes.base_scene import BaseScene


class SceneManager:
    """
    Gerencia uma pilha de cenas.

    - Somente a cena do topo recebe handle_event() e update().
    - draw() percorre a pilha de baixo para cima; cenas com
      `transparent = True` permitem ver as cenas abaixo (ex: pause menu).
    - Transições:
        push(scene)    → abre nova cena preservando a atual embaixo
        pop()          → fecha cena atual, retoma a anterior
        replace(scene) → troca a cena atual sem empilhar
    """

    def __init__(self, game: "Game") -> None:
        self._game = game
        self._stack: list["BaseScene"] = []

    # ----------------------------------------------------------
    #  Manipulação da pilha
    # ----------------------------------------------------------

    def push(self, scene: "BaseScene") -> None:
        """Empilha uma nova cena. A cena anterior fica pausada (não destruída)."""
        if self._stack:
            self._stack[-1].on_pause()
        self._stack.append(scene)
        scene.on_enter()

    def pop(self) -> None:
        """Remove a cena do topo. Retoma a cena anterior."""
        if not self._stack:
            return
        outgoing = self._stack.pop()
        outgoing.on_exit()
        if self._stack:
            self._stack[-1].on_resume()

    def replace(self, scene: "BaseScene") -> None:
        """Substitui a cena atual sem empilhar (ideal para transições de nível)."""
        if self._stack:
            self._stack[-1].on_exit()
            self._stack.pop()
        self._stack.append(scene)
        scene.on_enter()

    def clear_and_push(self, scene: "BaseScene") -> None:
        """Limpa toda a pilha e começa com uma cena nova (ex: voltar ao menu principal)."""
        while self._stack:
            self._stack[-1].on_exit()
            self._stack.pop()
        self._stack.append(scene)
        scene.on_enter()

    def current(self) -> "BaseScene | None":
        return self._stack[-1] if self._stack else None

    def is_empty(self) -> bool:
        return len(self._stack) == 0

    # ----------------------------------------------------------
    #  Loop principal — delegados pelo Game
    # ----------------------------------------------------------

    def handle_event(self, event: pygame.event.Event) -> None:
        """Entrega o evento apenas à cena ativa (topo)."""
        if self._stack:
            self._stack[-1].handle_event(event)

    def update(self, dt: float) -> None:
        """Atualiza apenas a cena ativa."""
        if self._stack:
            self._stack[-1].update(dt)

    def draw(self, surface: pygame.Surface) -> None:
        """
        Desenha a pilha de baixo para cima.
        Cenas opacas interrompem a passagem da pilha (não desenha as de baixo).
        """
        if not self._stack:
            return

        # Determina o índice mais baixo que deve ser desenhado
        draw_from = len(self._stack) - 1
        while draw_from > 0 and self._stack[draw_from].transparent:
            draw_from -= 1

        for scene in self._stack[draw_from:]:
            scene.draw(surface)
