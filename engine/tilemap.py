# ============================================================
#  engine/tilemap.py
#  Carregamento e consulta de mapas de tiles.
#  Formatos suportados: CSV, dict.
#  Tiled TMX: reservado via from_tmx() (requer pytmx).
# ============================================================

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterator, TYPE_CHECKING

import pygame

from engine import settings

if TYPE_CHECKING:
    from engine.camera import Camera

# Pasta raiz de assets
_ASSETS_ROOT = Path(__file__).resolve().parent.parent / "assets"


@dataclass
class TileDef:
    """
    Metadados de um tipo de tile.

    Attributes:
        tile_id:    ID numérico único.
        solid:      Se True, entidades não podem passar por este tile.
        sprite_key: Chave para AssetManager.get_sprite() (vazio = usar color).
        color:      Cor de fallback quando sprite_key está vazio ou não carregado.
        animated:   Reservado para tiles animados (frames de spritesheet).
    """

    tile_id: int
    solid: bool = False
    sprite_key: str = ""
    color: tuple[int, int, int] = (100, 100, 100)
    animated: bool = False


# Definições padrão usadas pela DemoScene
DEFAULT_TILE_DEFS: dict[int, TileDef] = {
    0: TileDef(tile_id=0, solid=False, color=(85, 160, 85)),    # grama
    1: TileDef(tile_id=1, solid=True,  color=(100, 80, 60)),    # parede/borda
    2: TileDef(tile_id=2, solid=True,  color=(45, 90, 45)),     # árvore
}


class TileMap:
    """
    Mapa de tiles com suporte a múltiplas camadas.

    Estrutura interna:
        layers["ground"] → list[list[int]]  (linha × coluna)
        tile_defs[id]    → TileDef

    Uso rápido:
        tilemap = TileMap.from_csv("assets/maps/demo.csv")
        for col, row, tile_id in tilemap.get_visible_tiles(camera):
            ...
    """

    def __init__(
        self,
        width: int,
        height: int,
        layers: dict[str, list[list[int]]],
        tile_defs: dict[int, TileDef] | None = None,
        tile_size: int = settings.TILE_SIZE,
    ) -> None:
        self.tile_size: int = tile_size
        self.width: int = width    # em tiles
        self.height: int = height  # em tiles
        self.layers: dict[str, list[list[int]]] = layers
        self.tile_defs: dict[int, TileDef] = tile_defs or dict(DEFAULT_TILE_DEFS)

    # ----------------------------------------------------------
    #  Propriedades derivadas
    # ----------------------------------------------------------

    @property
    def pixel_width(self) -> int:
        return self.width * self.tile_size

    @property
    def pixel_height(self) -> int:
        return self.height * self.tile_size

    # ----------------------------------------------------------
    #  Fábricas (loaders)
    # ----------------------------------------------------------

    @classmethod
    def from_csv(
        cls,
        path: str,
        layer_name: str = "ground",
        tile_defs: dict[int, TileDef] | None = None,
    ) -> "TileMap":
        """
        Carrega um mapa de um arquivo CSV.
        Cada célula contém um tile ID inteiro.

        Args:
            path:       Caminho relativo a partir da raiz do projeto
                        (ex: "assets/maps/demo.csv").
            layer_name: Nome da camada criada (padrão "ground").
            tile_defs:  Definições customizadas; usa DEFAULT_TILE_DEFS se None.
        """
        full_path = Path(__file__).resolve().parent.parent / path
        grid: list[list[int]] = []
        with open(full_path, newline="") as f:
            reader = csv.reader(f)
            for row in reader:
                if row:  # ignora linhas vazias
                    grid.append([int(cell.strip()) for cell in row])

        height = len(grid)
        width = max(len(row) for row in grid) if grid else 0
        return cls(
            width=width,
            height=height,
            layers={layer_name: grid},
            tile_defs=tile_defs,
        )

    @classmethod
    def from_dict(cls, data: dict) -> "TileMap":
        """
        Cria um TileMap a partir de um dicionário Python.

        Formato esperado:
            {
                "width": 10,
                "height": 10,
                "layers": {
                    "ground": [[0, 1, ...], ...],
                },
                "tile_defs": {          # opcional
                    0: {"solid": False, "color": (85, 160, 85)},
                    ...
                }
            }
        """
        raw_defs = data.get("tile_defs", {})
        tile_defs: dict[int, TileDef] = {}
        for tid, props in raw_defs.items():
            tile_defs[int(tid)] = TileDef(tile_id=int(tid), **props)

        return cls(
            width=data["width"],
            height=data["height"],
            layers=data["layers"],
            tile_defs=tile_defs or None,
        )

    @classmethod
    def from_tmx(cls, path: str) -> "TileMap":
        """
        [Reservado] Carrega mapa do formato Tiled .tmx.
        Requer pytmx: `pip install pytmx`
        """
        raise NotImplementedError(
            "TileMap.from_tmx() requer pytmx. "
            "Adicione 'pytmx>=3.32' ao requirements.txt e implemente este método."
        )

    # ----------------------------------------------------------
    #  Consultas
    # ----------------------------------------------------------

    def get_tile_id(self, layer: str, col: int, row: int) -> int:
        """Retorna o ID do tile em (col, row). Retorna -1 se fora dos limites."""
        if layer not in self.layers:
            return -1
        grid = self.layers[layer]
        if 0 <= row < len(grid) and 0 <= col < len(grid[row]):
            return grid[row][col]
        return -1

    def get_tile_def(self, tile_id: int) -> TileDef | None:
        return self.tile_defs.get(tile_id)

    def get_tile_rect(self, col: int, row: int) -> pygame.Rect:
        """Rect em espaço-mundo para a célula (col, row)."""
        return pygame.Rect(
            col * self.tile_size,
            row * self.tile_size,
            self.tile_size,
            self.tile_size,
        )

    def is_solid(self, col: int, row: int, layer: str = "ground") -> bool:
        """True se o tile em (col, row) é sólido."""
        tile_id = self.get_tile_id(layer, col, row)
        if tile_id < 0:
            return True  # fora do mapa = sólido (borda)
        tile_def = self.tile_defs.get(tile_id)
        return tile_def.solid if tile_def else False

    def pixel_to_tile(self, x: float, y: float) -> tuple[int, int]:
        """Converte posição em pixels para (col, row) no mapa."""
        return int(x // self.tile_size), int(y // self.tile_size)

    def get_visible_tiles(
        self,
        camera: Camera,
        layer: str = "ground",
    ) -> Iterator[tuple[int, int, int]]:
        """
        Itera somente os tiles dentro do viewport da câmera.
        Muito mais eficiente que iterar o mapa inteiro em mapas grandes.

        Yields:
            (col, row, tile_id)
        """
        cam_rect = camera.get_rect()
        ts = self.tile_size

        # Calcula range de tiles visíveis (com 1 tile de margem)
        col_start = max(0, cam_rect.left // ts - 1)
        col_end   = min(self.width,  cam_rect.right  // ts + 2)
        row_start = max(0, cam_rect.top  // ts - 1)
        row_end   = min(self.height, cam_rect.bottom // ts + 2)

        grid = self.layers.get(layer, [])
        for row in range(row_start, row_end):
            if row >= len(grid):
                continue
            for col in range(col_start, col_end):
                if col >= len(grid[row]):
                    continue
                yield col, row, grid[row][col]

    # ----------------------------------------------------------
    #  Debug
    # ----------------------------------------------------------

    def __repr__(self) -> str:
        layers_info = ", ".join(
            f"{k}({len(v)}x{len(v[0]) if v else 0})" for k, v in self.layers.items()
        )
        return f"TileMap({self.width}x{self.height}, layers=[{layers_info}])"
