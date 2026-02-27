from __future__ import annotations

import pygame

from src.entities.base import Entity
from src.settings import COLOR_TRAP, TILE_SIZE


class Trap(Entity):
    fallback_color = COLOR_TRAP

    def __init__(self, grid_x: int, grid_y: int):
        super().__init__(grid_x, grid_y)
        self.current_state = "idle"
        self.active = True

    def destroy(self) -> None:
        self.active = False
        self.kill()

    def update(self, dt: float) -> None:
        self.animate(dt, 0.3)
        self.sync_rect()
