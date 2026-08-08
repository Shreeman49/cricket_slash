# ============================================================
#  game.py – Core Game class: state machine + full game loop
#
#  HOW BAT HITTING WORKS:
#  1. The Bat object follows the mouse every frame.
#  2. When mouse moves faster than MIN_SWING_SPEED pixels/frame,
#     a "swing" is registered and swing_timer is set to 8 frames.
#  3. During those 8 frames, get_hit_center() returns the sweet
#     spot 40 px ahead of the bat tip.
#  4. Every ball is checked: if ball.collides_with_bat(sweet_spot)
#     returns True → ball.register_hit() is called → score added.
# ============================================================

import pygame
import json
import math
import random
from settings  import *
from ball      import Ball, choose_ball_type
from bat       import Bat
from particles import ParticleSystem
from hud       import HUD, MainMenu, GameOverScreen, Scoreboard
from asset_generator import make_background, generate_all_surfaces
import sound_manager as sfx

STATE_MENU     = "menu"
STATE_PLAYING  = "playing"
STATE_PAUSED   = "paused"
STATE_GAMEOVER = "gameover"
STATE_SCORES   = "scores"


class Game:

    # ── Init ─────────────────────────────────────────────────

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)
        pygame.mouse.set_visible(False)   # hide default cursor; bat is the cursor
        self.clock  = pygame.time.Clock()

        self.surfaces   = generate_all_surfaces()
        self.background = make_background(WIDTH, HEIGHT)
        Ball.surfaces   = self.surfaces["balls"]

        sfx.init_sounds()

        self.particles   = ParticleSystem()
        self.main_menu   = MainMenu()
        self.gameover_ui = GameOverScreen()
        self.scoreboard  = Scoreboard()
        self.hud         = HUD(self.surfaces["heart"])

        self.high_scores = self._load_scores()
        self.state       = STATE_MENU

        # Button rect caches (filled on draw)
        self._cached_menu_btns = {}
        self._cached_go_btns   = {}
        self._cached_sb_btns   = {}

        self._reset()

    # ── Score I/O ─────────────────────────────────────────────

    def _load_scores(self):
        try:
            with open(SCORES_FILE) as f:
                data = json.load(f)
            return sorted(data, key=lambda e: e["score"], reverse=True)
        except Exception:
            return []

    def _save_scores(self):
        try:
            with open(SCORES_FILE, "w") as f:
                json.dump(self.high_scores[:20], f)
        except Exception:
            pass

    def _record_score(self, score, level):
        self.high_scores.append({"score": score, "level": level})
        self.high_scores = sorted(self.high_scores,
                                  key=lambda e: e["score"], reverse=True)[:20]
        self._save_scores()

    # ── Reset ────────────────────────────────────────────────

    def _reset(self):
        self.balls         : list[Ball] = []
        self.bat           = Bat()
        self.score         = 0
        self.lives         = MAX_LIVES
        self.level         = 1
        self.frame         = 0
        self.spawn_timer   = 0
        self.spawn_interval = INITIAL_SPAWN_INTERVAL
        self.combo         = 0
        self.combo_timer   = 0
        self.is_new_best   = False
        self.particles.clear()

    @property
    def best_score(self):
        return self.high_scores[0]["score"] if self.high_scores else 0

    # ── Main Loop ────────────────────────────────────────────

    def run(self):
        while True:
            self.clock.tick(FPS)
            self._handle_events()
            self._update()
            self._draw()

    # ── Events ───────────────────────────────────────────────

    def _handle_events(self):
        mx, my = pygame.mouse.get_pos()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self._quit()

            if self.state == STATE_MENU:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self._cached_menu_btns.get("▶  START GAME",
                            pygame.Rect(0,0,0,0)).collidepoint(mx, my):
                        self._reset()
                        self.state = STATE_PLAYING
                    elif self._cached_menu_btns.get("🏆  SCOREBOARD",
                            pygame.Rect(0,0,0,0)).collidepoint(mx, my):
                        self.state = STATE_SCORES
                    elif self._cached_menu_btns.get("✕  QUIT",
                            pygame.Rect(0,0,0,0)).collidepoint(mx, my):
                        self._quit()

            elif self.state == STATE_PLAYING:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_p:
                        self.state = STATE_PAUSED
                    elif event.key == pygame.K_ESCAPE:
                        self.state = STATE_MENU

            elif self.state == STATE_PAUSED:
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_p:
                        self.state = STATE_PLAYING
                    elif event.key == pygame.K_ESCAPE:
                        self.state = STATE_MENU

            elif self.state == STATE_GAMEOVER:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self._cached_go_btns.get("▶  PLAY AGAIN",
                            pygame.Rect(0,0,0,0)).collidepoint(mx, my):
                        self._reset()
                        self.state = STATE_PLAYING
                    elif self._cached_go_btns.get("🏠  MAIN MENU",
                            pygame.Rect(0,0,0,0)).collidepoint(mx, my):
                        self.state = STATE_MENU
                    elif self._cached_go_btns.get("✕  QUIT",
                            pygame.Rect(0,0,0,0)).collidepoint(mx, my):
                        self._quit()

            elif self.state == STATE_SCORES:
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self._cached_sb_btns.get("back",
                            pygame.Rect(0,0,0,0)).collidepoint(mx, my):
                        self.state = STATE_MENU
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.state = STATE_MENU

    # ── Update ───────────────────────────────────────────────

    def _update(self):
        if self.state != STATE_PLAYING:
            return

        mx, my = pygame.mouse.get_pos()
        self.frame       += 1
        self.combo_timer -= 1

        # ── Bat update ───────────────────────────────────────
        prev_swinging = self.bat.hit_active
        self.bat.update(mx, my)

        # Play swing sound when swing starts
        if self.bat.hit_active and not prev_swinging:
            sfx.play("swing")

        # ── Difficulty ───────────────────────────────────────
        if self.frame % DIFFICULTY_PERIOD == 0:
            self.spawn_interval = max(MIN_SPAWN_INTERVAL,
                                      self.spawn_interval - DIFFICULTY_STEP)
            self.level += 1

        # ── Spawn balls ──────────────────────────────────────
        self.spawn_timer += 1
        if self.spawn_timer >= self.spawn_interval:
            self.spawn_timer = 0
            count = 2 if (self.level >= 3 and random.random() < 0.35) else 1
            for _ in range(count):
                self.balls.append(Ball(choose_ball_type(self.score)))

        # ── Update balls ─────────────────────────────────────
        for ball in self.balls:
            ball.update()

        # ── Bat–Ball collision ───────────────────────────────
        if self.bat.hit_active:
            hx, hy = self.bat.get_hit_center()
            for ball in self.balls:
                if ball.alive and ball.collides_with_bat(hx, hy, BAT_HIT_RADIUS):
                    self._resolve_hit(ball, hx, hy)

        # ── Combo timeout ────────────────────────────────────
        if self.combo_timer <= 0:
            self.combo = 0

        # ── Missed balls ─────────────────────────────────────
        for ball in self.balls:
            if ball.missed and ball.type != BALL_BOMB:
                self._lose_life()
                ball.missed = False

        # ── Clean up dead balls ──────────────────────────────
        self.balls = [b for b in self.balls
                      if b.alive or (b.hit and not b.pieces_done)]

        # ── Particles ────────────────────────────────────────
        self.particles.update()

    def _resolve_hit(self, ball: Ball, hx: float, hy: float):
        """Apply game logic when bat successfully hits a ball."""

        if ball.type == BALL_BOMB:
            # Hit a bomb → instant game over
            sfx.play("bomb")
            self.particles.emit(ball.x, ball.y, (50, 200, 50), count=35)
            self.particles.add_text(ball.x, ball.y - 30, "💥 BOOM!", RED, size=36)
            self.particles.add_flash(ball.x, ball.y, RED)
            ball.register_hit(self.bat.vx, self.bat.vy)
            self.lives = 0
            self._trigger_game_over()
            return

        ball.register_hit(self.bat.vx, self.bat.vy)

        # Combo
        if self.combo_timer > 0:
            self.combo += 1
        else:
            self.combo = 1
        self.combo_timer = COMBO_WINDOW

        # Points
        pts = ball.points
        if self.combo >= 3:
            multiplier = 1 + (self.combo - 2) * 0.5
            pts = int(pts * multiplier)
            sfx.play("combo")
        elif ball.type == BALL_GOLDEN:
            sfx.play("golden")
        else:
            sfx.play("hit")

        self.score += pts

        # Determine label
        label = f"+{pts}"
        if self.combo >= 3:
            label = f"×{self.combo}  {label}"

        # Text color by ball type
        text_col = (GOLD   if ball.type == BALL_GOLDEN else
                    ORANGE if ball.type == BALL_FIRE   else WHITE)

        # Effects
        glow = BALL_CONFIG[ball.type]["glow"]
        self.particles.emit(ball.x, ball.y, glow)
        self.particles.add_text(ball.x, ball.y - 35, label, text_col, size=32)
        self.particles.add_flash(hx, hy, glow)

        # SIX! / FOUR! flavour text for big combos
        if self.combo >= 5:
            self.particles.add_text(WIDTH // 2, HEIGHT // 3,
                                     "🏏  SIX!", GOLD, size=44)
        elif self.combo == 4:
            self.particles.add_text(WIDTH // 2, HEIGHT // 3,
                                     "🏏  FOUR!", ORANGE, size=38)

    def _lose_life(self):
        self.lives -= 1
        sfx.play("miss")
        self.particles.add_text(WIDTH // 2, HEIGHT // 3,
                                 "❌  MISSED!", RED, size=32)
        if self.lives <= 0:
            self._trigger_game_over()

    def _trigger_game_over(self):
        best = self.best_score
        self._record_score(self.score, self.level)
        self.is_new_best = self.score > best
        self.state = STATE_GAMEOVER

    # ── Draw ─────────────────────────────────────────────────

    def _draw(self):
        self.screen.blit(self.background, (0, 0))

        if self.state == STATE_MENU:
            mx, my = pygame.mouse.get_pos()
            self._cached_menu_btns = self.main_menu.draw(
                self.screen, self.best_score, mx, my)

        elif self.state in (STATE_PLAYING, STATE_PAUSED):
            self._draw_playing()

        elif self.state == STATE_GAMEOVER:
            self._draw_gameover()

        elif self.state == STATE_SCORES:
            mx, my = pygame.mouse.get_pos()
            self._cached_sb_btns = self.scoreboard.draw(
                self.screen, self.high_scores, mx, my)

        pygame.display.flip()

    def _draw_playing(self):
        # Balls
        for ball in self.balls:
            ball.draw(self.screen)

        # Particles & effects
        self.particles.draw(self.screen)

        # Bat (drawn on top)
        self.bat.draw(self.screen)

        # HUD
        self.hud.draw(self.screen, self.score, self.best_score,
                      self.lives, self.combo, self.level,
                      self.state == STATE_PAUSED)

    def _draw_gameover(self):
        for ball in self.balls:
            ball.draw(self.screen)
        self.particles.draw(self.screen)

        mx, my = pygame.mouse.get_pos()
        self._cached_go_btns = self.gameover_ui.draw(
            self.screen, self.score, self.best_score,
            self.is_new_best, mx, my)

    # ── Quit ─────────────────────────────────────────────────

    def _quit(self):
        pygame.quit()
        raise SystemExit
