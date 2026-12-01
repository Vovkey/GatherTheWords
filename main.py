import math
import random
import sys
from datetime import date

import pygame

TILE_COUNTS = {
    "A": 9, "B": 2, "C": 2, "D": 4, "E": 12, "F": 2, "G": 3, "H": 2, "I": 9,
    "J": 1, "K": 1, "L": 4, "M": 2, "N": 6, "O": 8, "P": 2, "Q": 1, "R": 6,
    "S": 4, "T": 6, "U": 4, "V": 2, "W": 2, "X": 1, "Y": 2, "Z": 1,
}
POOL = "".join(ch * n for ch, n in TILE_COUNTS.items())
MARGIN = 120

STREAK_WINDOW = 5.0

ROUND_TIME  = 60

POINTS = {
    **dict.fromkeys("AEIOULNSTR", 1), **dict.fromkeys("DG", 2),
    **dict.fromkeys("BCMP", 3), **dict.fromkeys("FHVWY", 4),
    "K": 5, "J": 8, "X": 8, "Q": 10, "Z": 10,
}

def load_words(path="words.txt"):
    with open(path) as f:
        words = (line.strip() for line in f)
        return {w.upper() for w in words if len(w) >= 3 and w.isalpha()}

def streak_mult(streak):
    return 1 + 0.25 * min(streak, 8)

WORDS = load_words()

def make_rng():
    if "--random" in sys.argv:
        return random.Random(), "Free play"
    seed = int(date.today().strftime("%Y%m%d"))
    return random.Random(seed), f"Daily {date.today().isoformat()}"

rng, mode_label = make_rng()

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

def score_word(word):
    base = sum(POINTS[c] for c in word)
    return base * (len(word) - 2)

pygame.init()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Gather The Words")
clock = pygame.time.Clock()
title_font = pygame.font.SysFont("georgia", 30, bold=True)
letters = []
tray = []
score = 0
streak = 0
since_last = STREAK_WINDOW + 1
time_left = ROUND_TIME
game_over = False
best_word, best_gain = "", 0
big_font = pygame.font.SysFont("georgia", 56, bold=True)
message = ""
message_color = (200, 220, 200)
message_tiner = 0.0
ui_font = pygame.font.SysFont("georgia", 22)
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
            elif game_over:
                if event.key == pygame.K_SPACE:
                    letters.clear()
                    tray.clear()
                    score, time_left, game_over = 0, ROUND_TIME, False
                    best_word, best_gain = "", 0
                    spawn_timer, message_tiner = 0.0, 0.0
                    streak, since_last = 0, STREAK_WINDOW + 1
                    rng, mode_label = make_rng()
            elif event.key == pygame.K_BACKSPACE and tray:
                tray.pop()
            elif event.key == pygame.K_RETURN and tray:
                word = "".join(l.char for l in tray)
                if word in WORDS:
                    if since_last <= STREAK_WINDOW:
                        streak += 1
                    else:
                        streak = 0
                    since_last = 0.0
                    gained0 = score_word(word)
                    gained = round(score_word(word) * streak_mult(streak))
                    score += gained
                    time_left += gained0 * 0.5
                    if gained > best_gain:
                        best_word, best_gain = word, gained
                    message, message_color = f"{word} +{gained}", (150, 230, 150)
                    tray.clear()
                else:
                    message, message_color = f"{word} isn't a word", (240, 130, 120)
                message_tiner = 1.5
            elif event.unicode.isalpha() and len(tray) < SLOTS:
                typed = event.unicode.upper()
                for letter in letters:
                    visible = 0 <= letter.pos.x <= W and 0 <= letter.pos.y <= H
                    if letter.char == typed and visible:
                        letters.remove(letter)
                        tray.append(letter)
                        break

    if not game_over:
        time_left -= dt
        if time_left <= 0:
            time_left = 0
            game_over = True

        since_last += dt
        if since_last > STREAK_WINDOW:
            streak = 0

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

        message_tiner = max(0, message_tiner - dt)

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
    screen.blit(ui_font.render(f"Score: {score}", True, (200, 220, 200)), (16, 12))
    if message_tiner > 0:
        img = ui_font.render(message, True, message_color)
        screen.blit(img, img.get_rect(center=(W // 2, TRAY_Y - 60)))

    timer_color = (240, 130, 120) if time_left <= 10 else (200, 220, 200)
    screen.blit(ui_font.render(f"Time: {math.ceil(time_left)}", True, timer_color), (W - 130, 12))

    if game_over:
        shade = pygame.Surface((W, H), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 170))
        screen.blit(shade, (0, 0))
        lines = [
            (big_font, "Times's up!", (244, 226, 166), -90),
            (ui_font, f"Score: {score}", (200, 220, 200), -20),
            (ui_font, f"Best word: {best_word} (+{best_gain})" if best_word else "No words this round",
            (200, 220, 200), 20),
            (ui_font, "Space to play again | Esc to quit", (150, 180, 155), 80),
        ]
        for font, text, color, dy in lines:
            img = font.render(text, True, color)
            screen.blit(img, img.get_rect(center=(W // 2, H // 2 + dy)))

    if streak > 0 and not game_over:
        remaining = max(0.0, 1 - since_last / STREAK_WINDOW)
        label = ui_font.render(f"Streak {streak}  x{streak_mult(streak):g}", True, (244, 226, 166))
        screen.blit(label, (16, 44))
        pygame.draw.rect(screen, (244, 226, 166), (16, 76, int(160 * remaining), 6), border_radius=3)


    label_img = ui_font.render(mode_label, True, (150, 180, 155))
    screen.blit(label_img, label_img.get_rect(center=(W // 2, 22)))
    pygame.display.flip()

pygame.quit()
