import json
from pathlib import Path

import pygame

from config.constants import SCREEN_SIZE


class Farm(pygame.Surface):
    def __init__(self):
        super().__init__(SCREEN_SIZE)
        self.background = pygame.transform.scale(
            pygame.image.load("./assets/farm_map.png").convert(), SCREEN_SIZE
        )
        self.back_button = pygame.Rect(SCREEN_SIZE[0] - 130, 18, 110, 40)
        self.font = pygame.font.Font(None, 24)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.back_button.collidepoint(event.pos):
            return "main_menu"
        return None

    def update(self):
        pass

    def draw(self):
        self.blit(self.background, (0, 0))