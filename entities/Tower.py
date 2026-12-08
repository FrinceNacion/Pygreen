import pygame
from config.constants import SCREEN_SIZE, NORMAL_FRAME_DURATION, SLOW_FRAME_DURATION

class TowerOptions(pygame.surface.Surface):
    MARGIN = 16
    HOVER_ANIMATION_PAUSE = 1500

    def __init__(self):
        super().__init__((512, 128), pygame.SRCALPHA)
        self.is_open = False
        self.is_hovered = False
        self.opened_at = 0
        self.highlight_animation_started_at = 0
        self.frames = [
            pygame.transform.scale(
                pygame.image.load(
                    f"./assets/tower_frame/tower-frame{index:03}.png"
                ).convert_alpha(),
                self.get_size(),
            )
            for index in range(1, 6)
        ]
        self.highlight_frames = [
            pygame.transform.scale(
                pygame.image.load(
                    f"./assets/tower_frame_highlight/tower-frame-highlight{index:03}.png"
                ).convert_alpha(),
                self.get_size(),
            )
            for index in range(1, 7)
        ]
        self.rect = self.get_rect()

        self.tower_icons_assets = ["./assets/bow-frame.png"]
        self.bow_frame_img = pygame.image.load(self.tower_icons_assets[0]).convert_alpha()
        self.bow_frame_img = pygame.transform.scale(self.bow_frame_img, (64, 64))
        self.bow_frame_rect = self.bow_frame_img.get_rect()
        self.set_position(SCREEN_SIZE)

    def set_position(self, screen_size):
        self.rect.bottomleft = (self.MARGIN, screen_size[1] - self.MARGIN)
        self.bow_frame_rect.topleft = (self.rect.x + 32, self.rect.y + 32)

    def open(self):
        self.is_open = True
        self.opened_at = pygame.time.get_ticks()

    def opening_finished(self):
        return pygame.time.get_ticks() - self.opened_at >= (
            len(self.frames) - 1
        ) * NORMAL_FRAME_DURATION
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            hovered = self.is_open and self.rect.collidepoint(event.pos)
            if hovered and not self.is_hovered:
                self.highlight_animation_started_at = pygame.time.get_ticks()
            self.is_hovered = hovered


        if self.is_open and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.opening_finished() and self.bow_frame_rect.collidepoint(event.pos):
                return True
        return False

    def draw(self, screen):
        if not self.is_open:
            return
        self.set_position(screen.get_size())
        frame_index = min(
            (pygame.time.get_ticks() - self.opened_at) // NORMAL_FRAME_DURATION,
            len(self.frames) - 1,
        )
        screen.blit(self.frames[frame_index], self.rect)
        if self.opening_finished():
            screen.blit(self.bow_frame_img, self.bow_frame_rect)
        if self.is_hovered:
            now = pygame.time.get_ticks()
            highlight_animation_duration = len(self.highlight_frames) * SLOW_FRAME_DURATION
            cycle_duration = highlight_animation_duration + self.HOVER_ANIMATION_PAUSE
            cycle_position = (now - self.highlight_animation_started_at) % cycle_duration

            if cycle_position < highlight_animation_duration:
                frame_highlight_index = int(cycle_position // SLOW_FRAME_DURATION)
            else:
                frame_highlight_index = len(self.highlight_frames) - 1
            
            #frame_highlight_index = (pygame.time.get_ticks() // SLOW_FRAME_DURATION) % len(self.highlight_frames)
            screen.blit(self.highlight_frames[frame_highlight_index], self.rect)
        else:
            frame_highlight_index = 0
            

class Tower(pygame.sprite.Sprite):
    current_open_options_surface = None

    def __init__(self, slot_id, position, tower_configs=None):
        super().__init__()
        self.tower_configs = {
            config["name"]: dict(config) for config in (tower_configs or [])
        }
        self.tower_slot_assets = ["./assets/tower_slot-1.png","./assets/tower_slot-2.png"]
        self.frames = [pygame.image.load(self.tower_slot_assets[frame]).convert_alpha() for frame in range(len(self.tower_slot_assets))]
        self.animation_index = 0
        self.animation_speed = 0.1

        self.name = 'none'
        self.damage = 0
        self.range = 0
        self.cooldown = 0

        self.last_shot_time = 0
        self.image = self.frames[self.animation_index]

        self.rect = self.image.get_rect()
        self.rect.center = position

        self.options_surface = TowerOptions()

    def handle_event(self, event):
        if Tower.current_open_options_surface is self.options_surface:
            if self.options_surface.handle_event(event):
                archer_config = self.tower_configs.get("Archer Tower")
                if archer_config is None:
                    return True
                self.set_tower_properties(
                    name=archer_config["name"],
                    damage=archer_config["damage"],
                    range=archer_config["range"],
                    cooldown=archer_config["cooldown"],
                )
                self.image = pygame.Surface((120, 120))
                self.image.fill((75, 225, 75))
                self.frames = [self.image]
                self.animation_index = 0
                self.rect = self.image.get_rect(center=self.rect.center)
                self.options_surface.is_open = False
                Tower.current_open_options_surface = None
                return True

            if (event.type == pygame.MOUSEBUTTONDOWN and event.button == 1
                    and self.options_surface.rect.collidepoint(event.pos)):
                return True

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                if (Tower.current_open_options_surface is not None
                        and Tower.current_open_options_surface is not self.options_surface):
                    Tower.current_open_options_surface.is_open = False
                if self.options_surface.is_open:
                    self.options_surface.is_open = False
                else:
                    self.options_surface.open()
                Tower.current_open_options_surface = (
                    self.options_surface if self.options_surface.is_open else None
                )
                return True
        return False

    def set_tower_properties(self, name, damage, range, cooldown):
        self.name = name
        self.damage = damage
        self.range = range
        self.cooldown = cooldown

    def show_options(self, screen):
        if self.options_surface.is_open and Tower.current_open_options_surface == self.options_surface:
            self.options_surface.draw(screen)

    def is_enemy_in_range(self, enemy):
        distance = ((self.rect.x - enemy.rect.x) ** 2 + (self.rect.y - enemy.rect.y) ** 2) ** 0.5
        return distance <= self.range

    def update(self, enemies,  *args, **kwargs):
        current_time = pygame.time.get_ticks()
        self.animation_index += self.animation_speed
        if self.animation_index >= len(self.frames):
            self.animation_index = 0

        self.image = self.frames[int(self.animation_index)]
        self.image = pygame.transform.scale(self.image, (120, 120))
        self.rect = self.image.get_rect(center=self.rect.center)

        if self.name == 'none':
            return
        
        for enemy in enemies:
            if not self.is_enemy_in_range(enemy):
                continue
                
            if current_time - self.last_shot_time >= self.cooldown:
                print(f"{self.name} shooting at {enemy.name}")
                enemy.take_damage(self.damage)
                self.last_shot_time = current_time
