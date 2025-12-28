import pygame
from src.settings import *

class Heart(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        # Intentamos cargar corazón, si no, un cuadrado rojo pequeño
        try:
            self.image = pygame.image.load('assets/heart.png').convert_alpha()
            self.image = pygame.transform.scale(self.image, (32, 32))
        except:
            self.image = pygame.Surface((20, 20))
            self.image.fill((255, 0, 0)) # Rojo
            
        self.rect = self.image.get_rect()
        self.rect.center = (x + TILESIZE//2, y + TILESIZE//2)