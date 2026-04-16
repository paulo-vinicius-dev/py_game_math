# ============================================================
#  scenes/demo_scene.py
#  Cena de demonstração que exercita todos os sistemas da engine.
#  Roda sem nenhum asset externo (sprites, sons, fontes).
# ============================================================

from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from engine import settings
from engine.camera import Camera
from engine.entity import Entity
from engine.renderer import Renderer
from engine.tilemap import TileMap
from entities.player import Player
from scenes.base_scene import BaseScene

if TYPE_CHECKING:
    from engine.game import Game

# Tecla de debug (F1 = alternar overlays de debug)
KEY_DEBUG = pygame.K_F1


class DemoScene(BaseScene):
    """
    Demonstração da engine:
        - Mapa 20×16 carregado de CSV (tiles coloridos, sem PNG)
        - Jogador (retângulo azul) com movimento WASD
        - Colisão com tiles sólidos
        - Câmera com lerp suave seguindo o player
        - Y-sort: árvores que o player passa na frente/atrás
        - HUD: FPS + posição do player
        - Debug: F1 mostra rects de colisão e linhas de depth_y

    Para substituir por assets reais:
        1. Coloque PNGs em assets/sprites/
        2. Preencha tile_def.sprite_key nos TileDefs
        3. Troque get_placeholder() por game.asset_manager.get_sprite()
    """

    def __init__(self, game: "Game") -> None:
        super().__init__(game)
        self._debug: bool = False

        # Serviços — inicializados em on_enter()
        self.tilemap: TileMap
        self.camera: Camera
        self.renderer: Renderer
        self.player: Player
        self.entities: list[Entity] = []

    # ----------------------------------------------------------
    #  Ciclo de vida
    # ----------------------------------------------------------

    def on_enter(self) -> None:
        assets = self.game.asset_manager

        # Mapa
        self.tilemap = TileMap.from_csv("assets/maps/demo.csv")

        # Câmera
        self.camera = Camera()

        # Renderer
        self.renderer = Renderer()

        # Player (retângulo azul 12×16)
        player_img = assets.get_placeholder(12, 16, (80, 120, 220))
        self.player = Player(
            position=pygame.Vector2(
                self.tilemap.tile_size * 5,
                self.tilemap.tile_size * 5,
            ),
            image=player_img,
        )
        self.entities.append(self.player)
        self.camera.set_target(self.player)

        # Árvores decorativas (entidades estáticas para demo do Y-sort)
        # Posições estratégicas para que o player passe na frente e atrás
        tree_positions = [
            (3, 3), (15, 3), (7, 6), (12, 8), (3, 8), (17, 13),
        ]
        for col, row in tree_positions:
            tree = self._make_tree(col, row)
            self.entities.append(tree)

        # Fonte para HUD
        self._font = assets.get_font("", 8)   # fonte padrão pygame, size 8

    def on_exit(self) -> None:
        self.entities.clear()

    # ----------------------------------------------------------
    #  Loop
    # ----------------------------------------------------------

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.game.quit()
            if event.key == KEY_DEBUG:
                self._debug = not self._debug

    def update(self, dt: float) -> None:
        # Input → player
        self.player.update(
            dt,
            input_handler=self.game.input,
            tilemap=self.tilemap,
        )

        # Câmera
        self.camera.update(
            dt,
            world_pixel_w=self.tilemap.pixel_width,
            world_pixel_h=self.tilemap.pixel_height,
        )

        # Prepara renderer
        self.renderer.clear()
        for entity in self.entities:
            self.renderer.add(entity)

    def draw(self, surface: pygame.Surface) -> None:
        # 1. Tilemap
        self.renderer.draw_tilemap(surface, self.tilemap, self.camera, self.game.asset_manager)

        # 2. Entidades (Y-sort)
        self.renderer.draw_entities(surface, self.camera)

        # 3. Debug overlays (F1)
        if self._debug:
            self.renderer.draw_collision_rects(surface, self.tilemap, self.camera)
            self.renderer.draw_entity_depth(surface, self.camera)

        # 4. HUD (espaço-tela, sem câmera)
        self._draw_hud(surface)

    # ----------------------------------------------------------
    #  HUD
    # ----------------------------------------------------------

    def _draw_hud(self, surface: pygame.Surface) -> None:
        fps = self.game.clock.get_fps()
        px  = int(self.player.position.x)
        py  = int(self.player.position.y)

        lines = [
            f"FPS: {fps:.0f}",
            f"Player: ({px}, {py})",
            f"[F1] Debug: {'ON' if self._debug else 'OFF'}",
            f"[ESC] Sair",
        ]

        pad = 2
        x, y = 4, 4
        for text in lines:
            # Sombra
            shadow = self._font.render(text, False, (0, 0, 0))
            surface.blit(shadow, (x + 1, y + 1))
            # Texto
            rendered = self._font.render(text, False, settings.COLOR_DEBUG_TEXT)
            surface.blit(rendered, (x, y))
            y += rendered.get_height() + pad

    # ----------------------------------------------------------
    #  Fábrica auxiliar
    # ----------------------------------------------------------

    def _make_tree(self, col: int, row: int) -> Entity:
        """
        Cria uma árvore placeholder (16×32 verde escuro).
        A árvore é mais alta que um tile, por isso usa z_offset=0
        e a altura extra já contribui para o depth_y correto.
        """
        ts = self.tilemap.tile_size
        img = self.game.asset_manager.get_placeholder(16, 32, (45, 90, 45))
        # Alinha o "pé" da árvore com a borda inferior do tile
        pos = pygame.Vector2(col * ts, row * ts - 16)
        tree = Entity(position=pos, image=img, z_offset=0, layer="entities")
        tree.add_tag("tree")
        tree.add_tag("solid")
        return tree
