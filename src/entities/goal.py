from __future__ import annotations

import pygame

from src.entities.base import Entity
from src.settings import COLOR_GOAL, TILE_SIZE


class Goal(Entity):
    fallback_color = COLOR_GOAL

    def __init__(self, grid_x: int, grid_y: int):
        super().__init__(grid_x, grid_y)
        self.current_state = "frame"
        self._pulse_timer = 0.0

    def update(self, dt: float) -> None:
        if self.frames:
            self.animate(dt, 0.4)
        else:
            self._pulse_timer += dt
            alpha = int(180 + 75 * __import__("math").sin(self._pulse_timer * 3))
            self.image = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
            margin = 8
            pygame.draw.rect(
                self.image,
                (*COLOR_GOAL, min(alpha, 255)),
                (margin, margin, TILE_SIZE - margin * 2, TILE_SIZE - margin * 2),
                border_radius=6,
            )
        self.sync_rect()
