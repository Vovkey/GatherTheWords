import math
import random

import pygame
from pygame import Vector2


class Particles:
    def __init__(self):
        self.items = []

    def burst(self, pos, color, n=10):
        for _ in range(n):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(80, 260)
            vel = Vector2(math.cos(angle), math.sin(angle)) * speed
            life = random.uniform(0.4, 0.8)
            self.items.append([Vector2(pos), vel, life, life, color])

    def update(self, dt):
        for p in self.items:
            p[1].y += 400 * dt
            p[0] += p[1] * dt
            p[2] -= dt
        self.items = [p for p in self.items if p[2] > 0]

    def draw(self, surface):
        for pos, _vel, life, max_life, color in self.items:
            radius = max(1, int(5 * life / max_life))
            pygame.draw.circle(surface, color, (int(pos.x), int(pos.y)), radius)
