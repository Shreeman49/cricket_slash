# ============================================================
#  bat.py – Player-controlled cricket bat
#  The bat follows the mouse. A "swing" is detected when the
#  mouse moves fast enough; during a swing the hit zone is
#  active and can register contact with balls.
# ============================================================

import pygame
import math
from settings import *
from particles import BatSwingTrail


class Bat:
    """
    Follows the mouse cursor.
    Detects swing (fast mouse movement) and exposes hit zone.
    Draws a realistic cricket bat rotated in the direction of travel.
    """

    def __init__(self):
        self.x   = WIDTH  // 2
        self.y   = HEIGHT // 2
        self.prev_x = self.x
        self.prev_y = self.y

        # Velocity of bat movement
        self.vx  = 0.0
        self.vy  = 0.0
        self.speed = 0.0

        # Swing state
        self.swinging      = False
        self.swing_timer   = 0     # countdown; > 0 means hit zone active
        self.swing_cooldown = 0    # prevents rapid re-triggers

        # Visual rotation angle (degrees)
        self.angle = -45.0         # default rest angle

        # Trail
        self.trail = BatSwingTrail()

        # Pre-render bat surface (regenerated on angle change)
        self._bat_surf      = None
        self._last_angle    = None
        self._build_bat_surf()

    # ── Update ────────────────────────────────────────────────

    def update(self, mx, my):
        """Call every frame with current mouse position."""
        self.vx = mx - self.x
        self.vy = my - self.y
        self.x  = mx
        self.y  = my
        self.speed = math.hypot(self.vx, self.vy)

        # Update angle to face direction of movement
        if self.speed > 3:
            target_angle = math.degrees(math.atan2(-self.vy, self.vx))
            # Smooth rotation
            diff = (target_angle - self.angle + 180) % 360 - 180
            self.angle += diff * 0.35

        # Swing detection
        if self.swing_cooldown > 0:
            self.swing_cooldown -= 1

        if self.speed >= MIN_SWING_SPEED and self.swing_cooldown == 0:
            self.swinging    = True
            self.swing_timer = 8    # hit zone active for 8 frames
            self.swing_cooldown = SWING_COOLDOWN
        else:
            self.swing_timer -= 1
            if self.swing_timer <= 0:
                self.swinging = False
                self.swing_timer = 0

        # Trail
        if self.speed > 5:
            self.trail.add(self.x, self.y)
        self.trail.update()

    # ── Hit zone ─────────────────────────────────────────────

    @property
    def hit_active(self) -> bool:
        return self.swing_timer > 0

    def get_hit_center(self):
        """
        The sweet spot of the bat – slightly offset in the
        direction of swing from the handle position.
        """
        if self.speed > 1:
            nx = self.vx / self.speed
            ny = self.vy / self.speed
        else:
            nx, ny = 0, -1
        # Sweet spot is 40 px ahead of bat center
        return self.x + nx * 40, self.y + ny * 40

    # ── Drawing ───────────────────────────────────────────────

    def _build_bat_surf(self):
        from asset_generator import make_bat_surface
        self._bat_surf   = make_bat_surface(0)
        self._last_angle = 0

    def draw(self, surf: pygame.Surface):
        # Draw swing trail first (behind bat)
        self.trail.draw(surf)

        # Rotate bat surface to current angle
        rotated = pygame.transform.rotate(self._bat_surf, self.angle - 90)
        rect    = rotated.get_rect(center=(int(self.x), int(self.y)))
        surf.blit(rotated, rect)

        # Draw hit zone ring when swinging
        if self.hit_active:
            alpha = int(180 * self.swing_timer / 8)
            hx, hy = self.get_hit_center()
            ring = pygame.Surface((BAT_HIT_RADIUS * 2 + 4,
                                   BAT_HIT_RADIUS * 2 + 4), pygame.SRCALPHA)
            pygame.draw.circle(ring, (255, 255, 100, alpha),
                               (BAT_HIT_RADIUS + 2, BAT_HIT_RADIUS + 2),
                               BAT_HIT_RADIUS, 3)
            surf.blit(ring, (int(hx) - BAT_HIT_RADIUS - 2,
                             int(hy) - BAT_HIT_RADIUS - 2))

        # Draw crosshair cursor dot
        pygame.draw.circle(surf, (255, 255, 200), (int(self.x), int(self.y)), 4)
        pygame.draw.circle(surf, (0, 0, 0),       (int(self.x), int(self.y)), 4, 1)
