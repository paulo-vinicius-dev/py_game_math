# ============================================================
#  engine/asset_manager.py
#  Carrega e cacheia sprites, sons e fontes.
#  Todos os métodos são lazy: carregam apenas na primeira chamada.
# ============================================================

from __future__ import annotations

import os
from pathlib import Path
from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    pass

# Pasta raiz de assets relativa ao main.py
_ASSETS_ROOT = Path(__file__).resolve().parent.parent / "assets"


class AssetManager:
    """
    Gerenciador centralizado de assets com cache por chave string.

    Sprites  → assets/sprites/<path>
    Sons     → assets/sounds/<path>
    Fontes   → assets/fonts/<path>

    Placeholder surfaces são geradas em memória (sem I/O, sem cache).
    """

    def __init__(self) -> None:
        self._sprites: dict[str, pygame.Surface] = {}
        self._sounds: dict[str, pygame.mixer.Sound] = {}
        self._fonts: dict[tuple[str, int], pygame.font.Font] = {}
        self._assets_root = _ASSETS_ROOT

    # ----------------------------------------------------------
    #  Sprites
    # ----------------------------------------------------------

    def get_sprite(
        self,
        path: str,
        colorkey: tuple[int, int, int] | None = None,
        alpha: bool = True,
    ) -> pygame.Surface:
        """
        Carrega um sprite de assets/sprites/<path>.

        Args:
            path:     Caminho relativo dentro de assets/sprites/.
            colorkey: Cor de transparência (opcional, ex: (255, 0, 255)).
            alpha:    Se True, usa convert_alpha(); senão, convert() + colorkey.
        """
        if path not in self._sprites:
            full = self._assets_root / "sprites" / path
            surface = pygame.image.load(str(full))
            if alpha:
                surface = surface.convert_alpha()
            else:
                surface = surface.convert()
                if colorkey is not None:
                    surface.set_colorkey(colorkey)
            self._sprites[path] = surface
        return self._sprites[path]

    def get_sprite_sheet(
        self,
        path: str,
        tile_w: int,
        tile_h: int,
        colorkey: tuple[int, int, int] | None = None,
        alpha: bool = True,
    ) -> list[pygame.Surface]:
        """
        Corta um spritesheet em tiles de tile_w × tile_h.
        Retorna lista em ordem: esquerda→direita, cima→baixo.

        O sheet completo é cacheado sob a chave `path`;
        os tiles cortados são cacheados sob `path[i]`.
        """
        sheet = self.get_sprite(path, colorkey=colorkey, alpha=alpha)
        cols = sheet.get_width() // tile_w
        rows = sheet.get_height() // tile_h
        frames: list[pygame.Surface] = []
        for row in range(rows):
            for col in range(cols):
                key = f"{path}[{row * cols + col}]"
                if key not in self._sprites:
                    frame = sheet.subsurface(
                        pygame.Rect(col * tile_w, row * tile_h, tile_w, tile_h)
                    ).copy()
                    self._sprites[key] = frame
                frames.append(self._sprites[key])
        return frames

    def has_sprite(self, path: str) -> bool:
        """True se o sprite já está em cache OU o arquivo existe em disco."""
        if path in self._sprites:
            return True
        return (self._assets_root / "sprites" / path).is_file()

    # ----------------------------------------------------------
    #  Sons
    # ----------------------------------------------------------

    def get_sound(self, path: str) -> pygame.mixer.Sound:
        """
        Carrega um som de assets/sounds/<path>.
        Requer que pygame.mixer esteja inicializado (feito em Game.__init__).
        """
        if path not in self._sounds:
            full = self._assets_root / "sounds" / path
            self._sounds[path] = pygame.mixer.Sound(str(full))
        return self._sounds[path]

    # ----------------------------------------------------------
    #  Fontes
    # ----------------------------------------------------------

    def get_font(self, path: str, size: int) -> pygame.font.Font:
        """
        Carrega uma fonte de assets/fonts/<path> no tamanho `size`.
        path="" usa a fonte padrão do pygame.
        """
        key = (path, size)
        if key not in self._fonts:
            if path == "":
                self._fonts[key] = pygame.font.Font(None, size)
            else:
                full = self._assets_root / "fonts" / path
                self._fonts[key] = pygame.font.Font(str(full), size)
        return self._fonts[key]

    # ----------------------------------------------------------
    #  Placeholder (sem I/O, sem cache)
    # ----------------------------------------------------------

    def get_placeholder(
        self,
        w: int,
        h: int,
        color: tuple[int, int, int],
        alpha: int = 255,
    ) -> pygame.Surface:
        """
        Retorna uma Surface sólida colorida para usar no lugar de sprites
        ainda não criados. Gerada em memória, não é cacheada.
        """
        if alpha < 255:
            surf = pygame.Surface((w, h), pygame.SRCALPHA)
            surf.fill((*color, alpha))
        else:
            surf = pygame.Surface((w, h))
            surf.fill(color)
        return surf

    # ----------------------------------------------------------
    #  Utilitários
    # ----------------------------------------------------------

    def clear_cache(self) -> None:
        """Limpa todos os caches (útil em transições de cena pesadas)."""
        self._sprites.clear()
        self._sounds.clear()
        self._fonts.clear()

    def preload(self, manifest: dict[str, str]) -> None:
        """
        Pré-carrega sprites listados em um dicionário { chave: path }.
        Útil para telas de loading.
        Exemplo: preload({"player": "player.png", "tiles": "tileset.png"})
        """
        for path in manifest.values():
            self.get_sprite(path)
