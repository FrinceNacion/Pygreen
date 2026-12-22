import json
from pathlib import Path
from entities.Player import Player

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
        player = Player()
        self.player_group = pygame.sprite.GroupSingle(player)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.back_button.collidepoint(event.pos):
            return "main_menu"
        return None

    def update(self, delta_time=0.0):
        self.player_group.update(delta_time)

    def draw(self):
        self.blit(self.background, (0, 0))
        self.player_group.draw(self)