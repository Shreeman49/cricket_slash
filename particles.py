# ============================================================
#  particles.py – Particle, floating text & hit-flash effects
# ============================================================

import pygame
import random
import math
from settings import *


class Particle:
    def __init__(self, x, y, color):
        angle     = random.uniform(0, math.pi * 2)
        speed     = random.uniform(2, 9)
        self.x    = x
        self.y    = y
        self.vx   = math.cos(angle) * speed
        self.vy   = math.sin(angle) * speed - random.uniform(1, 4)
        self.life = PARTICLE_LIFE + random.randint(-8, 8)
        self.max_life = self.life
        self.color    = color
        self.radius   = random.randint(2, 5)

    def update(self):
        self.x  += self.vx
        self.y  += self.vy
        self.vy += 0.3
        self.vx *= 0.96
        self.life -= 1

    def draw(self, surf):
        if self.life <= 0:
            return
        alpha  = int(255 * self.life / self.max_life)
        radius = max(1, int(self.radius * self.life / self.max_life))
        temp   = pygame.Surface((radius * 2 + 2, radius * 2 + 2), pygame.SRCALPHA)
        pygame.draw.circle(temp, (*self.color, alpha), (radius + 1, radius + 1), radius)
        surf.blit(temp, (int(self.x) - radius - 1, int(self.y) - radius - 1))

    @property
    def alive(self):
        return self.life > 0


class FloatingText:
    def __init__(self, x, y, text, color=WHITE, size=28, bold=True):
        self.x    = x
        self.y    = y
        self.text = text
        self.vy   = -2.0
        self.life = 60
        self.max_life = self.life
        self.font  = pygame.font.SysFont("Arial", size, bold=bold)
        self.color = color

    def update(self):
        self.y    += self.vy
        self.vy   *= 0.97
        self.life -= 1

    def draw(self, surf):
        if self.life <= 0:
            return
        alpha = int(255 * self.life / self.max_life)
        label = self.font.render(self.text, True, self.color)
        tmp   = pygame.Surface(label.get_size(), pygame.SRCALPHA)
        tmp.blit(label, (0, 0))
        tmp.set_alpha(alpha)
        surf.blit(tmp, (int(self.x) - label.get_width() // 2,
                        int(self.y) - label.get_height() // 2))

    @property
    def alive(self):
        return self.life > 0


class HitFlash:
    """
    Expanding ring that flashes at the point of bat contact.
    """
    def __init__(self, x, y, color=WHITE):
        self.x     = x
        self.y     = y
        self.color = color
        self.life  = 20
        self.max_life = self.life
        self.radius   = 10

    def update(self):
        self.life   -= 1
        self.radius += 4

    def draw(self, surf):
        if self.life <= 0:
            return
        alpha = int(255 * self.life / self.max_life)
        width = max(1, int(4 * self.life / self.max_life))
        temp  = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        pygame.draw.circle(temp, (*self.color, alpha),
                           (int(self.x), int(self.y)), int(self.radius), width)
        surf.blit(temp, (0, 0))

    @property
    def alive(self):
        return self.life > 0


class BatSwingTrail:
    """
    Stores recent bat positions and draws a fading arc trail.
    """
    def __init__(self):
        self.points = []   # list of (x, y, life)
        self.max_life = 18

    def add(self, x, y):
        self.points.append([x, y, self.max_life])

    def update(self):
        for p in self.points:
            p[2] -= 1
        self.points = [p for p in self.points if p[2] > 0]

    def draw(self, surf):
        if len(self.points) < 2:
            return
        for i in range(1, len(self.points)):
            t     = self.points[i][2] / self.max_life
            alpha = int(200 * t)
            width = max(1, int(6 * t))
            col   = (int(255 * t), int(200 * t), int(50 * (1 - t)))
            tmp   = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            pygame.draw.line(tmp, (*col, alpha),
                             (int(self.points[i-1][0]), int(self.points[i-1][1])),
                             (int(self.points[i][0]),   int(self.points[i][1])),
                             width)
            surf.blit(tmp, (0, 0))


class ParticleSystem:
    def __init__(self):
        self.particles : list[Particle]    = []
        self.texts     : list[FloatingText]= []
        self.flashes   : list[HitFlash]    = []

    def emit(self, x, y, color, count=PARTICLE_COUNT):
        for _ in range(count):
            self.particles.append(Particle(x, y, color))

    def add_text(self, x, y, text, color=WHITE, size=28, bold=True):
        self.texts.append(FloatingText(x, y, text, color, size, bold))

    def add_flash(self, x, y, color=WHITE):
        self.flashes.append(HitFlash(x, y, color))

    def update(self):
        self.particles = [p for p in self.particles if p.alive]
        self.texts     = [t for t in self.texts     if t.alive]
        self.flashes   = [f for f in self.flashes   if f.alive]
        for obj in self.particles + self.texts + self.flashes:
            obj.update()

    def draw(self, surf):
        for obj in self.flashes + self.particles + self.texts:
            obj.draw(surf)

    def clear(self):
        self.particles.clear()
        self.texts.clear()
        self.flashes.clear()
