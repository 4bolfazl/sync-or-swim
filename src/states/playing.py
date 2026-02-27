from __future__ import annotations

import pygame

from src.entities.enemy import Enemy
from src.entities.goal import Goal
from src.entities.player import Player
from src.entities.projectile import Projectile
from src.entities.trap import Trap
from src.managers.level_manager import LevelData
from src.settings import (
    COLOR_BG,
    COLOR_TEXT,
    STARTING_LIVES,
    TILE_SIZE,
    UI_BAR_HEIGHT,
)
from src.states.base import State
from src.world.tilemap import Tilemap

_COLLISION_SHRINK = TILE_SIZE // 3


class PlayingState(State):

    def enter(self) -> None:
        level_data = self.game.level_manager.load_current()
        self._setup_level(level_data)

    def exit(self) -> None:
        self.game.audio_manager.stop_music()

    def _setup_level(self, level_data: LevelData) -> None:
        self.level_data = level_data
        self.lives = STARTING_LIVES

        self.game.asset_manager.set_level(level_data.level_id)
        self.game.audio_manager.set_level(level_data.level_id)

        self.tilemap = Tilemap(level_data, self.game.asset_manager)

        screen_w = self.tilemap.pixel_width()
        screen_h = self.tilemap.pixel_height() + UI_BAR_HEIGHT
        self.game.resize(screen_w, screen_h)

        self._spawn_entities(level_data)
        self.game.audio_manager.play_music()

        self.projectiles: list[Projectile] = []
        self._shoot_cooldown = 0.0

        self._bubble_messages = level_data.bubble_messages
        self._bubble_interval = level_data.bubble_interval
        self._bubble_timer = 0.0
        self._bubble_index = 0

        if level_data.player_b_starts_trapped and self.player_b:
            self.player_b.freeze()

    def _spawn_entities(self, level_data: LevelData) -> None:
        self.player_a: Player | None = None
        self.player_b: Player | None = None
        self.goal: Goal | None = None
        self.enemies: list[Enemy] = []
        self.traps: list[Trap] = []

        self._spawn_positions: dict[str, tuple[int, int]] = {}
        self._enemy_spawns: list[tuple[int, int]] = []

        legend = level_data.legend
        for gy, row_str in enumerate(level_data.layout):
            for gx, ch in enumerate(row_str):
                entity_type = legend.get(ch, ch)
                self._spawn_entity(entity_type, gx, gy)

    def _spawn_entity(self, entity_type: str, gx: int, gy: int) -> None:
        am = self.game.asset_manager
        if entity_type == "player_a":
            self.player_a = Player(gx, gy, "player_a")
            self.player_a.load_sprites(am, "player_a")
            self._spawn_positions["player_a"] = (gx, gy)
        elif entity_type == "player_b":
            self.player_b = Player(gx, gy, "player_b")
            self.player_b.load_sprites(am, "player_b")
            self._spawn_positions["player_b"] = (gx, gy)
        elif entity_type == "enemy":
            enemy = Enemy(gx, gy, self.level_data.enemy_speed)
            enemy.load_sprites(am, "enemy")
            self.enemies.append(enemy)
            self._enemy_spawns.append((gx, gy))
        elif entity_type == "trap":
            trap = Trap(gx, gy)
            trap.load_sprites(am, "trap")
            self.traps.append(trap)
        elif entity_type == "goal":
            self.goal = Goal(gx, gy)
            self.goal.load_sprites(am, "goal")

    # ── Input ──────────────────────────────────────────────

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.game.change_state("menu")
            return

        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            self._shoot()

    def _poll_movement(self) -> None:
        if not self.player_a or not self.player_b:
            return

        keys = pygame.key.get_pressed()

        dx_a, dy_a = 0, 0
        dx_b, dy_b = 0, 0

        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy_a = dy_b = -1
        elif keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy_a = dy_b = 1
        elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx_b = 1
            dx_a = -1
        elif keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx_b = -1
            dx_a = 1
        else:
            return

        self.player_a.try_move(dx_a, dy_a, self.tilemap)
        self.player_b.try_move(dx_b, dy_b, self.tilemap)

    def _shoot(self) -> None:
        if self._shoot_cooldown > 0:
            return
        self._shoot_cooldown = 0.3

        am = self.game.asset_manager
        for player in (self.player_a, self.player_b):
            if player and not player.trapped:
                dx, dy = self._dir_vector(player.direction)
                ptx, pty = player.current_tile
                proj = Projectile(ptx + dx, pty + dy, dx, dy)
                proj.load_sprites(am, "projectile")
                self.projectiles.append(proj)

        self.game.audio_manager.play_sfx("sfx_shoot")

    @staticmethod
    def _dir_vector(direction: str) -> tuple[int, int]:
        return {
            "up": (0, -1), "down": (0, 1),
            "left": (-1, 0), "right": (1, 0),
        }.get(direction, (0, -1))

    # ── Update ─────────────────────────────────────────────

    def update(self, dt: float) -> None:
        if self._shoot_cooldown > 0:
            self._shoot_cooldown -= dt

        self._poll_movement()

        if self.player_a:
            self.player_a.update(dt)
        if self.player_b:
            self.player_b.update(dt)
        if self.goal:
            self.goal.update(dt)

        for enemy in self.enemies:
            enemy.update_ai(dt, self.tilemap)
            enemy.update(dt)

        for trap in self.traps:
            trap.update(dt)

        for proj in self.projectiles[:]:
            proj.update(dt)
            if not proj.active:
                self.projectiles.remove(proj)

        self._update_bubble(dt)
        self._check_collisions()
        self._check_win()

    def _update_bubble(self, dt: float) -> None:
        if not self._bubble_messages:
            return
        if not self.player_b or not self.player_b.trapped:
            return
        self._bubble_timer += dt
        if self._bubble_timer >= self._bubble_interval:
            self._bubble_timer = 0.0
            self._bubble_index = (self._bubble_index + 1) % len(self._bubble_messages)

    # ── Collisions ─────────────────────────────────────────

    @staticmethod
    def _inner(entity) -> pygame.Rect:
        return entity.rect.inflate(-_COLLISION_SHRINK, -_COLLISION_SHRINK)

    def _check_collisions(self) -> None:
        for player in (self.player_a, self.player_b):
            if not player or player.trapped:
                continue

            ptile = player.current_tile

            for trap in self.traps[:]:
                if trap.active and ptile == (trap.grid_x, trap.grid_y):
                    player.freeze()
                    trap.destroy()
                    self.traps.remove(trap)
                    break

            if player.trapped:
                continue

            p_inner = self._inner(player)
            for enemy in self.enemies:
                if p_inner.colliderect(self._inner(enemy)):
                    player.freeze()
                    break

        if (self.player_a and self.player_a.trapped
                and self.player_b and self.player_b.trapped):
            self._lose_life()
            return

        for proj in self.projectiles[:]:
            if not proj.active:
                continue

            ptile = proj.grid_pos

            if not self.tilemap.is_walkable(*ptile):
                proj.active = False
                self.projectiles.remove(proj)
                continue

            hit = False

            for trap in self.traps[:]:
                if trap.active and ptile == (trap.grid_x, trap.grid_y):
                    trap.destroy()
                    self.traps.remove(trap)
                    self._free_player_at(*ptile)
                    hit = True
                    break

            if not hit:
                proj_inner = self._inner(proj)
                for enemy in self.enemies[:]:
                    if proj_inner.colliderect(self._inner(enemy)):
                        etile = enemy.current_tile
                        self._free_player_at(*etile)
                        enemy.kill()
                        self.enemies.remove(enemy)
                        hit = True
                        break

            if not hit:
                proj_inner = self._inner(proj)
                for player in (self.player_a, self.player_b):
                    if player and player.trapped:
                        if proj_inner.colliderect(self._inner(player)):
                            player.unfreeze()
                            hit = True
                            break

            if hit:
                proj.active = False
                if proj in self.projectiles:
                    self.projectiles.remove(proj)

    def _free_player_at(self, gx: int, gy: int) -> None:
        for player in (self.player_a, self.player_b):
            if player and player.trapped and player.grid_x == gx and player.grid_y == gy:
                player.unfreeze()

    # ── Win / Lose ─────────────────────────────────────────

    def _check_win(self) -> None:
        if not self.player_a or not self.player_b or not self.goal:
            return
        goal_tile = (self.goal.grid_x, self.goal.grid_y)
        if self.player_a.current_tile == goal_tile and self.player_b.current_tile == goal_tile:
            self.game.audio_manager.play_sfx("sfx_win")
            self.game.change_state("level_clear")

    def _lose_life(self) -> None:
        self.lives -= 1
        if self.lives <= 0:
            self.game.change_state("game_over")
            return
        self._reset_positions()

    def _reset_positions(self) -> None:
        if self.player_a and "player_a" in self._spawn_positions:
            self.player_a.reset_to(*self._spawn_positions["player_a"])
        if self.player_b and "player_b" in self._spawn_positions:
            self.player_b.reset_to(*self._spawn_positions["player_b"])
        for i, enemy in enumerate(self.enemies):
            if i < len(self._enemy_spawns):
                enemy.reset_to(*self._enemy_spawns[i])
        self.projectiles.clear()

        if self.level_data.player_b_starts_trapped and self.player_b:
            self.player_b.freeze()
            self._bubble_timer = 0.0
            self._bubble_index = 0

    # ── Drawing ────────────────────────────────────────────

    def draw(self, surface: pygame.Surface) -> None:
        surface.fill(COLOR_BG)
        self._draw_ui(surface)

        game_rect = pygame.Rect(
            0, UI_BAR_HEIGHT,
            self.tilemap.pixel_width(),
            self.tilemap.pixel_height(),
        )
        game_area = surface.subsurface(game_rect)

        self.tilemap.draw(game_area)

        if self.goal:
            self.goal.draw(game_area)
        for trap in self.traps:
            trap.draw(game_area)
        for enemy in self.enemies:
            enemy.draw(game_area)
        for proj in self.projectiles:
            proj.draw(game_area)
        if self.player_a:
            self.player_a.draw(game_area)
        if self.player_b:
            self.player_b.draw(game_area)

        if self._bubble_messages and self.player_b and self.player_b.trapped:
            self._draw_bubble(game_area)

    def _draw_bubble(self, surface: pygame.Surface) -> None:
        msg = self._bubble_messages[self._bubble_index]
        text_surf = self.game.render_text(msg, self.game.font_bubble, (30, 30, 30))

        pad_x, pad_y = 10, 6
        bw = text_surf.get_width() + pad_x * 2
        bh = text_surf.get_height() + pad_y * 2
        tail_h = 6

        bubble_surf = pygame.Surface((bw, bh + tail_h), pygame.SRCALPHA)
        pygame.draw.rect(
            bubble_surf, (255, 255, 255, 230),
            (0, 0, bw, bh), border_radius=8,
        )
        pygame.draw.rect(
            bubble_surf, (100, 100, 100, 180),
            (0, 0, bw, bh), width=1, border_radius=8,
        )
        pygame.draw.polygon(bubble_surf, (255, 255, 255, 230), [
            (bw // 2 - 5, bh),
            (bw // 2 + 5, bh),
            (bw // 2, bh + tail_h),
        ])
        bubble_surf.blit(text_surf, (pad_x, pad_y))

        bx = self.player_b.rect.centerx - bw // 2
        by = self.player_b.rect.top - bh - tail_h - 4

        bx = max(0, min(bx, surface.get_width() - bw))
        by = max(0, by)

        surface.blit(bubble_surf, (bx, by))

    def _draw_ui(self, surface: pygame.Surface) -> None:
        ui_rect = pygame.Rect(0, 0, surface.get_width(), UI_BAR_HEIGHT)
        pygame.draw.rect(surface, (15, 10, 22), ui_rect)

        rt = self.game.render_text
        font = self.game.font_small

        lives_text = rt(f"Lives: {self.lives}", font, COLOR_TEXT)
        surface.blit(lives_text, (10, (UI_BAR_HEIGHT - lives_text.get_height()) // 2))

        name_text = rt(self.level_data.name, font, COLOR_TEXT)
        name_rect = name_text.get_rect(
            center=(surface.get_width() // 2, UI_BAR_HEIGHT // 2),
        )
        surface.blit(name_text, name_rect)
