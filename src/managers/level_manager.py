from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

from src.settings import ASSETS_DIR


@dataclass
class LevelData:
    level_id: str
    name: str
    narrative: str
    grid_cols: int
    grid_rows: int
    layout: list[str]
    legend: dict[str, str]
    lives: int = 3
    enemy_speed: float = 1.5
    player_b_starts_trapped: bool = False
    bubble_messages: list[str] = field(default_factory=list)
    bubble_interval: float = 2.0
    extra: dict = field(default_factory=dict)


class LevelManager:
    def __init__(self) -> None:
        self.levels: list[str] = []
        self.current_index: int = 0
        self._discover_levels()

    def _discover_levels(self) -> None:
        if not ASSETS_DIR.exists():
            return
        candidates = sorted(ASSETS_DIR.iterdir())
        for d in candidates:
            if d.is_dir() and (d / "level.json").exists():
                self.levels.append(d.name)

    @property
    def has_next(self) -> bool:
        return self.current_index + 1 < len(self.levels)

    def load_current(self) -> LevelData:
        return self._load(self.levels[self.current_index])

    def advance(self) -> LevelData | None:
        if not self.has_next:
            return None
        self.current_index += 1
        return self.load_current()

    def reset(self) -> None:
        self.current_index = 0

    def _load(self, level_id: str) -> LevelData:
        path = ASSETS_DIR / level_id / "level.json"
        with open(path, encoding="utf-8") as f:
            data = json.load(f)

        layout = data["layout"]
        return LevelData(
            level_id=level_id,
            name=data.get("name", level_id),
            narrative=data.get("narrative", ""),
            grid_cols=len(layout[0]) if layout else 0,
            grid_rows=len(layout),
            layout=layout,
            legend=data.get("legend", {}),
            lives=data.get("lives", 3),
            enemy_speed=data.get("enemy_speed", 1.5),
            player_b_starts_trapped=data.get("player_b_starts_trapped", False),
            bubble_messages=data.get("bubble_messages", []),
            bubble_interval=data.get("bubble_interval", 2.0),
            extra=data.get("extra", {}),
        )
