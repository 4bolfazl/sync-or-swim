from __future__ import annotations

import pygame

from src.entities.base import Entity
from src.settings import COLOR_PROJECTILE, PROJECTILE_RANGE, PROJECTILE_SPEED, TILE_SIZE

_DIR_TO_STATE = {
    (0, -1): "up",
    (0, 1): "down",
    (-1, 0): "left",
    (1, 0): "right",
}


class Projectile(Entity):
    fallback_color = COLOR_PROJECTILE

    def __init__(self, grid_x: int, grid_y: int, dx: int, dy: int):
        super().__init__(grid_x, grid_y)
        self.dx = dx
        self.dy = dy
        self.current_state = _DIR_TO_STATE.get((dx, dy), "down")
        self.tiles_travelled = 0.0
        self.active = True

        size = TILE_SIZE // 3
        offset = (TILE_SIZE - size) // 2
        self.image = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        pygame.draw.rect(self.image, self.fallback_color, (offset, offset, size, size))

    def update(self, dt: float) -> None:
        if not self.active:
            return

        move = PROJECTILE_SPEED * TILE_SIZE * dt
        self.pixel_x += self.dx * move
        self.pixel_y += self.dy * move
        self.tiles_travelled += PROJECTILE_SPEED * dt

        if self.tiles_travelled >= PROJECTILE_RANGE:
            self.active = False
            self.kill()

        self.animate(dt, 0.1)
        self.sync_rect()

    @property
    def grid_pos(self) -> tuple[int, int]:
        cx = self.pixel_x + TILE_SIZE / 2
        cy = self.pixel_y + TILE_SIZE / 2
        return int(cx // TILE_SIZE), int(cy // TILE_SIZE)
