from __future__ import annotations

import pygame

from src.managers.asset_manager import AssetManager
from src.managers.level_manager import LevelData
from src.settings import COLOR_FLOOR, COLOR_WALL, TILE_SIZE


class Tilemap:
    """Grid of tiles built from a LevelData layout string."""

    WALL_CHARS = {"W"}

    def __init__(self, level_data: LevelData, asset_manager: AssetManager) -> None:
        self.cols = level_data.grid_cols
        self.rows = level_data.grid_rows
        self.grid: list[list[str]] = []

        self._floor_img = asset_manager.load_tile("floor")
        self._wall_img = asset_manager.load_tile("wall")
        self._floor_fallback = self._make_tile(COLOR_FLOOR)
        self._wall_fallback = self._make_tile(COLOR_WALL)

        self._parse(level_data)

    def _parse(self, level_data: LevelData) -> None:
        legend = level_data.legend
        for row_str in level_data.layout:
            row: list[str] = []
            for ch in row_str:
                cell_type = legend.get(ch, ch)
                row.append(cell_type)
            self.grid.append(row)

    @staticmethod
    def _make_tile(color: tuple[int, int, int]) -> pygame.Surface:
        surf = pygame.Surface((TILE_SIZE, TILE_SIZE))
        surf.fill(color)
        pygame.draw.rect(surf, (0, 0, 0), (0, 0, TILE_SIZE, TILE_SIZE), 1)
        return surf

    def is_walkable(self, gx: int, gy: int) -> bool:
        if gx < 0 or gy < 0 or gx >= self.cols or gy >= self.rows:
            return False
        return self.grid[gy][gx] != "wall"

    def cell_type(self, gx: int, gy: int) -> str:
        if gx < 0 or gy < 0 or gx >= self.cols or gy >= self.rows:
            return "wall"
        return self.grid[gy][gx]

    def draw(self, surface: pygame.Surface) -> None:
        for gy, row in enumerate(self.grid):
            for gx, cell in enumerate(row):
                x = gx * TILE_SIZE
                y = gy * TILE_SIZE
                if cell == "wall":
                    img = self._wall_img or self._wall_fallback
                else:
                    img = self._floor_img or self._floor_fallback
                surface.blit(img, (x, y))

    def pixel_width(self) -> int:
        return self.cols * TILE_SIZE

    def pixel_height(self) -> int:
        return self.rows * TILE_SIZE
