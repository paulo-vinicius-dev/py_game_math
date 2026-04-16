# ============================================================
#  entities/player.py
#  Entidade do jogador com movimento WASD e colisão com tiles.
# ============================================================

from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from engine.entity import Entity

if TYPE_CHECKING:
    from engine.input_handler import InputHandler
    from engine.tilemap import TileMap

# Velocidade de movimento em pixels nativos por segundo
PLAYER_SPEED: float = 80.0


class Player(Entity):
    """
    Entidade controlada pelo jogador.

    Movimento:
        - Eixo lido via InputHandler.get_axis()
        - Diagonal normalizada (velocidade constante em todas as direções)
        - Colisão com tiles sólidos (separação por eixo)

    Como adicionar animação:
        1. Carregue frames via asset_manager.get_sprite_sheet()
        2. Adicione self.frames, self.frame_index, self.animation_timer
        3. Em update(), avance o timer e troque self.image pelo frame atual
    """

    def __init__(
        self,
        position: pygame.Vector2,
        image: pygame.Surface,
        speed: float = PLAYER_SPEED,
    ) -> None:
        super().__init__(position=position, image=image, z_offset=0, layer="entities")
        self.speed: float = speed
        self.add_tag("player")

    def update(
        self,
        dt: float,
        input_handler: InputHandler | None = None,
        tilemap: TileMap | None = None,
    ) -> None:  # type: ignore[override]
        """
        Atualiza posição do player com colisão.

        Args:
            dt:            Delta time em segundos.
            input_handler: InputHandler para ler eixos.
            tilemap:       TileMap para colisão com tiles sólidos.
        """
        if input_handler is None:
            super().update(dt)
            return

        axis = input_handler.get_axis()

        # Normaliza diagonal para que a velocidade seja igual em todas as direções
        if axis.length_squared() > 0:
            axis.normalize_ip()

        dx = axis.x * self.speed * dt
        dy = axis.y * self.speed * dt

        # Aplica movimento com colisão separada por eixo
        if tilemap is not None:
            self._move_with_collision(dx, dy, tilemap)
        else:
            self.position.x += dx
            self.position.y += dy

        # Clamp aos limites do mapa (se tilemap disponível)
        if tilemap is not None:
            self.position.x = max(0.0, min(self.position.x, tilemap.pixel_width  - self.rect.width))
            self.position.y = max(0.0, min(self.position.y, tilemap.pixel_height - self.rect.height))

        super().update(dt)

    def _move_with_collision(self, dx: float, dy: float, tilemap: "TileMap") -> None:
        """
        Move o player um eixo por vez e testa colisão.
        Separar os eixos evita que o player "grude" nos cantos.
        """
        # Eixo X
        self.position.x += dx
        self.rect.x = int(self.position.x)
        if self._is_colliding(tilemap):
            self.position.x -= dx
            self.rect.x = int(self.position.x)

        # Eixo Y
        self.position.y += dy
        self.rect.y = int(self.position.y)
        if self._is_colliding(tilemap):
            self.position.y -= dy
            self.rect.y = int(self.position.y)

    def _is_colliding(self, tilemap: "TileMap") -> bool:
        """
        Verifica se o rect atual colide com algum tile sólido.
        Testa os quatro cantos + centro das bordas para melhor precisão.
        """
        r = self.rect
        ts = tilemap.tile_size
        # Pontos de teste: quatro cantos + centro de cada borda
        test_points = [
            (r.left,       r.top),
            (r.right - 1,  r.top),
            (r.left,       r.bottom - 1),
            (r.right - 1,  r.bottom - 1),
            (r.centerx,    r.top),
            (r.centerx,    r.bottom - 1),
            (r.left,       r.centery),
            (r.right - 1,  r.centery),
        ]
        for px, py in test_points:
            col = px // ts
            row = py // ts
            if tilemap.is_solid(col, row):
                return True
        return False
