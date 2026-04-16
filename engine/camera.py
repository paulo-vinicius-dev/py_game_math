# ============================================================
#  engine/camera.py
#  Câmera com lerp suave e clamp aos limites do mundo.
# ============================================================

from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from engine import settings

if TYPE_CHECKING:
    from engine.entity import Entity


class Camera:
    """
    Câmera 2D que segue uma entidade alvo com interpolação linear (lerp).

    Coordenadas:
        - `position` é o canto superior esquerdo da câmera em espaço-mundo.
        - world_to_screen(pos) converte pos-mundo → pos-tela.
        - screen_to_world(pos) faz o inverso.

    Uso típico:
        camera = Camera()
        camera.set_target(player)
        # no update():
        camera.update(dt, tilemap.pixel_width, tilemap.pixel_height)
        # no draw():
        offset = camera.position
        entity.draw(surface, offset)
    """

    def __init__(self, lerp: float | None = None) -> None:
        self.position: pygame.Vector2 = pygame.Vector2(0, 0)
        self.lerp_speed: float = lerp if lerp is not None else settings.CAMERA_LERP
        self._target: Entity | None = None

    # ----------------------------------------------------------
    #  Configuração
    # ----------------------------------------------------------

    def set_target(self, entity: Entity) -> None:
        """Define a entidade que a câmera deve seguir."""
        self._target = entity
        # Snap imediato na primeira atribuição
        self._snap_to_target()

    def _snap_to_target(self) -> None:
        if self._target is None:
            return
        cx = self._target.rect.centerx - settings.SCREEN_W / 2
        cy = self._target.rect.centery - settings.SCREEN_H / 2
        self.position = pygame.Vector2(cx, cy)

    # ----------------------------------------------------------
    #  Update
    # ----------------------------------------------------------

    def update(
        self,
        dt: float,
        world_pixel_w: int,
        world_pixel_h: int,
    ) -> None:
        """
        Move a câmera suavemente em direção ao alvo e clamp aos limites do mundo.

        Args:
            dt:            Delta time em segundos.
            world_pixel_w: Largura total do mundo em pixels.
            world_pixel_h: Altura total do mundo em pixels.
        """
        if self._target is not None:
            target_x = self._target.rect.centerx - settings.SCREEN_W / 2
            target_y = self._target.rect.centery - settings.SCREEN_H / 2

            # Lerp independente de frame-rate
            factor = 1.0 - (1.0 - self.lerp_speed) ** (dt * 60)
            self.position.x += (target_x - self.position.x) * factor
            self.position.y += (target_y - self.position.y) * factor

        # Clamp: câmera não mostra além dos limites do mapa
        max_x = max(0.0, world_pixel_w - settings.SCREEN_W)
        max_y = max(0.0, world_pixel_h - settings.SCREEN_H)
        self.position.x = max(0.0, min(self.position.x, max_x))
        self.position.y = max(0.0, min(self.position.y, max_y))

    # ----------------------------------------------------------
    #  Transformações
    # ----------------------------------------------------------

    def world_to_screen(self, world_pos: pygame.Vector2) -> pygame.Vector2:
        """Converte coordenada de mundo para coordenada de tela."""
        return world_pos - self.position

    def screen_to_world(self, screen_pos: pygame.Vector2) -> pygame.Vector2:
        """Converte coordenada de tela para coordenada de mundo."""
        return screen_pos + self.position

    def get_rect(self) -> pygame.Rect:
        """Retorna o Rect em espaço-mundo que a câmera enxerga."""
        return pygame.Rect(
            int(self.position.x),
            int(self.position.y),
            settings.SCREEN_W,
            settings.SCREEN_H,
        )

    # ----------------------------------------------------------
    #  Shake (efeito de tremor — futuro)
    # ----------------------------------------------------------
    # Para adicionar screen-shake:
    #   1. Adicione self._shake_offset: Vector2 = Vector2(0, 0)
    #   2. Em world_to_screen(), some _shake_offset ao resultado
    #   3. Em update(), atualize _shake_offset com decay ao longo do tempo
