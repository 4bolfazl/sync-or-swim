from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

from src.settings import TILE_SIZE

if TYPE_CHECKING:
    from src.managers.asset_manager import AssetManager


class Entity(pygame.sprite.Sprite):
    fallback_color: tuple[int, int, int] = (255, 0, 255)

    def __init__(self, grid_x: int, grid_y: int):
        super().__init__()
        self.grid_x = grid_x
        self.grid_y = grid_y
        self.pixel_x = float(grid_x * TILE_SIZE)
        self.pixel_y = float(grid_y * TILE_SIZE)

        self.frames: dict[str, list[pygame.Surface]] = {}
        self.current_state = "idle"
        self.frame_index = 0
        self.frame_timer = 0.0

        self.image = self._make_fallback()
        self.rect = self.image.get_rect(topleft=(int(self.pixel_x), int(self.pixel_y)))

    def _make_fallback(self) -> pygame.Surface:
        surf = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
        margin = 4
        pygame.draw.rect(
            surf, self.fallback_color,
            (margin, margin, TILE_SIZE - margin * 2, TILE_SIZE - margin * 2),
        )
        return surf

    def load_sprites(self, asset_manager: AssetManager, folder: str) -> None:
        loaded = asset_manager.load_entity_frames(folder)
        if loaded:
            self.frames = loaded
            self._apply_frame()

    def _apply_frame(self) -> None:
        frames = self.frames.get(self.current_state)
        if not frames:
            return
        self.frame_index = self.frame_index % len(frames)
        self.image = frames[self.frame_index]

    def animate(self, dt: float, speed: float = 0.15) -> None:
        frames = self.frames.get(self.current_state)
        if not frames or len(frames) <= 1:
            return
        self.frame_timer += dt
        if self.frame_timer >= speed:
            self.frame_timer -= speed
            self.frame_index = (self.frame_index + 1) % len(frames)
            self.image = frames[self.frame_index]

    @property
    def current_tile(self) -> tuple[int, int]:
        cx = self.pixel_x + TILE_SIZE / 2
        cy = self.pixel_y + TILE_SIZE / 2
        return int(cx // TILE_SIZE), int(cy // TILE_SIZE)

    def sync_rect(self) -> None:
        self.rect.topleft = (int(self.pixel_x), int(self.pixel_y))

    def update(self, dt: float) -> None:
        self.animate(dt)
        self.sync_rect()

    def draw(self, surface: pygame.Surface) -> None:
        surface.blit(self.image, self.rect)
