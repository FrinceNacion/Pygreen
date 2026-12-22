import pygame

from config.constants import NORMAL_FRAME_DURATION, SCREEN_SIZE, SLOW_FRAME_DURATION


class AnthillOptions(pygame.Surface):
    MARGIN = 16
    ICON_FRAME_SPACING = 16

    def __init__(self):
        super().__init__((512, 128), pygame.SRCALPHA)
        self.is_open = False
        self.is_hovered = False
        self.opened_at = 0
        self.highlight_started_at = 0
        self.frames = self._load("anthill_frame/anthill-frame", 1, 5, self.get_size())
        self.highlight_frames = self._load("anthill_frame_highlight/anthill-frame-highlight", 1, 6, self.get_size())
        self.close_frames = self._load("anthill_frame_close/anthill-frame-close", 1, 2, self.get_size())
        self.icon_frames = self._load("anthill_icons/anthill_icon_jaw/anthill_icon_jaw", 1, 6, (128, 128))
        self.icon_backgrounds = self._load("anthill_icon_frame/anthill_icon_frame", 1, 6, (128, 128))
        self.rect = self.get_rect()
        self.close_rect = pygame.Rect(0, 0, 92, 44)
        self.icon_rects = [self.icon_backgrounds[0].get_rect() for _ in range(3)]
        self.icon_frame_indexes = [0] * len(self.icon_rects)
        self.set_position(SCREEN_SIZE)

    @staticmethod
    def _load(prefix, first, last, size):
        return [
            pygame.transform.scale(
                pygame.image.load(f"./assets/{prefix}{index:03}.png").convert_alpha(), size
            )
            for index in range(first, last + 1)
        ]

    def set_position(self, screen_size):
        self.rect.bottomleft = (self.MARGIN, screen_size[1] - self.MARGIN)
        self.close_rect.topright = self.rect.topright
        width = self.icon_rects[0].width
        row_width = len(self.icon_rects) * width + (len(self.icon_rects) - 1) * self.ICON_FRAME_SPACING
        start_x = self.rect.centerx - row_width // 2 - 30
        for index, icon_rect in enumerate(self.icon_rects):
            icon_rect.topleft = (start_x + index * (width + self.ICON_FRAME_SPACING), self.rect.top)

    def open(self):
        self.is_open = True
        self.opened_at = pygame.time.get_ticks()

    def ready(self):
        return pygame.time.get_ticks() - self.opened_at >= (len(self.frames) - 1) * NORMAL_FRAME_DURATION

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            was_hovered = self.is_hovered
            self.is_hovered = self.is_open and self.rect.collidepoint(event.pos)
            if self.is_hovered and not was_hovered:
                self.highlight_started_at = pygame.time.get_ticks()
            for index, icon_rect in enumerate(self.icon_rects):
                self.icon_frame_indexes[index] = -1 if icon_rect.collidepoint(event.pos) else 0

        if self.is_open and self.ready() and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.icon_rects[0].collidepoint(event.pos):
                return "jaw_anthill"
            if self.close_rect.collidepoint(event.pos):
                self.is_open = False
        return None

    def draw(self, screen):
        if not self.is_open:
            return
        self.set_position(screen.get_size())
        frame_index = min((pygame.time.get_ticks() - self.opened_at) // NORMAL_FRAME_DURATION, len(self.frames) - 1)
        screen.blit(self.frames[frame_index], self.rect)
        if self.is_hovered:
            duration = len(self.highlight_frames) * SLOW_FRAME_DURATION
            position = (pygame.time.get_ticks() - self.highlight_started_at) % duration
            screen.blit(self.highlight_frames[int(position // SLOW_FRAME_DURATION)], self.rect)
        if self.ready():
            screen.blit(self.close_frames[0], self.close_rect)
            for index, icon_rect in enumerate(self.icon_rects):
                frame_index = self.icon_frame_indexes[index]
                screen.blit(self.icon_backgrounds[frame_index], icon_rect)
                screen.blit(self.icon_frames[frame_index], icon_rect)


class Anthill(pygame.sprite.Sprite):
    current_open_options = None

    def __init__(self, plot_id, position, anthill_configs=None):
        super().__init__()
        self.plot_id = plot_id
        self.anthill_configs = {item["name"]: dict(item) for item in (anthill_configs or [])}
        self.frames = [
            pygame.transform.scale(
                pygame.image.load(f"./assets/anthill/anthill{index:03}.png").convert_alpha(), (120, 120)
            )
            for index in range(1, 3)
        ]
        self.frame_index = 0
        self.name = "empty"
        self.growth_time = 0
        self.harvest_value = 0
        self.image = self.frames[0]
        self.rect = self.image.get_rect(center=position)
        self.options = AnthillOptions()

    def handle_event(self, event):
        if Anthill.current_open_options is self.options:
            choice = self.options.handle_event(event)
            if choice == "jaw_anthill":
                config = self.anthill_configs.get("Jaw Anthill")
                if config:
                    self.name = config["name"]
                    self.growth_time = config["growth_time"]
                    self.harvest_value = config["harvest_value"]
                    self.options.is_open = False
                    Anthill.current_open_options = None
                return True
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.options.rect.collidepoint(event.pos):
                return True

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos):
            if Anthill.current_open_options is not None and Anthill.current_open_options is not self.options:
                Anthill.current_open_options.is_open = False
            self.options.is_open = not self.options.is_open
            if self.options.is_open:
                self.options.open()
            Anthill.current_open_options = self.options if self.options.is_open else None
            return True
        return False

    def show_options(self, screen):
        if self.options.is_open and Anthill.current_open_options is self.options:
            self.options.draw(screen)

    def update(self):
        self.image = self.frames[self.frame_index]
