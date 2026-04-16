# ============================================================
#  engine/renderer.py
#  Pipeline de renderização: tilemap → Y-sort entities → UI.
# ============================================================

from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from engine.asset_manager import AssetManager
    from engine.camera import Camera
    from engine.entity import Entity
    from engine.tilemap import TileMap


class Renderer:
    """
    Responsável por ordenar e desenhar todos os elementos visuais.

    Pipeline por frame:
        1. draw_tilemap()  — tiles do chão (sem Y-sort, sempre atrás)
        2. draw_entities() — entidades Y-sortadas (pseudo-3D)
        3. (futuro) draw_ui() — HUD/overlay por cima de tudo

    Uso:
        renderer = Renderer()
        # no update da cena:
        renderer.clear()
        renderer.add(player)
        renderer.add(tree)
        # no draw da cena:
        renderer.draw_all(surface, tilemap, camera, assets)
    """

    def __init__(self) -> None:
        # Buckets por layer; "entities" é o principal para Y-sort
        self._layers: dict[str, list["Entity"]] = {}

    # ----------------------------------------------------------
    #  Gerenciamento de entidades
    # ----------------------------------------------------------

    def clear(self) -> None:
        """Limpa todos os buckets. Chame no início de cada frame."""
        for bucket in self._layers.values():
            bucket.clear()

    def add(self, entity: "Entity") -> None:
        """Adiciona entidade ao bucket correspondente ao seu layer."""
        layer = entity.layer
        if layer not in self._layers:
            self._layers[layer] = []
        self._layers[layer].append(entity)

    def add_many(self, entities: list["Entity"]) -> None:
        for e in entities:
            self.add(e)

    # ----------------------------------------------------------
    #  Draw: Tilemap
    # ----------------------------------------------------------

    def draw_tilemap(
        self,
        surface: pygame.Surface,
        tilemap: "TileMap",
        camera: "Camera",
        assets: "AssetManager",
        layer: str = "ground",
    ) -> None:
        """
        Desenha apenas os tiles visíveis na viewport.
        Usa sprite do AssetManager se disponível; caso contrário, rectangle colorido.
        """
        ts = tilemap.tile_size
        cam_pos = camera.position

        for col, row, tile_id in tilemap.get_visible_tiles(camera, layer=layer):
            tile_def = tilemap.tile_defs.get(tile_id)
            if tile_def is None:
                continue

            screen_x = col * ts - int(cam_pos.x)
            screen_y = row * ts - int(cam_pos.y)

            if tile_def.sprite_key and assets.has_sprite(tile_def.sprite_key):
                sprite = assets.get_sprite(tile_def.sprite_key)
                surface.blit(sprite, (screen_x, screen_y))
            else:
                pygame.draw.rect(
                    surface,
                    tile_def.color,
                    pygame.Rect(screen_x, screen_y, ts, ts),
                )

    # ----------------------------------------------------------
    #  Draw: Entidades (Y-sort)
    # ----------------------------------------------------------

    def draw_entities(
        self,
        surface: pygame.Surface,
        camera: "Camera",
        layer: str = "entities",
    ) -> None:
        """
        Desenha entidades do layer especificado em ordem de depth_y.
        Entidades mais abaixo na tela (maior depth_y) são desenhadas por cima.
        """
        bucket = self._layers.get(layer, [])
        # Y-sort: ordena pelo "pé" de cada entidade
        sorted_entities = sorted(bucket, key=lambda e: e.depth_y)
        for entity in sorted_entities:
            if entity.visible:
                entity.draw(surface, camera.position)

    # ----------------------------------------------------------
    #  Draw: UI (overlay — não afetada pela câmera)
    # ----------------------------------------------------------

    def draw_ui(
        self,
        surface: pygame.Surface,
        layer: str = "ui",
    ) -> None:
        """
        Desenha entidades do layer "ui" sem offset de câmera.
        Ideal para HUD, barras de vida, menus.
        """
        bucket = self._layers.get(layer, [])
        for entity in bucket:
            if entity.visible:
                surface.blit(entity.image, (int(entity.position.x), int(entity.position.y)))

    # ----------------------------------------------------------
    #  Draw: All-in-one
    # ----------------------------------------------------------

    def draw_all(
        self,
        surface: pygame.Surface,
        tilemap: "TileMap",
        camera: "Camera",
        assets: "AssetManager",
        tile_layer: str = "ground",
        entity_layer: str = "entities",
    ) -> None:
        """
        Pipeline completo: tilemap → entities (Y-sort) → UI.
        Conveniente para cenas simples; cenas complexas podem chamar
        cada método separadamente para inserir efeitos entre as etapas.
        """
        self.draw_tilemap(surface, tilemap, camera, assets, layer=tile_layer)
        self.draw_entities(surface, camera, layer=entity_layer)
        self.draw_ui(surface)

    # ----------------------------------------------------------
    #  Debug
    # ----------------------------------------------------------

    def draw_collision_rects(
        self,
        surface: pygame.Surface,
        tilemap: "TileMap",
        camera: "Camera",
        color: tuple = (255, 0, 0),
    ) -> None:
        """Desenha bordas vermelhas nos tiles sólidos (útil para debug)."""
        ts = tilemap.tile_size
        cam_pos = camera.position
        for col, row, tile_id in tilemap.get_visible_tiles(camera):
            if tilemap.is_solid(col, row):
                rect = pygame.Rect(
                    col * ts - int(cam_pos.x),
                    row * ts - int(cam_pos.y),
                    ts,
                    ts,
                )
                pygame.draw.rect(surface, color, rect, 1)

    def draw_entity_depth(
        self,
        surface: pygame.Surface,
        camera: "Camera",
        layer: str = "entities",
        color: tuple = (255, 255, 0),
    ) -> None:
        """Desenha uma linha horizontal no depth_y de cada entidade (debug Y-sort)."""
        cam_pos = camera.position
        for entity in self._layers.get(layer, []):
            screen_y = int(entity.depth_y - cam_pos.y)
            screen_x = int(entity.position.x - cam_pos.x)
            pygame.draw.line(
                surface, color,
                (screen_x, screen_y),
                (screen_x + entity.rect.width, screen_y),
                1,
            )
