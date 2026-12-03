import array
import math

import pygame

RATE = 44100


def tone(freq, duration, volume=0.3, wave="sine", slide=0.0):
    n = int(RATE * duration)
    buf = array.array("h")
    phase = 0.0
    for i in range(n):
        t = i / n
        phase += 2 * math.pi * (freq + slide * t) / RATE
        s = math.sin(phase)
        if wave == "square":
            s = 1.0 if s >= 0 else -1.0
        attack = min(1.0, i / 200)
        env = attack * (1 - t) ** 2
        buf.append(int(32767 * volume * s * env))
    return pygame.mixer.Sound(buffer=buf.tobytes())

class _Silent:
    def play(self):
        pass

class Sounds:
    def __init__(self):
        if pygame.mixer.get_init() is None:
            silent = _Silent()
            self.pick = self.bad = self.over = silent
            self.good = [silent] * 9
            return
        self.pick = tone(660, 0.06, 0.25)
        self.bad = tone(130, 0.25, 0.25, wave="square")
        self.over = tone(440, 0.8, 0.3, slide=-300)
        self.good = [tone(523 * 2 ** (s / 12), 0.22, 0.3, slide=180) for s in range(9)]
