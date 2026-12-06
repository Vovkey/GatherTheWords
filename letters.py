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

LEAF_FILLS = [(118, 168, 92), (140, 186, 100), (98, 150, 84)]
LEAF_EDGES = [(58, 98, 52), (70, 112, 58), (50, 88, 40)]

def leaf_outline(length, width, steps=10):
    top = []
    for k in range(steps + 1):
        t = k / steps
        x = -length + 2 * length * t
        w = width * math.sin(math.pi * t) ** 0.75
        top.append((x, -w))
    bottom = [(x, -y) for x, y in reversed(top[1:-1])]
    return top + bottom

LEAF_LEN = RADIUS * 1.25
LEAF = leaf_outline(LEAF_LEN, RADIUS * 0.95)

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
        self.angle = math.atan2(self.vel.y, self.vel.x)
        self.age = 0.0

    def update(self, dt):
        self.age += dt
        if self.target is None:
            self.pos += self.vel * dt
        else:
            k = 1 - math.exp(-14 * dt)
            self.pos += (self.target - self.pos) * k
            self.angle += (0.0 - self.angle) * k

    def draw(self, surface, font, offset=(0, 0)):
        cx = self.pos.x + offset[0]
        cy = self.pos.y + offset[1]
        sway= 0.0 if self.target is not None else 0.25 * math.sin(self.age * 2.2 + self.pos.x * 0.01)
        a = self.angle + sway
        cos_a, sin_a = math.cos(a), math.sin(a)
        pts = [(cx + x * cos_a - y * sin_a, cy + x * sin_a + y * cos_a) for x, y in LEAF]

        shade = ord(self.char) % 3
        if self.gold:
            pulse = 4 + 3 * math.sin(pygame.time.get_ticks() / 150)
            pygame.draw.circle(surface, (255, 214, 90), (int(cx), int(cy)), int(RADIUS * 1.35 + pulse), 2)
            fill, edge, text_color = (255, 196, 48), (170, 105, 10), (70, 46, 20)
        else:
            fill, edge, text_color = LEAF_FILLS[shade], LEAF_EDGES[shade], (250, 244, 214)

        pygame.draw.polygon(surface, fill, pts)
        pygame.draw.polygon(surface, edge, pts, 3)
        tip = (cx + LEAF_LEN * 0.9 * cos_a, cy + LEAF_LEN * 0.9 * sin_a)
        base = (cx - LEAF_LEN * 0.9 * cos_a, cy - LEAF_LEN * 0.9 * sin_a)
        pygame.draw.line(surface, edge, base, tip, 2)
        img = font.render(self.char, True, text_color)
        surface.blit(img, img.get_rect(center=(int(cx), int(cy))))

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
