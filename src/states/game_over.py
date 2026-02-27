from __future__ import annotations

import pygame

from src.settings import COLOR_ACCENT, COLOR_BG, COLOR_TEXT
from src.states.base import State


class GameOverState(State):

    def enter(self) -> None:
        self._timer = 0.0
        self._ready = False

    def exit(self) -> None:
        pass

    def handle_event(self, event: pygame.event.Event) -> None:
        if not self._ready:
            return
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.game.change_state("menu")

    def update(self, dt: float) -> None:
        self._timer += dt
        if self._timer >= 2.0:
            self._ready = True

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill(COLOR_BG)
        w, h = surface.get_size()

        rt = self.game.render_text

        over_surf = rt("Oh no...", self.game.font_large, COLOR_ACCENT)
        over_rect = over_surf.get_rect(center=(w // 2, h // 3))
        surface.blit(over_surf, over_rect)

        msg_surf = rt(
            "Even apart, love finds a way. Try again?",
            self.game.font_small, COLOR_TEXT,
        )
        msg_rect = msg_surf.get_rect(center=(w // 2, h // 2))
        surface.blit(msg_surf, msg_rect)

        if self._ready:
            prompt_surf = rt("Press ENTER", self.game.font_small, COLOR_TEXT)
            prompt_rect = prompt_surf.get_rect(center=(w // 2, h * 2 // 3))
            surface.blit(prompt_surf, prompt_rect)
