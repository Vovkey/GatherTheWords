import math
import random

import pygame

from settings import H, W

TOP = (22, 38, 30)
BOTTOM = (38, 64, 44)

def make_background():
    surf = pygame.Surface((W, H))
    for y in range(H):
        t = y / (H - 1)
        color = tuple(int(TOP[i] + (BOTTOM[i] - TOP[i]) * t) for i in range(3))
        pygame.draw.line(surf, color, (0, y), (W, y))
    return surf


class Motes:

    def __init__(self, n=45):
        self.items = [self._new(True) for _ in range(n)]

    def _new(self, anywhere):
        y = random.uniform(0, H) if anywhere else H + 10

        return [random.uniform(0, W), y, random.uniform(8, 22),
                random.uniform(1, 3), random.uniform(0, math.tau)]

    def update(self, dt):
        for i, m in enumerate(self.items):
            m[1] -= m[2] * dt
            m[4] += dt
            if m[1] < -10:
                self.items[i] = self._new(False)


    def draw(self, surface):
        for x, y, _speed, r, phase in self.items:
            sway = math.sin(phase) * 12
            pygame.draw.circle(surface, (140, 180, 120), (int(x + sway), int(y)), int(r))
