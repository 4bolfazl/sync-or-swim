from __future__ import annotations

import pygame

from src.settings import COLOR_ACCENT, COLOR_BG, COLOR_TEXT
from src.states.base import State


class LevelClearState(State):

    def enter(self) -> None:
        self._timer = 0.0
        self._ready = False
        level_data = self.game.level_manager.load_current()
        self._narrative = level_data.narrative
        self._level_name = level_data.name

    def exit(self) -> None:
        pass

    def handle_event(self, event: pygame.event.Event) -> None:
        if not self._ready:
            return
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_RETURN, pygame.K_SPACE):
            if self.game.level_manager.has_next:
                self.game.level_manager.advance()
                self.game.change_state("playing")
            else:
                self.game.change_state("menu")

    def update(self, dt: float) -> None:
        self._timer += dt
        if self._timer >= 1.5:
            self._ready = True

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill(COLOR_BG)
        w, h = surface.get_size()

        rt = self.game.render_text

        cleared_surf = rt(self._level_name, self.game.font_large, COLOR_ACCENT)
        cleared_rect = cleared_surf.get_rect(center=(w // 2, h // 4))
        surface.blit(cleared_surf, cleared_rect)

        if self._narrative:
            self._draw_wrapped(surface, self._narrative, w // 2, h // 2, w - 80)

        if self._ready:
            if self.game.level_manager.has_next:
                prompt = "Press ENTER to continue"
            else:
                prompt = "You made it together. Press ENTER."
            prompt_surf = rt(prompt, self.game.font_small, COLOR_TEXT)
            prompt_rect = prompt_surf.get_rect(center=(w // 2, h * 3 // 4))
            surface.blit(prompt_surf, prompt_rect)

    def _draw_wrapped(
        self, surface: pygame.Surface,
        text: str, cx: int, cy: int, max_width: int,
    ) -> None:
        font = self.game.font_small
        rt = self.game.render_text
        words = text.split()
        lines: list[str] = []
        current = ""
        for word in words:
            test = f"{current} {word}".strip()
            if font.size(test)[0] <= max_width:
                current = test
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)

        line_h = font.get_linesize()
        total_h = line_h * len(lines)
        y = cy - total_h // 2
        for line in lines:
            line_surf = rt(line, font, COLOR_TEXT)
            line_rect = line_surf.get_rect(center=(cx, y + line_h // 2))
            surface.blit(line_surf, line_rect)
            y += line_h
