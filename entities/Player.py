import pygame
from pygame.sprite import Sprite
from spritesheet.SpriteSheet import SpriteSheet

class Player(Sprite):
    ATTACK_COOLDOWN = 0.7

    def __init__(self):
        super().__init__()
        walk_spritesheet = SpriteSheet("./assets/Player_walk_SPRITESHEET.png")
        attack_spritesheet = SpriteSheet("./assets/Player_attack_SPRITESHEET.png")
        self.scale = 3

        self.animations = {
            "south": walk_spritesheet.get_row(row=0, num_frames=2, size=32, scale=self.scale),
            "west": walk_spritesheet.get_row(row=1, num_frames=2, size=32, scale=self.scale),
            "east": walk_spritesheet.get_row(row=2, num_frames=2, size=32, scale=self.scale),
            "north": walk_spritesheet.get_row(row=3, num_frames=2, size=32, scale=self.scale),
        }
        self.attack_animations = {
            "south": attack_spritesheet.get_row(row=0, num_frames=2, size=32, scale=self.scale),
            "west": attack_spritesheet.get_row(row=1, num_frames=2, size=32, scale=self.scale),
            "east": attack_spritesheet.get_row(row=2, num_frames=2, size=32, scale=self.scale),
            "north": attack_spritesheet.get_row(row=3, num_frames=2, size=32, scale=self.scale),
        }

        self.frame_index = 0
        self.animation_timer = 0.0
        self.animation_speed = 0.15
        self.direction = "south"
        self.attack_direction = self.direction
        self.is_attacking = False
        self.attack_key_was_pressed = False
        self.attack_cooldown_remaining = 0.0

        self.speed = 150
        self.image = self.animations[self.direction][self.frame_index]
        self.rect = self.image.get_rect(center=(150,150))
        self.position = pygame.Vector2(self.rect.topleft)

        self.is_moving = False

    def _handle_move(self, keys, dt):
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
        keys = pygame.key.get_pressed()
        self.is_moving = self._handle_move(keys, dt)

        attack_key_pressed = keys[pygame.K_q]
        if attack_key_pressed and not self.attack_key_was_pressed:
            if not self.is_attacking and self.attack_cooldown_remaining <= 0:
                self.is_attacking = True
                self.attack_direction = self.direction
                self.frame_index = 0
                self.animation_timer = 0.0
                self.attack_cooldown_remaining = self.ATTACK_COOLDOWN
        self.attack_key_was_pressed = attack_key_pressed

        if keys[pygame.K_z]:
            pass # Interact

    def animate(self, dt):
        if self.is_attacking:
            self.animation_timer += dt
            attack_frames = self.attack_animations[self.attack_direction]
            while self.animation_timer >= self.animation_speed:
                self.animation_timer -= self.animation_speed
                self.frame_index += 1
                if self.frame_index >= len(attack_frames):
                    self.is_attacking = False
                    self.frame_index = 0
                    self.animation_timer = 0.0
                    break

            if self.is_attacking:
                self.image = attack_frames[self.frame_index]
                return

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
        self.attack_cooldown_remaining = max(
            0.0, self.attack_cooldown_remaining - delta_time
        )
        self.handle_input(delta_time)
        self.animate(delta_time)