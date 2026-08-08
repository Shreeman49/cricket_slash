# ============================================================
#  asset_generator.py – Procedural assets (no external files)
# ============================================================

import pygame
import math
import random
from settings import *


def _glow_circle(surf, color, center, radius, alpha=120):
    glow = pygame.Surface((radius * 4, radius * 4), pygame.SRCALPHA)
    for r in range(radius * 2, 0, -4):
        a = int(alpha * (r / (radius * 2)) ** 0.5)
        pygame.draw.circle(glow, (*color, a), (radius * 2, radius * 2), r)
    surf.blit(glow, (center[0] - radius * 2, center[1] - radius * 2))


def _cricket_seam(surf, cx, cy, r, color=(255, 200, 200)):
    rect1 = pygame.Rect(cx - r // 2, cy - r, r, r * 2)
    rect2 = pygame.Rect(cx,          cy - r, r, r * 2)
    pygame.draw.arc(surf, color, rect1, math.radians(40),  math.radians(140), 2)
    pygame.draw.arc(surf, color, rect2, math.radians(40),  math.radians(140), 2)
    pygame.draw.arc(surf, color, rect1, math.radians(220), math.radians(320), 2)
    pygame.draw.arc(surf, color, rect2, math.radians(220), math.radians(320), 2)


def make_ball_surface(ball_type: str, size: int = 52) -> pygame.Surface:
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    cfg  = BALL_CONFIG[ball_type]
    c    = cfg["color"]
    r    = size // 2 - 2
    cx   = cy = size // 2

    if ball_type == BALL_NORMAL:
        pygame.draw.circle(surf, (0, 0, 0, 60), (cx + 3, cy + 3), r)
        pygame.draw.circle(surf, c, (cx, cy), r)
        pygame.draw.circle(surf, (255, 100, 100), (cx - r // 3, cy - r // 3), r // 4)
        _cricket_seam(surf, cx, cy, r)
        pygame.draw.circle(surf, (100, 0, 0), (cx, cy), r, 2)

    elif ball_type == BALL_FIRE:
        _glow_circle(surf, (255, 80, 0), (cx, cy), r, alpha=80)
        for dr in range(r, 0, -3):
            t  = dr / r
            rc = int(255 * t + 150 * (1 - t))
            gc = int(80  * t)
            pygame.draw.circle(surf, (rc, gc, 0), (cx, cy), dr)
        for angle in range(0, 360, 45):
            rad = math.radians(angle)
            x1  = cx + int((r - 2) * math.cos(rad))
            y1  = cy + int((r - 2) * math.sin(rad))
            x2  = cx + int((r + 7) * math.cos(rad))
            y2  = cy + int((r + 7) * math.sin(rad))
            pygame.draw.line(surf, YELLOW, (x1, y1), (x2, y2), 2)
        _cricket_seam(surf, cx, cy, r, (255, 220, 100))
        pygame.draw.circle(surf, (200, 60, 0), (cx, cy), r, 2)

    elif ball_type == BALL_GOLDEN:
        _glow_circle(surf, GOLD, (cx, cy), r, alpha=100)
        for dr in range(r, 0, -3):
            t  = dr / r
            rc = int(255 * t + 220 * (1 - t))
            gc = int(215 * t + 180 * (1 - t))
            pygame.draw.circle(surf, (rc, gc, 0), (cx, cy), dr)
        for angle in range(0, 360, 60):
            rad = math.radians(angle)
            x2  = cx + int((r + 9) * math.cos(rad))
            y2  = cy + int((r + 9) * math.sin(rad))
            pygame.draw.line(surf, WHITE, (cx, cy), (x2, y2), 1)
        _cricket_seam(surf, cx, cy, r, (255, 255, 180))
        pygame.draw.circle(surf, (180, 140, 0), (cx, cy), r, 2)

    elif ball_type == BALL_BOMB:
        _glow_circle(surf, (0, 200, 0), (cx, cy), r, alpha=60)
        pygame.draw.circle(surf, (20, 20, 20), (cx, cy), r)
        for i in range(4):
            angle = i * 90
            rad   = math.radians(angle)
            x2    = cx + int(r * math.cos(rad))
            y2    = cy + int(r * math.sin(rad))
            pygame.draw.line(surf, GREEN, (cx, cy), (x2, y2), 3)
        pygame.draw.circle(surf, (60, 60, 60), (cx - r // 3, cy - r // 3), r // 5)
        pygame.draw.line(surf, (180, 120, 0), (cx, cy - r), (cx + 8, cy - r - 10), 3)
        pygame.draw.circle(surf, ORANGE, (cx + 9, cy - r - 11), 3)
        font = pygame.font.SysFont("Arial", r // 2, bold=True)
        lbl  = font.render("✕", True, RED)
        surf.blit(lbl, lbl.get_rect(center=(cx, cy)))
        pygame.draw.circle(surf, (0, 180, 0), (cx, cy), r, 2)

    return surf


def make_bat_surface(angle_deg: float = 0) -> pygame.Surface:
    """
    Draw a cricket bat as a Surface.
    Blade is wide at top, handle at bottom.
    angle_deg rotates the entire bat.
    """
    bw, bh = 36, 110
    surf   = pygame.Surface((bw + 20, bh + 20), pygame.SRCALPHA)
    cx     = (bw + 20) // 2

    # ── Blade ────────────────────────────────────────────────
    blade_rect = pygame.Rect(cx - bw // 2, 10, bw, int(bh * 0.70))

    # Gradient effect – draw multiple rects slightly lighter in centre
    for i in range(bw // 2, 0, -2):
        t   = i / (bw // 2)
        col = (
            int(160 * t + 200 * (1 - t)),
            int(100 * t + 160 * (1 - t)),
            int( 40 * t +  80 * (1 - t)),
        )
        pygame.draw.rect(surf, col,
                         (cx - i, 10, i * 2, int(bh * 0.70)),
                         border_radius=6)

    # Blade outline
    pygame.draw.rect(surf, DARK_BROWN, blade_rect, 2, border_radius=6)

    # Grain lines on blade
    for gx in range(cx - bw // 2 + 5, cx + bw // 2 - 4, 6):
        pygame.draw.line(surf, (120, 75, 25),
                         (gx, 14), (gx, 10 + int(bh * 0.68)), 1)

    # Sweet spot line
    sy = 10 + int(bh * 0.40)
    pygame.draw.line(surf, (220, 170, 80),
                     (cx - bw // 2 + 4, sy), (cx + bw // 2 - 4, sy), 2)

    # ── Handle ───────────────────────────────────────────────
    hw    = 10
    hy    = 10 + int(bh * 0.70)
    hh    = int(bh * 0.30)
    pygame.draw.rect(surf, (80, 50, 20),
                     (cx - hw // 2, hy, hw, hh), border_radius=4)
    # Grip wrapping lines
    for wrap_y in range(hy + 4, hy + hh - 4, 6):
        pygame.draw.line(surf, (40, 20, 5),
                         (cx - hw // 2, wrap_y), (cx + hw // 2, wrap_y), 2)
    # Grip knob at bottom
    pygame.draw.ellipse(surf, (60, 35, 10),
                        (cx - 8, hy + hh - 6, 16, 12))

    # Rotate if needed
    if angle_deg != 0:
        surf = pygame.transform.rotate(surf, angle_deg)

    return surf


def make_background(width: int, height: int) -> pygame.Surface:
    surf = pygame.Surface((width, height))

    # Sky gradient
    for y in range(height):
        t = y / height
        r = int(10  + 20  * t)
        g = int(10  + 50  * t)
        b = int(30  + 10  * t)
        pygame.draw.line(surf, (r, g, b), (0, y), (width, y))

    # Distant stands
    stand_color = (40, 60, 40)
    pygame.draw.rect(surf, stand_color, (0, height // 4, width, height // 6))
    for _ in range(350):
        x   = random.randint(0, width)
        y   = random.randint(height // 4, height // 4 + height // 6)
        r_v = random.randint(3, 6)
        col = random.choice([(200,50,50),(50,100,200),(220,220,50),(255,255,255),(50,200,50)])
        pygame.draw.circle(surf, col, (x, y), r_v)

    # Floodlights
    for lx in [80, width - 80]:
        pygame.draw.rect(surf, (180, 180, 180), (lx - 5, height // 8, 10, height // 4))
        for angle in range(-60, 61, 20):
            rad = math.radians(angle - 90)
            ex  = lx + int(80 * math.cos(rad))
            ey  = height // 8 + int(80 * math.sin(rad))
            pygame.draw.line(surf, (255, 255, 200), (lx, height // 8), (ex, ey), 1)

    # Outfield
    pygame.draw.ellipse(surf, (0, 120, 0),
                        (width // 2 - 380, height // 2 - 60, 760, 340))
    pygame.draw.ellipse(surf, (0, 160, 0),
                        (width // 2 - 340, height // 2 - 30, 680, 280))

    # Pitch strip
    pygame.draw.rect(surf, (210, 190, 140),
                     (width // 2 - 20, height // 2 + 40, 40, 160))

    # Crease lines
    pygame.draw.line(surf, WHITE,
                     (width // 2 - 50, height // 2 + 50),
                     (width // 2 + 50, height // 2 + 50), 2)
    pygame.draw.line(surf, WHITE,
                     (width // 2 - 50, height // 2 + 180),
                     (width // 2 + 50, height // 2 + 180), 2)

    # Stumps
    for sx in [width // 2 - 12, width // 2, width // 2 + 12]:
        pygame.draw.line(surf, (230, 200, 150),
                         (sx, height // 2 + 50), (sx, height // 2 + 20), 3)
    pygame.draw.line(surf, (230, 200, 150),
                     (width // 2 - 14, height // 2 + 20),
                     (width // 2 + 14, height // 2 + 20), 2)

    # Score board
    board_rect = pygame.Rect(width - 180, 60, 160, 80)
    pygame.draw.rect(surf, (20, 20, 20), board_rect, border_radius=8)
    pygame.draw.rect(surf, ACCENT, board_rect, 2, border_radius=8)

    return surf


def make_heart_surface(size: int = 28) -> pygame.Surface:
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    cx, cy, r = size // 2, size // 2, size // 4
    pygame.draw.circle(surf, RED, (cx - r // 2, cy - r // 4), r)
    pygame.draw.circle(surf, RED, (cx + r // 2, cy - r // 4), r)
    pts = [(cx - r, cy), (cx, cy + r * 2), (cx + r, cy)]
    pygame.draw.polygon(surf, RED, pts)
    return surf


def generate_all_surfaces():
    balls = {t: make_ball_surface(t) for t in (BALL_NORMAL, BALL_FIRE, BALL_GOLDEN, BALL_BOMB)}
    return {
        "balls" : balls,
        "heart" : make_heart_surface(),
    }
