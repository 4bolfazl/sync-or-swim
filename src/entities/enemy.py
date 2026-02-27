from __future__ import annotations

import random
from typing import TYPE_CHECKING

import pygame

from src.entities.base import Entity
from src.settings import (
    ANIMATION_SPEED,
    COLOR_ENEMY,
    ENEMY_MOVE_INTERVAL,
    PLAYER_MOVE_SPEED,
    TILE_SIZE,
)

if TYPE_CHECKING:
    from src.world.tilemap import Tilemap


class Enemy(Entity):
    fallback_color = COLOR_ENEMY

    SPEED_FACTOR = 0.45

    def __init__(self, grid_x: int, grid_y: int, move_interval: float = ENEMY_MOVE_INTERVAL):
        super().__init__(grid_x, grid_y)
        self.current_state = "move"
        self.move_interval = move_interval
        self.moving = False
        self._target_gx = grid_x
        self._target_gy = grid_y
        self._heading: tuple[int, int] = random.choice(
            [(0, 1), (0, -1), (-1, 0), (1, 0)]
        )

    def update_ai(self, dt: float, tilemap: Tilemap) -> None:
        if self.moving:
            self._interpolate(dt)
            return
        self._pick_direction(tilemap)

    def _pick_direction(self, tilemap: Tilemap) -> None:
        hx, hy = self._heading
        nx, ny = self.grid_x + hx, self.grid_y + hy
        if tilemap.is_walkable(nx, ny):
            self._target_gx = nx
            self._target_gy = ny
            self.moving = True
            return

        directions = [(0, 1), (0, -1), (-1, 0), (1, 0)]
        random.shuffle(directions)
        for dx, dy in directions:
            if (dx, dy) == (-hx, -hy):
                continue
            nx, ny = self.grid_x + dx, self.grid_y + dy
            if tilemap.is_walkable(nx, ny):
                self._heading = (dx, dy)
                self._target_gx = nx
                self._target_gy = ny
                self.moving = True
                return

        rev_nx = self.grid_x - hx
        rev_ny = self.grid_y - hy
        if tilemap.is_walkable(rev_nx, rev_ny):
            self._heading = (-hx, -hy)
            self._target_gx = rev_nx
            self._target_gy = rev_ny
            self.moving = True

    def _interpolate(self, dt: float) -> None:
        target_px = self._target_gx * TILE_SIZE
        target_py = self._target_gy * TILE_SIZE
        speed = (PLAYER_MOVE_SPEED * self.SPEED_FACTOR) * TILE_SIZE * dt

        dx = target_px - self.pixel_x
        dy = target_py - self.pixel_y
        dist = (dx * dx + dy * dy) ** 0.5

        if dist <= speed:
            self.pixel_x = float(target_px)
            self.pixel_y = float(target_py)
            self.grid_x = self._target_gx
            self.grid_y = self._target_gy
            self.moving = False
        else:
            self.pixel_x += (dx / dist) * speed
            self.pixel_y += (dy / dist) * speed

    def update(self, dt: float) -> None:
        self.animate(dt, ANIMATION_SPEED)
        self.sync_rect()

    def reset_to(self, gx: int, gy: int) -> None:
        self.grid_x = gx
        self.grid_y = gy
        self._target_gx = gx
        self._target_gy = gy
        self.pixel_x = float(gx * TILE_SIZE)
        self.pixel_y = float(gy * TILE_SIZE)
        self.moving = False
        self._heading = random.choice([(0, 1), (0, -1), (-1, 0), (1, 0)])
        self.sync_rect()
