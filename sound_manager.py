

import pygame
import math
import struct
import wave
import io

_ENABLED = False
_sounds  = {}


def init_sounds():
    global _ENABLED, _sounds
    try:
        pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=512)
        _sounds = {
            "hit"    : _make_hit_sound(),
            "bomb"   : _make_bomb_sound(),
            "golden" : _make_golden_sound(),
            "miss"   : _make_miss_sound(),
            "combo"  : _make_combo_sound(),
            "swing"  : _make_swing_sound(),
        }
        _ENABLED = True
    except Exception:
        _ENABLED = False


def play(name: str):
    if not _ENABLED:
        return
    snd = _sounds.get(name)
    if snd:
        snd.play()


def _sine_wave(freq, duration, volume=0.5, sr=44100):
    n  = int(sr * duration)
    buf = []
    for i in range(n):
        t   = i / sr
        env = math.exp(-t * 8)
        val = int(32767 * volume * env * math.sin(2 * math.pi * freq * t))
        buf.append(struct.pack('<h', max(-32768, min(32767, val))))
    return b''.join(buf)


def _noise(duration, volume=0.4, sr=44100):
    import random
    n   = int(sr * duration)
    buf = []
    for i in range(n):
        t   = i / sr
        env = math.exp(-t * 12)
        val = int(32767 * volume * env * (random.random() * 2 - 1))
        buf.append(struct.pack('<h', max(-32768, min(32767, val))))
    return b''.join(buf)


def _to_sound(raw, sr=44100):
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(raw)
    buf.seek(0)
    return pygame.mixer.Sound(file=buf)


def _make_hit_sound():
    
    return _to_sound(_sine_wave(320, 0.10, 0.7) + _sine_wave(200, 0.06, 0.4))

def _make_swing_sound():
    
    return _to_sound(_sine_wave(600, 0.06, 0.3) + _sine_wave(300, 0.04, 0.2))

def _make_bomb_sound():
    return _to_sound(_noise(0.35, 0.8))

def _make_golden_sound():
    raw = (_sine_wave(523, 0.07, 0.5) +
           _sine_wave(659, 0.07, 0.5) +
           _sine_wave(784, 0.12, 0.6))
    return _to_sound(raw)

def _make_miss_sound():
    return _to_sound(_sine_wave(220, 0.15, 0.4))

def _make_combo_sound():
    raw = (_sine_wave(440, 0.05, 0.4) +
           _sine_wave(554, 0.05, 0.4) +
           _sine_wave(659, 0.08, 0.5))
    return _to_sound(raw)
