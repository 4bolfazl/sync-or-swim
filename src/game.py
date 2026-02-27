from __future__ import annotations

import pygame

try:
    import arabic_reshaper
    from bidi.algorithm import get_display

    def _reshape(text: str) -> str:
        reshaped = arabic_reshaper.reshape(text)
        return get_display(reshaped)
except ImportError:
    def _reshape(text: str) -> str:
        return text

from src.managers.asset_manager import AssetManager
from src.managers.audio_manager import AudioManager
from src.managers.level_manager import LevelManager
from src.settings import (
    COLOR_BG,
    DEFAULT_GRID_COLS,
    DEFAULT_GRID_ROWS,
    FPS,
    TILE_SIZE,
    TITLE,
    UI_BAR_HEIGHT,
)
from src.states.base import State
from src.states.game_over import GameOverState
from src.states.level_clear import LevelClearState
from src.states.menu import MenuState
from src.states.playing import PlayingState

_PERSIAN_FONTS = ("Tahoma", "Segoe UI", "Arial")


class Game:
    def __init__(self) -> None:
        pygame.init()
        pygame.mixer.init()

        self._width = DEFAULT_GRID_COLS * TILE_SIZE
        self._height = DEFAULT_GRID_ROWS * TILE_SIZE + UI_BAR_HEIGHT
        self.screen = pygame.display.set_mode((self._width, self._height))
        pygame.display.set_caption(TITLE)

        self.clock = pygame.time.Clock()
        self.running = True

        self.font_large = self._make_font(42)
        self.font_small = self._make_font(24)
        self.font_bubble = self._make_font(18)

        self.asset_manager = AssetManager()
        self.audio_manager = AudioManager()
        self.level_manager = LevelManager()

        self._states: dict[str, State] = {
            "menu": MenuState(self),
            "playing": PlayingState(self),
            "level_clear": LevelClearState(self),
            "game_over": GameOverState(self),
        }
        self._current_state: State | None = None
        self.change_state("menu")

    @staticmethod
    def _make_font(size: int) -> pygame.font.Font:
        for name in _PERSIAN_FONTS:
            path = pygame.font.match_font(name)
            if path:
                return pygame.font.Font(path, size)
        return pygame.font.Font(None, size)

    def render_text(
        self, text: str, font: pygame.font.Font, color: tuple,
    ) -> pygame.Surface:
        return font.render(_reshape(text), True, color)

    def resize(self, width: int, height: int) -> None:
        if width != self._width or height != self._height:
            self._width = width
            self._height = height
            self.screen = pygame.display.set_mode((width, height))

    def change_state(self, state_name: str) -> None:
        if self._current_state is not None:
            self._current_state.exit()
        self._current_state = self._states[state_name]
        self._current_state.enter()

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(FPS) / 1000.0
            dt = min(dt, 0.05)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                elif self._current_state:
                    self._current_state.handle_event(event)

            if self._current_state:
                self._current_state.update(dt)
                self._current_state.draw(self.screen)

            pygame.display.flip()

        pygame.quit()
