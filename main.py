import math

import pygame

from daily import make_rng
from letters import spawn_letter
from particles import Particles
from save import get_best, record
from share import build_share_text, copy_text
from settings import (BG, MARGIN, ROUND_TIME, SLOTS, SPAWN_INTERVAL,
                      TRAY_Y, H, W)
from sounds import Sounds
from tray import draw_slots, slot_center
from words import WORDS, score_word, streak_mult
from modes import MODES

mode = MODES[0]
rng, mode_label = make_rng(mode)

pygame.mixer.pre_init(44100, -16, 1, 512, allowedchanges=0)
pygame.init()
sfx = Sounds()
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Gather The Words")
clock = pygame.time.Clock()
title_font = pygame.font.SysFont("georgia", 30, bold=True)
letters = []
recent_spawns =[]
tray = []
best = get_best(mode_label)
new_best = False
score = 0
words_found = []
max_streak = 0
copied_note = ""
particles = Particles()
shake_timer = 0.0
SHAKE_TIME = 0.3
streak = 0
since_last = mode.streak_window + 1
time_left = mode.round_time
game_over = False
in_menu = True
paused = False
start_round = False
menu_index = 0
small_font = pygame.font.SysFont("georgia", 16)
BUTTON_W, BUTTON_H = 440, 64
button_rects = [
    pygame.Rect(W // 2 - BUTTON_W // 2, 150 + i * (BUTTON_H + 16), BUTTON_W, BUTTON_H)
    for i in range(len(MODES))
]
best_word, best_gain = "", 0
big_font = pygame.font.SysFont("georgia", 56, bold=True)
message = ""
message_color = (200, 220, 200)
message_tiner = 0.0
ui_font = pygame.font.SysFont("georgia", 22)
spawn_timer = 0.0


running = True
while running:
    dt = clock.tick(60) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif in_menu and event.type == pygame.MOUSEMOTION:
            for i, rect in enumerate(button_rects):
                if rect.collidepoint(event.pos):
                    menu_index = i

        elif in_menu and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for i, rect in enumerate(button_rects):
                if rect.collidepoint(event.pos) and MODES[i].enabled:
                    mode, in_menu, start_round = MODES[i], False, True

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                if in_menu or game_over:
                    running = False
                else:
                    paused = not paused

            elif paused:
                if event.key == pygame.K_m:
                    paused, in_menu  = False, True
                elif event.key == pygame.K_q:
                    running = False

            elif in_menu:
                if event.key == pygame.K_DOWN:
                    menu_index = (menu_index + 1) % len(MODES)
                elif event.key == pygame.K_UP:
                    menu_index = (menu_index - 1) % len(MODES)
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE) and MODES[menu_index].enabled:
                    mode, in_menu, start_round = MODES[menu_index], False, True


            elif game_over:
                if event.key == pygame.K_SPACE:
                    start_round = True

                elif event.key == pygame.K_m:
                    in_menu = True

                elif event.key == pygame.K_c:
                    text = build_share_text(mode_label, score, words_found, max_streak)
                    if copy_text(text):
                        copied_note = "Copied to clipboard!"
                    else:
                        print(text)
                        copied_note = "Clipboard unavailable, printed in terminal"


            elif event.key == pygame.K_BACKSPACE and tray:
                tray.pop()
            elif event.key == pygame.K_RETURN and tray:
                word = "".join(l.char for l in tray)
                if word in WORDS:
                    if since_last <= mode.streak_window:
                        streak += 1
                    else:
                        streak = 0
                    since_last = 0.0
                    gold_mult = 2 if any(l.gold for l in tray) else 1
                    gained0 = score_word(word)
                    gained = round(score_word(word) * streak_mult(streak) * gold_mult)
                    score += gained
                    words_found.append(word)
                    max_streak = max(max_streak, streak)
                    time_left += gained0 * mode.time_per_point
                    if gained > best_gain:
                        best_word, best_gain = word, gained
                    message, message_color = f"{word} +{gained}" + ("   GOLD x2" if gold_mult > 1 else ""), (150, 230, 150)
                    sfx.good[min(streak, 8)].play()
                    for l in tray:
                        color = (255, 196, 48) if l.gold else (244, 226, 166)
                        particles.burst(l.pos, color, 6 + 2 * streak)
                    tray.clear()
                else:
                    message, message_color = f"{word} isn't a word", (240, 130, 120)
                    shake_timer = SHAKE_TIME
                    sfx.bad.play()
                message_tiner = 1.5
            elif event.unicode.isalpha() and len(tray) < SLOTS:
                typed = event.unicode.upper()
                for letter in letters:
                    visible = 0 <= letter.pos.x <= W and 0 <= letter.pos.y <= H
                    if letter.char == typed and visible:
                        letters.remove(letter)
                        tray.append(letter)
                        sfx.pick.play()
                        break

    if start_round:
        start_round = False
        rng, mode_label = make_rng(mode)
        letters.clear()
        tray.clear()
        score, time_left, game_over = 0, mode.round_time, False
        best_word, best_gain = "", 0
        spawn_timer, message_tiner = 0.0, 0.0
        streak, since_last = 0, mode.streak_window + 1
        best, new_best = get_best(mode_label), False
        particles.items.clear()
        paused = False
        shake_timer = 0.0
        words_found, max_streak, copied_note = [], 0, ""
        recent_spawns.clear()

    if not game_over and not in_menu and not paused:
        time_left -= dt
        if time_left <= 0:
            time_left = 0
            game_over = True
            sfx.over.play()
            new_best = record(mode_label, score)
            if new_best:
                best = score

        since_last += dt
        if since_last > mode.streak_window:
            streak = 0

        spawn_timer += dt
        while spawn_timer >= mode.spawn_interval:
            spawn_timer -= mode.spawn_interval
            letters.append(spawn_letter(rng, recent_spawns))

        for letter in letters:
            letter.update(dt)
        letters = [l for l in letters
                   if -MARGIN <= l.pos.x <= W + MARGIN and -MARGIN <= l.pos.y <= H + MARGIN]
        for i, letter in enumerate(tray):
            letter.target = slot_center(i)
            letter.update(dt)

        message_tiner = max(0, message_tiner - dt)

    if not paused:
        particles.update(dt)
        shake_timer = max(0.0, shake_timer - dt)

    screen.fill(BG)
    for letter in letters:
        letter.draw(screen, title_font)
    shake = (math.sin(shake_timer * 70) * 8 * (shake_timer / SHAKE_TIME), 0)
    draw_slots(screen, shake)
    for letter in tray:
        letter.draw(screen, title_font, shake)
    particles.draw(screen)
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
            (ui_font, "Space: again | M: menu | C: copy result | Esc: quit", (150, 180, 155), 80),
        ]
        for font, text, color, dy in lines:
            img = font.render(text, True, color)
            screen.blit(img, img.get_rect(center=(W // 2, H // 2 + dy)))

        if new_best:
            img = ui_font.render("New best!", True, (150, 230, 150))
            screen.blit(img, img.get_rect(center=(W // 2, H // 2 + 50)))

        if copied_note:
            img = ui_font.render(copied_note, True, (150, 230, 150))
            screen.blit(img, img.get_rect(center=(W // 2, H // 2 + 115)))

    if streak > 0 and not game_over:
        remaining = max(0.0, 1 - since_last / mode.streak_window)
        label = ui_font.render(f"Streak {streak}  x{streak_mult(streak):g}", True, (244, 226, 166))
        screen.blit(label, (16, 44))
        pygame.draw.rect(screen, (244, 226, 166), (16, 76, int(160 * remaining), 6), border_radius=3)


    label_img = ui_font.render(mode_label, True, (150, 180, 155))
    screen.blit(label_img, label_img.get_rect(center=(W // 2, 22)))
    screen.blit(ui_font.render(f"Best: {best}", True, (150, 180, 155)), (W - 130, 44))

    if paused:
        screen.fill(BG)
        img = big_font.render("Paused", True, (244, 226, 166))
        screen.blit(img, img.get_rect(center=(W // 2, H // 2 - 60)))
        for i, text in enumerate(["Esc: resume", "M: main menu", "Q: quit"]):
            img = ui_font.render(text, True, (200, 220, 200))
            screen.blit(img, img.get_rect(center=(W // 2, H // 2 + 10 + i * 36)))

    if in_menu:
        screen.fill(BG)
        img = big_font.render("Gather the Words", True, (244, 226, 166))
        screen.blit(img, img.get_rect(center=(W // 2, 80)))

        for i, m in enumerate(MODES):
            rect = button_rects[i]
            selected = i == menu_index
            if m.enabled:
                fill = (60, 92, 68) if selected else (40, 58, 46)
                border = (244, 226, 166) if selected else (96, 130, 100)
                color = (244, 226, 166) if selected else (200, 220, 200)
            else:
                fill, border, color = (34, 46, 38), (60, 78, 64), (110, 130, 114)
            pygame.draw.rect(screen, fill, rect, border_radius=12)
            pygame.draw.rect(screen, border, rect, 2, border_radius=12)
            name = ui_font.render(m.name, True, color)
            screen.blit(name, name.get_rect(midtop=(rect.centerx, rect.y + 10)))
            blurb = small_font.render(m.blurb, True, color)
            screen.blit(blurb, blurb.get_rect(midtop=(rect.centerx, rect.y + 38)))

        rules = [
            "Letters drift in from the edges. Type a letter to gather it.",
            "Backspace drops the last letter. Enter submits a word (3+ letters).",
            "Longer words score more and every word adds time.",
            "Words submitted in quick succession build a streak multiplier."
        ]
        for i, text in enumerate(rules):
            img = small_font.render(text, True, (170, 195, 175))
            screen.blit(img, img.get_rect(center=(W // 2, 440 + i * 26)))
        hint = small_font.render("Up/Down + Enter, or click a mode", True, (150, 180, 155))
        screen.blit(hint, hint.get_rect(center=(W // 2, 590)))

    pygame.display.flip()

pygame.quit()
