import math

import pygame
from pygame import Vector2

from settings import GOLD_CHANCE, RADIUS, H, W

TILE_COUNTS = {
    "A": 9, "B": 2, "C": 2, "D": 4, "E": 12, "F": 2, "G": 3, "H": 2, "I": 9,
    "J": 1, "K": 1, "L": 4, "M": 2, "N": 6, "O": 8, "P": 2, "Q": 1, "R": 6,
    "S": 4, "T": 6, "U": 4, "V": 2, "W": 2, "X": 1, "Y": 2, "Z": 1,
}
POOL = "".join(ch * n for ch, n in TILE_COUNTS.items())

VOWELS = "AEIOU"
VOWEL_POOL = "".join(ch * n for ch, n in TILE_COUNTS.items() if ch in VOWELS)

def next_char(rng, recent):
    if len(recent) >= 3 and not any(c in VOWELS for c in recent[-3:]):
        ch = rng.choice(VOWEL_POOL)
    else:
        ch = rng.choice(POOL)
    recent.append(ch)
    del recent[:-4]
    return ch

class Letter:
    def __init__(self, char, pos, vel, gold=False):
        self.char = char
        self.pos = Vector2(pos)
        self.vel = Vector2(vel)
        self.target = None
        self.gold = gold

    def update(self, dt):
        if self.target is None:
            self.pos += self.vel * dt
        else:
            k = 1 - math.exp(-14 * dt)
            self.pos += (self.target - self.pos) * k

    def draw(self, surface, font, offset=(0, 0)):
        center = (int(self.pos.x + offset[0]), int(self.pos.y + offset[1]))
        if self.gold:
            pulse = 4 + 3 * math.sin(pygame.time.get_ticks() / 150)
            pygame.draw.circle(surface, (255, 214, 90), center, int(RADIUS + pulse), 2)
            fill, border =  (255, 196, 48), (170, 105, 10)
        else:
            fill, border = (244, 226, 166), (120, 186, 40)
        pygame.draw.circle(surface, fill, center, RADIUS)
        pygame.draw.circle(surface, border, center, RADIUS, 3)
        img = font.render(self.char, True, (70, 46, 20))
        surface.blit(img, img.get_rect(center=center))

def spawn_letter(rng, recent):
    off = RADIUS + 10
    speed = rng.uniform(45, 95)
    edge = rng.randrange(4)
    if edge == 0:
        pos, direction = (-off, rng.uniform(0, H * 0.75)), Vector2(1, rng.uniform(-0.3, 0.3))
    elif edge == 1:
        pos, direction = (W + off, rng.uniform(0, H * 0.75)), Vector2(-1, rng.uniform(-0.3, 0.3))
    elif edge == 2:
        pos, direction = (rng.uniform(0, W), -off), Vector2(rng.uniform(-0.3, 0.3), 1)
    else:
        pos, direction = (rng.uniform(0, W), H + off), Vector2(rng.uniform(-0.3, 0.3), -1)
    char = next_char(rng, recent)
    gold = rng.random() < GOLD_CHANCE
    return Letter(char, pos, direction.normalize() * speed, gold)
