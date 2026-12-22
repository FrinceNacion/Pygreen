import pygame

class SpriteSheet:
    def __init__(self, filename):
        self.sheet = pygame.image.load(filename).convert_alpha()

    def get_sprite(self, col, row, size=32, scale=1):
        # Create a 32x32 transparent surface
        image = pygame.Surface((size, size), pygame.SRCALPHA)
        
        # Calculate pixel coordinates from grid position
        x = col * size
        y = row * size
        
        # Blit the 32x32 region onto the new surface
        image.blit(self.sheet, (0, 0), (x, y, size, size))
        
        if scale != 1:
            image = pygame.transform.scale(image, (size * scale, size * scale))
            
        return image

    def get_row(self, row, num_frames, size=32, scale=1):
        # Returns a list of all frames in a given row
        return [self.get_sprite(col, row, size, scale) for col in range(num_frames)]
