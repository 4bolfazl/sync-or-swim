from __future__ import annotations

import pygame

from src.settings import COLOR_ACCENT, COLOR_BG, COLOR_TEXT, TITLE
from src.states.base import State


class MenuState(State):

    def enter(self) -> None:
        self._blink_timer = 0.0
        self._show_prompt = True

    def exit(self) -> None:
        pass

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                self.game.level_manager.reset()
                self.game.change_state("playing")

    def update(self, dt: float) -> None:
        self._blink_timer += dt
        if self._blink_timer >= 0.6:
            self._blink_timer = 0.0
            self._show_prompt = not self._show_prompt

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill(COLOR_BG)
        w, h = surface.get_size()

        rt = self.game.render_text

        title_surf = rt(TITLE, self.game.font_large, COLOR_ACCENT)
        title_rect = title_surf.get_rect(center=(w // 2, h // 3))
        surface.blit(title_surf, title_rect)

        subtitle_surf = rt("An anniversary tale", self.game.font_small, COLOR_TEXT)
        subtitle_rect = subtitle_surf.get_rect(center=(w // 2, h // 3 + 50))
        surface.blit(subtitle_surf, subtitle_rect)

        if self._show_prompt:
            prompt_surf = rt("Press ENTER to start", self.game.font_small, COLOR_TEXT)
            prompt_rect = prompt_surf.get_rect(center=(w // 2, h * 2 // 3))
            surface.blit(prompt_surf, prompt_rect)
