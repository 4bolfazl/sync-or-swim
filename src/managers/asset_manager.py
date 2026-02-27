from __future__ import annotations

from pathlib import Path

import pygame

from src.settings import ASSETS_DIR, TILE_SIZE


class AssetManager:
    """Loads and caches image assets per level.

    Sprite naming convention inside each entity folder:
        <state>_<frame>.png   e.g. walk_down_0.png, walk_down_1.png
    Tiles are single PNGs: floor.png, wall.png
    """

    def __init__(self) -> None:
        self._cache: dict[str, pygame.Surface] = {}
        self._level_dir: Path | None = None

    def set_level(self, level_id: str) -> None:
        self._level_dir = ASSETS_DIR / level_id
        self._cache.clear()

    @property
    def level_dir(self) -> Path:
        if self._level_dir is None:
            raise RuntimeError("No level loaded in AssetManager")
        return self._level_dir

    def load_tile(self, name: str) -> pygame.Surface | None:
        key = f"tile_{name}"
        if key in self._cache:
            return self._cache[key]

        path = self.level_dir / "tiles" / f"{name}.png"
        if not path.exists():
            return None

        img = pygame.image.load(str(path)).convert_alpha()
        img = pygame.transform.scale(img, (TILE_SIZE, TILE_SIZE))
        self._cache[key] = img
        return img

    def load_entity_frames(self, entity_name: str) -> dict[str, list[pygame.Surface]]:
        """Load all frames for an entity from its subfolder.

        Returns a dict mapping state names to lists of Surface frames.
        Files must follow:  <state>_<index>.png
        Single-frame states can omit the index:  trapped.png
        """
        folder = self.level_dir / "entities" / entity_name
        if not folder.is_dir():
            return {}

        raw: dict[str, dict[int, pygame.Surface]] = {}

        for png in sorted(folder.glob("*.png")):
            stem = png.stem
            parts = stem.rsplit("_", 1)

            if len(parts) == 2 and parts[1].isdigit():
                state_name = parts[0]
                index = int(parts[1])
            else:
                state_name = stem
                index = 0

            img = pygame.image.load(str(png)).convert_alpha()
            img = pygame.transform.scale(img, (TILE_SIZE, TILE_SIZE))
            raw.setdefault(state_name, {})[index] = img

        result: dict[str, list[pygame.Surface]] = {}
        for state_name, index_map in raw.items():
            ordered = [index_map[i] for i in sorted(index_map)]
            result[state_name] = ordered

        return result

    def load_image(self, relative_path: str) -> pygame.Surface | None:
        if relative_path in self._cache:
            return self._cache[relative_path]

        path = self.level_dir / relative_path
        if not path.exists():
            path = ASSETS_DIR / "common" / relative_path
        if not path.exists():
            return None

        img = pygame.image.load(str(path)).convert_alpha()
        self._cache[relative_path] = img
        return img
