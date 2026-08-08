# ============================================================
#  hud.py – HUD, menus, game-over screen, scoreboard
# ============================================================

import pygame
import math
from settings import *

_font_cache: dict = {}

def _font(size, bold=False):
    key = (size, bold)
    if key not in _font_cache:
        _font_cache[key] = pygame.font.SysFont("Arial", size, bold=bold)
    return _font_cache[key]


def draw_text(surf, text, x, y, size=24, color=WHITE, bold=False,
              anchor="topleft", alpha=255, shadow=False):
    font  = _font(size, bold)
    label = font.render(str(text), True, color)
    if alpha < 255:
        label.set_alpha(alpha)
    rect  = label.get_rect()
    setattr(rect, anchor, (x, y))
    if shadow:
        sh = font.render(str(text), True, BLACK)
        sr = sh.get_rect()
        setattr(sr, anchor, (x + 2, y + 2))
        surf.blit(sh, sr)
    surf.blit(label, rect)
    return rect


def draw_panel(surf, rect, color=UI_DARK, border_color=ACCENT,
               border_width=2, radius=14, alpha=200):
    panel = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
    pygame.draw.rect(panel, (*color, alpha), (0, 0, rect.width, rect.height),
                     border_radius=radius)
    pygame.draw.rect(panel, (*border_color, 255), (0, 0, rect.width, rect.height),
                     border_width, border_radius=radius)
    surf.blit(panel, rect.topleft)


def draw_button(surf, text, rect, hover=False, color=ACCENT,
                text_color=BLACK, size=26, radius=10):
    bc = tuple(min(255, c + 40) for c in color) if hover else color
    pygame.draw.rect(surf, bc, rect, border_radius=radius)
    pygame.draw.rect(surf, WHITE, rect, 2, border_radius=radius)
    font  = _font(size, bold=True)
    label = font.render(text, True, text_color)
    surf.blit(label, label.get_rect(center=rect.center))
    return rect


# ── In-Game HUD ──────────────────────────────────────────────

class HUD:
    def __init__(self, heart_surf):
        self.heart = heart_surf

    def draw(self, surf, score, high_score, lives, combo, level, paused):
        bar = pygame.Surface((WIDTH, 54), pygame.SRCALPHA)
        pygame.draw.rect(bar, (0, 0, 0, 140), (0, 0, WIDTH, 54))
        surf.blit(bar, (0, 0))

        draw_text(surf, f"SCORE: {score}", 20, 12, size=26,
                  color=ACCENT, bold=True, shadow=True)
        draw_text(surf, f"BEST: {high_score}", WIDTH // 2, 12, size=22,
                  color=LIGHT_GRAY, bold=True, anchor="midtop", shadow=True)
        draw_text(surf, f"LVL {level}", WIDTH - 120, 12, size=22,
                  color=ACCENT2, bold=True, shadow=True)

        for i in range(lives):
            surf.blit(self.heart, (WIDTH - 45 - i * 32, 60))

        if combo >= 2:
            badge_col = GOLD if combo >= 5 else ORANGE
            draw_text(surf, f"COMBO ×{combo}!", WIDTH // 2, 60, size=30,
                      color=badge_col, bold=True, anchor="midtop", shadow=True)

        # Swing hint at bottom
        hint_bar = pygame.Surface((WIDTH, 30), pygame.SRCALPHA)
        pygame.draw.rect(hint_bar, (0, 0, 0, 100), (0, 0, WIDTH, 30))
        surf.blit(hint_bar, (0, HEIGHT - 30))
        draw_text(surf, "Move mouse FAST over balls to HIT  |  P = Pause",
                  WIDTH // 2, HEIGHT - 26, size=16,
                  color=LIGHT_GRAY, anchor="midtop")

        if paused:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pygame.draw.rect(overlay, (0, 0, 0, 150), (0, 0, WIDTH, HEIGHT))
            surf.blit(overlay, (0, 0))
            draw_text(surf, "⏸  PAUSED", WIDTH // 2, HEIGHT // 2 - 20,
                      size=52, color=WHITE, bold=True, anchor="center", shadow=True)
            draw_text(surf, "Press  P  to resume", WIDTH // 2, HEIGHT // 2 + 50,
                      size=24, color=LIGHT_GRAY, anchor="center")


# ── Main Menu ────────────────────────────────────────────────

class MainMenu:
    def __init__(self):
        self.tick = 0

    def draw(self, surf, high_score, mx, my) -> dict:
        self.tick += 1
        bob = math.sin(self.tick * 0.05) * 8
        ty  = HEIGHT // 2 - 200

        draw_text(surf, "🏏 CRICKET BAT SMASH", WIDTH // 2,
                  int(ty + bob), size=58, color=ACCENT,
                  bold=True, anchor="midtop", shadow=True)
        draw_text(surf, "– Hit the Balls! –", WIDTH // 2,
                  int(ty + bob) + 66, size=26, color=ACCENT2, anchor="midtop")
        draw_text(surf, f"🏆 Best Score: {high_score}", WIDTH // 2,
                  ty + 120, size=22, color=GOLD, anchor="midtop", shadow=True)

        tips = [
            "🟥 Normal – 10 pts     🔥 Fire – 25 pts",
            "🌟 Golden – 50 pts     💣 Bomb – GAME OVER!",
            "Move mouse FAST over balls to hit them with the bat!",
        ]
        for i, tip in enumerate(tips):
            draw_text(surf, tip, WIDTH // 2,
                      ty + 175 + i * 32, size=19,
                      color=LIGHT_GRAY, anchor="midtop")

        btns = {}
        for label, (bx, by, bw, bh), col in [
            ("▶  START GAME",  (WIDTH//2-120, HEIGHT//2+95,  240, 52), ACCENT),
            ("🏆  SCOREBOARD", (WIDTH//2-120, HEIGHT//2+160, 240, 48), ACCENT2),
            ("✕  QUIT",        (WIDTH//2-120, HEIGHT//2+220, 240, 44), (180,50,50)),
        ]:
            rect  = pygame.Rect(bx, by, bw, bh)
            hover = rect.collidepoint(mx, my)
            draw_button(surf, label, rect, hover=hover, color=col)
            btns[label] = rect
        return btns


# ── Game Over ────────────────────────────────────────────────

class GameOverScreen:
    def __init__(self):
        self.tick = 0

    def draw(self, surf, score, high_score, is_new_best, mx, my) -> dict:
        self.tick += 1
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (0, 0, 0, 170), (0, 0, WIDTH, HEIGHT))
        surf.blit(overlay, (0, 0))

        panel = pygame.Rect(WIDTH//2-220, HEIGHT//2-210, 440, 420)
        draw_panel(surf, panel, radius=20)

        draw_text(surf, "GAME OVER", WIDTH//2, panel.y+20,
                  size=52, color=RED, bold=True, anchor="midtop", shadow=True)
        draw_text(surf, "Your Score", WIDTH//2, panel.y+90,
                  size=20, color=LIGHT_GRAY, anchor="midtop")
        draw_text(surf, str(score), WIDTH//2, panel.y+110,
                  size=56, color=ACCENT, bold=True, anchor="midtop", shadow=True)

        if is_new_best:
            pulse = int(200 + 55 * math.sin(self.tick * 0.15))
            draw_text(surf, "🏆  NEW BEST!", WIDTH//2, panel.y+178,
                      size=28, color=(pulse, 220, 0), bold=True, anchor="midtop")
        else:
            draw_text(surf, f"Best: {high_score}", WIDTH//2, panel.y+180,
                      size=22, color=GOLD, anchor="midtop")

        btns = {}
        for label, col, by in [
            ("▶  PLAY AGAIN",  ACCENT,        panel.y+240),
            ("🏠  MAIN MENU",  ACCENT2,       panel.y+300),
            ("✕  QUIT",        (180,50,50),   panel.y+356),
        ]:
            rect  = pygame.Rect(WIDTH//2-110, by, 220, 46)
            hover = rect.collidepoint(mx, my)
            draw_button(surf, label, rect, hover=hover, color=col)
            btns[label] = rect
        return btns


# ── Scoreboard ───────────────────────────────────────────────

class Scoreboard:
    def draw(self, surf, scores, mx, my) -> dict:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        pygame.draw.rect(overlay, (0, 0, 0, 160), (0, 0, WIDTH, HEIGHT))
        surf.blit(overlay, (0, 0))

        panel = pygame.Rect(WIDTH//2-220, 60, 440, HEIGHT-120)
        draw_panel(surf, panel, radius=18)
        draw_text(surf, "🏆  SCOREBOARD", WIDTH//2, panel.y+18,
                  size=36, color=GOLD, bold=True, anchor="midtop", shadow=True)

        if not scores:
            draw_text(surf, "No scores yet – play a game!",
                      WIDTH//2, panel.centery, size=22,
                      color=LIGHT_GRAY, anchor="center")
        else:
            for i, entry in enumerate(scores[:10]):
                yp    = panel.y + 80 + i * 46
                medal = ["🥇","🥈","🥉"][i] if i < 3 else f"#{i+1}"
                color = [GOLD, LIGHT_GRAY, ORANGE][i] if i < 3 else WHITE
                draw_text(surf, medal,           panel.x+30,   yp, size=22, color=color)
                draw_text(surf, str(entry["score"]),
                          panel.x+75, yp, size=22, color=color, bold=True)
                draw_text(surf, f"Lvl {entry.get('level',1)}",
                          panel.right-90, yp, size=18, color=LIGHT_GRAY)

        btns = {}
        back = pygame.Rect(WIDTH//2-80, panel.bottom-58, 160, 42)
        draw_button(surf, "⬅  BACK", back,
                    hover=back.collidepoint(mx, my), color=ACCENT2)
        btns["back"] = back
        return btns
