import pygame
import random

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

    def update(self, dt):
        self.pos += self.vel * dt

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

pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Gather The Words")
clock = pygame.time.Clock()
title_font = pygame.font.SysFont("georgia", 30, bold=True)
letters = []
spawn_timer = 0.0
SPAWN_INTERVAL = 0.9


running = True
while running:
    dt = clock.tick(60) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            running = False

    spawn_timer += dt
    while spawn_timer >= SPAWN_INTERVAL:
        spawn_timer -= SPAWN_INTERVAL
        letters.append(spawn_letter())

    for letter in letters:
        letter.update(dt)
    letters = [l for l in letters
               if -MARGIN <= l.pos.x <= W + MARGIN and -MARGIN <= l.pos.y <= H + MARGIN]

    screen.fill(BG)
    for letter in letters:
        letter.draw(screen, title_font)
    pygame.display.flip()

pygame.quit()
