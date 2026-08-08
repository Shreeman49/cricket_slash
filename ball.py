import pygame
import random
import math
from settings import *


class Ball:
    surfaces: dict = {}

    def __init__(self, ball_type: str = BALL_NORMAL):
        cfg = BALL_CONFIG[ball_type]
        self.type     = ball_type
        self.radius   = cfg["radius"]
        self.points   = cfg["points"]
        self.color    = cfg["color"]
        self.glow_col = cfg["glow"]

        
        side = random.choice([-1, 1])
        if side == -1:
            
            self.x  = -self.radius - 10
            self.vx = random.uniform(BALL_SPEED_MIN, BALL_SPEED_MAX)
        else:
            
            self.x  = WIDTH + self.radius + 10
            self.vx = -random.uniform(BALL_SPEED_MIN, BALL_SPEED_MAX)

        
        self.y  = random.randint(int(HEIGHT * 0.20), int(HEIGHT * 0.60))
        self.vy = random.uniform(-4, 1)   

        self.alive  = True
        self.hit    = False
        self.missed = False

        self.angle     = random.uniform(0, 360)
        self.spin_rate = random.uniform(-5, 5)
        self.anim_tick = random.randint(0, 60)

        
        self.hit_pieces: list[dict] = []

    

    def update(self):
        if not self.alive:
            self._update_pieces()
            return

        self.x  += self.vx
        self.y  += self.vy
        self.vy += GRAVITY * 0.4      
        self.angle      = (self.angle + self.spin_rate) % 360
        self.anim_tick += 1

        
        if self.x < -80 or self.x > WIDTH + 80:
            if not self.hit:
                self.missed = True
            self.alive = False

        
        if self.y > HEIGHT + 60:
            if not self.hit:
                self.missed = True
            self.alive = False

    def _update_pieces(self):
        for p in self.hit_pieces:
            p["x"]  += p["vx"]
            p["y"]  += p["vy"]
            p["vy"] += GRAVITY
            p["life"] -= 1

    

    def register_hit(self, bat_vx=0, bat_vy=0):
        
        if not self.alive:
            return
        self.hit   = True
        self.alive = False
        
        for _ in range(2):
            angle = random.uniform(0, math.pi * 2)
            spd   = random.uniform(5, 11)
            self.hit_pieces.append({
                "x"   : self.x,
                "y"   : self.y,
                "vx"  : math.cos(angle) * spd,
                "vy"  : math.sin(angle) * spd - 4,
                "life": 28,
            })

    

    def distance_to(self, px, py) -> float:
        return math.hypot(self.x - px, self.y - py)

    def collides_with_bat(self, bat_cx, bat_cy, hit_radius) -> bool:
        return self.distance_to(bat_cx, bat_cy) <= (self.radius + hit_radius)

    

    def draw(self, surf: pygame.Surface):
        if self.alive:
            self._draw_ball(surf)
        else:
            self._draw_pieces(surf)

    def _draw_ball(self, surf):
        r  = self.radius

        
        if self.type in (BALL_FIRE, BALL_GOLDEN):
            pulse = 1 + 0.15 * math.sin(self.anim_tick * 0.15)
            gr    = int(r * 2 * pulse)
            glow  = pygame.Surface((gr * 2, gr * 2), pygame.SRCALPHA)
            for dr in range(gr, 0, -4):
                alpha = int(80 * (dr / gr) ** 0.5)
                pygame.draw.circle(glow, (*self.glow_col, alpha), (gr, gr), dr)
            surf.blit(glow, (int(self.x) - gr, int(self.y) - gr))

        if self.type == BALL_BOMB:
            pulse = 1 + 0.12 * abs(math.sin(self.anim_tick * 0.1))
            gr    = int(r * 2 * pulse)
            glow  = pygame.Surface((gr * 2, gr * 2), pygame.SRCALPHA)
            pygame.draw.circle(glow, (0, 200, 0, 60), (gr, gr), gr)
            surf.blit(glow, (int(self.x) - gr, int(self.y) - gr))

        if self.type in Ball.surfaces:
            img  = pygame.transform.rotate(Ball.surfaces[self.type], self.angle)
            rect = img.get_rect(center=(int(self.x), int(self.y)))
            surf.blit(img, rect)
        else:
            pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), r)

    def _draw_pieces(self, surf):
        for p in self.hit_pieces:
            if p["life"] <= 0:
                continue
            alpha  = int(255 * p["life"] / 28)
            r      = self.radius
            tmp    = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(tmp, (*self.color, alpha), (r + 1, r + 1), r)
            surf.blit(tmp, (int(p["x"]) - r - 1, int(p["y"]) - r - 1))

    @property
    def pieces_done(self):
        return all(p["life"] <= 0 for p in self.hit_pieces)


def choose_ball_type(score: int) -> str:
    roll = random.random()
    if score >= 30 and roll < 0.12:
        return BALL_BOMB
    elif score >= 20 and roll < 0.25:
        return BALL_GOLDEN
    elif roll < 0.45:
        return BALL_FIRE
    return BALL_NORMAL
