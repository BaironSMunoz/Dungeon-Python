import pygame
from src.settings import *

class Wall(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        
        try:
            # Intentamos cargar textura de pared
            img_raw = pygame.image.load('assets/wall.png').convert()
            self.image = pygame.transform.scale(img_raw, (TILESIZE, TILESIZE))
        except (FileNotFoundError, pygame.error):
            # Fallback: Cuadrado gris con borde
            self.image = pygame.Surface((TILESIZE, TILESIZE))
            self.image.fill(COLOR_PARED)
            pygame.draw.rect(self.image, (50, 50, 50), (0, 0, TILESIZE, TILESIZE), 2)

        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)