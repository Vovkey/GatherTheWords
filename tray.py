import pygame
from pygame import Vector2

from settings import GAP, SLOT, SLOTS, TRAY_Y, W


def slot_center(i):
    total = SLOTS * SLOT + (SLOTS - 1) * GAP
    left = (W - total) // 2
    return Vector2(left + i * (SLOT + GAP) + SLOT / 2, TRAY_Y)

def draw_slots(surface, offset=(0, 0)):
    for i in range(SLOTS):
        c = slot_center(i)
        rect = pygame.Rect(0, 0, SLOT, SLOT)
        rect.center = (int(c.x + offset[0]), int(c.y + offset[1]))
        pygame.draw.rect(surface, (40, 58, 46), rect, border_radius=10)
        pygame.draw.rect(surface, (96, 130, 100), rect, 2, border_radius=10)
