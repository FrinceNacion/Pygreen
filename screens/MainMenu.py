import pygame

from config.constants import FONT_SIZE_LARGE, FONT_SIZE_NORMAL, SCREEN_SIZE


class MainMenu(pygame.Surface):
    def __init__(self):
        super().__init__(SCREEN_SIZE)
        self.title_font = pygame.font.Font(None, FONT_SIZE_LARGE)
        self.button_font = pygame.font.Font(None, FONT_SIZE_NORMAL)
        center_x = SCREEN_SIZE[0] // 2
        self.play_button = pygame.Rect(0, 0, 220, 50)
        self.play_button.center = (center_x, SCREEN_SIZE[1] // 2)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.play_button.collidepoint(event.pos):
            return "farm"
        return None

    def update(self, delta_time=0.0):
        pass

    def draw(self):
        self.fill("black")
        title = self.title_font.render("Anttack Farm", True, "tomato3")
        self.blit(title, title.get_rect(center=(SCREEN_SIZE[0] // 2, SCREEN_SIZE[1] // 2 - 100)))
        pygame.draw.rect(self, (45, 45, 45), self.play_button, border_radius=6)
        pygame.draw.rect(self, "white", self.play_button, width=2, border_radius=6)
        label = self.button_font.render("Play", True, "white")
        self.blit(label, label.get_rect(center=self.play_button.center))
