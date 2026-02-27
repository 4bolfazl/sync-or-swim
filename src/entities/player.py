from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from src.entities.base import Entity
from src.settings import (
    ANIMATION_SPEED,
    COLOR_PLAYER_A,
    COLOR_PLAYER_B,
    PLAYER_MOVE_SPEED,
    TILE_SIZE,
)

if TYPE_CHECKING:
    from src.world.tilemap import Tilemap


class Player(Entity):

    def __init__(self, grid_x: int, grid_y: int, role: str):
        self.role = role
        self.fallback_color = COLOR_PLAYER_A if role == "player_a" else COLOR_PLAYER_B
        super().__init__(grid_x, grid_y)

        self.direction = "down"
        self.trapped = False
        self.moving = False
        self._target_gx = grid_x
        self._target_gy = grid_y
        self.current_state = "walk_down"

    def try_move(self, dx: int, dy: int, tilemap: Tilemap) -> None:
        if self.trapped or self.moving:
            return
        new_gx = self.grid_x + dx
        new_gy = self.grid_y + dy
        if tilemap.is_walkable(new_gx, new_gy):
            self._target_gx = new_gx
            self._target_gy = new_gy
            self.moving = True
            self._set_direction(dx, dy)

    def _set_direction(self, dx: int, dy: int) -> None:
        if dy > 0:
            self.direction = "down"
        elif dy < 0:
            self.direction = "up"
        elif dx < 0:
            self.direction = "left"
        elif dx > 0:
            self.direction = "right"

        new_state = f"walk_{self.direction}"
        if new_state != self.current_state:
            self.current_state = new_state
            self.frame_index = 0
            self.frame_timer = 0.0
            self._apply_frame()

    def freeze(self) -> None:
        self.trapped = True
        self.moving = False
        gx, gy = self.current_tile
        self.grid_x = gx
        self.grid_y = gy
        self._target_gx = gx
        self._target_gy = gy
        self.pixel_x = float(gx * TILE_SIZE)
        self.pixel_y = float(gy * TILE_SIZE)
        self.sync_rect()
        if "trapped" in self.frames:
            self.current_state = "trapped"
            self.frame_index = 0
            self._apply_frame()

    def unfreeze(self) -> None:
        self.trapped = False
        self.current_state = f"walk_{self.direction}"
        self._apply_frame()

    def reset_to(self, gx: int, gy: int) -> None:
        self.grid_x = gx
        self.grid_y = gy
        self._target_gx = gx
        self._target_gy = gy
        self.pixel_x = float(gx * TILE_SIZE)
        self.pixel_y = float(gy * TILE_SIZE)
        self.moving = False
        self.trapped = False
        self.direction = "down"
        self.current_state = "walk_down"
        self.frame_index = 0
        self._apply_frame()
        self.sync_rect()

    def update(self, dt: float) -> None:
        if self.moving:
            target_px = self._target_gx * TILE_SIZE
            target_py = self._target_gy * TILE_SIZE
            speed = PLAYER_MOVE_SPEED * TILE_SIZE * dt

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
            self.animate(dt, ANIMATION_SPEED)
        elif self.trapped:
            self.animate(dt, ANIMATION_SPEED)
        self.sync_rect()
