import pygame
from src.settings import *

class Chest(pygame.sprite.Sprite):
    def __init__(self, x, y, valor):
        super().__init__()
        self.valor = valor
        self.abierto = False
        
        # Cargar las dos imágenes (cerrado y abierto)
        try:
            img_closed = pygame.image.load('assets/chest_closed.png').convert_alpha()
            self.image_closed = pygame.transform.scale(img_closed, (TILESIZE, TILESIZE))
            
            img_open = pygame.image.load('assets/chest_open.png').convert_alpha()
            self.image_open = pygame.transform.scale(img_open, (TILESIZE, TILESIZE))
            
            self.image = self.image_closed # Empieza cerrado
            
        except (FileNotFoundError, pygame.error):
            # Respaldo si faltan imágenes: cuadrado marrón
            self.image = pygame.Surface((TILESIZE, TILESIZE))
            self.image.fill((139, 69, 19)) # Marrón
            self.image_closed = self.image
            self.image_open = self.image

        self.rect = self.image.get_rect()
        self.rect.topleft = (x, y)

    def open(self):
        """Intenta abrir el cofre. Devuelve el valor si se abre ahora, o 0 si ya estaba abierto."""
        if not self.abierto:
            self.abierto = True
            self.image = self.image_open # CAMBIA LA IMAGEN A ABIERTO
            print(f"Cofre abierto! +{self.valor} monedas")
            return self.valor
        return 0