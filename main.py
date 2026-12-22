import sys

import pygame

from config.constants import FPS, SCREEN_SIZE
from screens.Farm import Farm
from screens.MainMenu import MainMenu


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode(SCREEN_SIZE)
        pygame.display.set_caption("Anttack")
        self.clock = pygame.time.Clock()
        self.delta = 0.0
        self.main_menu = MainMenu()
        self.farm = Farm()
        self.current_screen = self.main_menu
        self.running = True

    def run(self):
        while self.running:
            self.delta = self.clock.tick(FPS) / 1000
            for event in pygame.event.get():
                next_screen = self.current_screen.handle_event(event)
                if next_screen == "farm":
                    self.current_screen = self.farm
                elif next_screen == "main_menu":
                    self.current_screen = self.main_menu
                elif event.type == pygame.QUIT:
                    self.running = False

            self.current_screen.update(self.delta)
            self.current_screen.draw()
            self.screen.blit(self.current_screen, (0, 0))
            pygame.display.flip()

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    Game().run()
