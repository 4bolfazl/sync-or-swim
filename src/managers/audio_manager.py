from __future__ import annotations

from pathlib import Path

import pygame

from src.settings import ASSETS_DIR


class AudioManager:
    def __init__(self) -> None:
        self._sounds: dict[str, pygame.mixer.Sound] = {}
        self._music_playing = False
        self._level_dir: Path | None = None

    def set_level(self, level_id: str) -> None:
        self._level_dir = ASSETS_DIR / level_id / "audio"
        self._sounds.clear()
        self._music_playing = False

    @property
    def level_dir(self) -> Path:
        if self._level_dir is None:
            raise RuntimeError("No level loaded in AudioManager")
        return self._level_dir

    def play_music(self) -> None:
        music_path = self.level_dir / "music.mp3"
        if not music_path.exists():
            music_path = self.level_dir / "music.ogg"
        if not music_path.exists():
            return
        pygame.mixer.music.load(str(music_path))
        pygame.mixer.music.set_volume(0.5)
        pygame.mixer.music.play(-1)
        self._music_playing = True

    def stop_music(self) -> None:
        if self._music_playing:
            pygame.mixer.music.stop()
            self._music_playing = False

    def play_sfx(self, name: str) -> None:
        if name not in self._sounds:
            for ext in ("wav", "ogg", "mp3"):
                path = self.level_dir / f"{name}.{ext}"
                if path.exists():
                    self._sounds[name] = pygame.mixer.Sound(str(path))
                    break
            else:
                return

        self._sounds[name].play()
