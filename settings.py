# ============================================================
#  settings.py – Global constants for Cricket Bat Smash
# ============================================================

import os

# ── Window ──────────────────────────────────────────────────
TITLE        = "Cricket Bat Smash – Hit the Balls!"
WIDTH        = 900
HEIGHT       = 700
FPS          = 60

# ── Paths ───────────────────────────────────────────────────
BASE_DIR     = os.path.dirname(os.path.abspath(__file__))
SCORES_FILE  = os.path.join(BASE_DIR, "highscores.json")

# ── Colors ──────────────────────────────────────────────────
WHITE        = (255, 255, 255)
BLACK        = (0,   0,   0)
RED          = (220,  50,  50)
GREEN        = ( 50, 205,  50)
YELLOW       = (255, 215,   0)
ORANGE       = (255, 140,   0)
DARK_GRAY    = ( 30,  30,  40)
BLUE         = ( 30, 144, 255)
LIGHT_GRAY   = (180, 180, 180)
GOLD         = (255, 200,   0)
CREAM        = (255, 245, 200)
BROWN        = (139,  90,  43)
DARK_BROWN   = ( 80,  50,  20)
TAN          = (210, 180, 140)

# UI palette
BG_TOP       = ( 10,  10,  30)
BG_BOTTOM    = ( 20,  40,  20)
UI_DARK      = ( 20,  20,  35)
ACCENT       = (255, 180,   0)
ACCENT2      = ( 50, 220, 120)

# ── Ball types ──────────────────────────────────────────────
BALL_NORMAL  = "normal"
BALL_FIRE    = "fire"
BALL_GOLDEN  = "golden"
BALL_BOMB    = "bomb"

# ── Ball configs ────────────────────────────────────────────
BALL_CONFIG  = {
    BALL_NORMAL : {"color": (180,  40,  40), "radius": 22, "points":  10, "glow": (255,  80,  80)},
    BALL_FIRE   : {"color": (255, 100,   0), "radius": 24, "points":  25, "glow": (255, 200,   0)},
    BALL_GOLDEN : {"color": (255, 200,   0), "radius": 22, "points":  50, "glow": (255, 255, 100)},
    BALL_BOMB   : {"color": ( 40,  40,  40), "radius": 24, "points":   0, "glow": ( 80, 200,  80)},
}

# ── Physics ─────────────────────────────────────────────────
GRAVITY          = 0.32
BALL_SPEED_MIN   = 5
BALL_SPEED_MAX   = 9

# ── Bat ─────────────────────────────────────────────────────
BAT_WIDTH        = 18
BAT_HEIGHT       = 90
BAT_COLOR        = (160, 100,  40)
BAT_HANDLE_COLOR = (80,  40,  10)
BAT_HIT_RADIUS   = 55   # collision radius around bat center

# ── Difficulty ──────────────────────────────────────────────
INITIAL_SPAWN_INTERVAL = 90
MIN_SPAWN_INTERVAL     = 28
DIFFICULTY_STEP        = 4
DIFFICULTY_PERIOD      = 600

# ── Combo ────────────────────────────────────────────────────
COMBO_WINDOW = 50

# ── Lives ────────────────────────────────────────────────────
MAX_LIVES    = 3

# ── Swing detection ─────────────────────────────────────────
MIN_SWING_SPEED  = 10   # pixels/frame to register a swing
SWING_COOLDOWN   = 12   # frames before another swing registers

# ── Particle ─────────────────────────────────────────────────
PARTICLE_COUNT   = 16
PARTICLE_LIFE    = 38
