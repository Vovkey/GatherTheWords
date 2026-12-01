import pygame
import random
import math

import tray

TILE_COUNTS = {
    "A": 9, "B": 2, "C": 2, "D": 4, "E": 12, "F": 2, "G": 3, "H": 2, "I": 9,
    "J": 1, "K": 1, "L": 4, "M": 2, "N": 6, "O": 8, "P": 2, "Q": 1, "R": 6,
    "S": 4, "T": 6, "U": 4, "V": 2, "W": 2, "X": 1, "Y": 2, "Z": 1,
}
POOL = "".join(ch * n for ch, n in TILE_COUNTS.items())
MARGIN = 120

rng = random.Random()

W, H = 960, 640
BG = (28, 44, 34)

from pygame import Vector2

RADIUS = 26

class Letter:
    def __init__(self, char, pos, vel):
        self.char = char
        self.pos = Vector2(pos)
        self.vel = Vector2(vel)
        self.target = None

    def contains(self, p):
        return self.pos.distance_to(p) <= RADIUS

    def update(self, dt):
        if self.target is None:
            self.pos += self.vel * dt
        else:
            k = 1 - math.exp(-14 * dt)
            self.pos += (self.target - self.pos) * k

    def draw(self, surface, font):
        center = (int(self.pos.x), int(self.pos.y))
        pygame.draw.circle(surface, (244, 226, 166), center, RADIUS)
        pygame.draw.circle(surface, (120, 86, 40), center, RADIUS, 3)
        img = font.render(self.char, True, (70, 46, 20))
        surface.blit(img, img.get_rect(center=center))

def spawn_letter():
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
    return Letter(rng.choice(POOL), pos, direction.normalize() * speed)

SLOTS = 10
SLOT = 56
GAP = 8
TRAY_Y = H - 70

def slot_center(i):
    total = SLOTS * SLOT + (SLOTS - 1) * GAP
    left = (W - total) // 2
    return Vector2(left + i * (SLOT + GAP) + SLOT / 2, TRAY_Y)

pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Gather The Words")
clock = pygame.time.Clock()
title_font = pygame.font.SysFont("georgia", 30, bold=True)
letters = []
tray = []
spawn_timer = 0.0
SPAWN_INTERVAL = 0.9


running = True
while running:
    dt = clock.tick(60) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_BACKSPACE and tray:
                tray.pop()
            elif event.key == pygame.K_RETURN:
                print("submitted", "".join(l.char for l in tray))
                tray.clear()
            elif event.unicode.isalpha() and len(tray) < SLOTS:
                typed = event.unicode.upper()
                for letter in letters:
                    visible = 0 <= letter.pos.x <= W and 0 <= letter.pos.y <= H
                    if letter.char == typed and visible:
                        letters.remove(letter)
                        tray.append(letter)
                        break

    spawn_timer += dt
    while spawn_timer >= SPAWN_INTERVAL:
        spawn_timer -= SPAWN_INTERVAL
        letters.append(spawn_letter())

    for letter in letters:
        letter.update(dt)
    letters = [l for l in letters
               if -MARGIN <= l.pos.x <= W + MARGIN and -MARGIN <= l.pos.y <= H + MARGIN]
    for i, letter in enumerate(tray):
        letter.target = slot_center(i)
        letter.update(dt)

    screen.fill(BG)
    for letter in letters:
        letter.draw(screen, title_font)
    for i in range(SLOTS):
        c = slot_center(i)
        rect = pygame.Rect(0, 0, SLOT, SLOT)
        rect.center = (int(c.x), int(c.y))
        pygame.draw.rect(screen, (40, 58, 46), rect, border_radius=10)
        pygame.draw.rect(screen, (96, 130, 100), rect, 2, border_radius=10)
    for letter in tray:
        letter.draw(screen, title_font)
    pygame.display.flip()

pygame.quit()
