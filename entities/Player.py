import pygame
from pygame.sprite import Sprite
from spritesheet.SpriteSheet import SpriteSheet

class Player(Sprite):

    def __init__(self):
        super().__init__()
        walk_spritesheet = SpriteSheet("./assets/Player_walk_SPRITESHEET.png")

        self.animations = {
            "south": walk_spritesheet.get_row(row=0, num_frames=2, size=32, scale=5),
            "west": walk_spritesheet.get_row(row=1, num_frames=2, size=32, scale=5),
            "east": walk_spritesheet.get_row(row=2, num_frames=2, size=32, scale=5),
            "north": walk_spritesheet.get_row(row=3, num_frames=2, size=32, scale=5),
        }

        self.frame_index = 0
        self.animation_timer = 0.0
        self.animation_speed = 0.15
        self.direction = "south"

        self.speed = 150
        self.image = self.animations[self.direction][self.frame_index]
        self.rect = self.image.get_rect(center=(150,150))
        self.position = pygame.Vector2(self.rect.topleft)

        self.is_moving = False

    def _handle_move(self, dt):
        keys = pygame.key.get_pressed()
        move_x = keys[pygame.K_d] - keys[pygame.K_a]
        move_y = keys[pygame.K_s] - keys[pygame.K_w]
        
        movement = pygame.Vector2(move_x, move_y)
        if movement.length_squared() == 0:
            return False
        
        if abs(move_x) > abs(move_y):
            self.direction = "east" if move_x > 0 else "west"
        else:
            self.direction = "south" if move_y > 0 else "north"
        
        movement.normalize_ip()
        self.position += movement * self.speed * dt
        self.rect.topleft = round(self.position.x), round(self.position.y)
        return True

    def handle_input(self, dt):
        self.is_moving = self._handle_move(dt)

    def animate(self, dt):
        if self.is_moving:
            self.animation_timer += dt
            while self.animation_timer >= self.animation_speed:
                self.animation_timer -= self.animation_speed
                self.frame_index = (self.frame_index + 1) % len(
                    self.animations[self.direction]
                )
        else:
            self.frame_index = 0
            self.animation_timer = 0.0

        self.image = self.animations[self.direction][self.frame_index]

    def update(self, delta_time, *args, **kwargs):
        self.handle_input(delta_time)
        self.animate(delta_time)