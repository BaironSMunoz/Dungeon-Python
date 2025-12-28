import pygame
from src.settings import *

class Book(pygame.sprite.Sprite):
    def __init__(self, x, y, tema, pregunta, respuesta_correcta):
        super().__init__()
        self.tema = tema
        self.pregunta = pregunta
        self.respuesta_correcta = respuesta_correcta
        self.resuelta = False
        
        try:
            img_raw = pygame.image.load('assets/book.png').convert_alpha()
            # Lo hacemos un poco más pequeño que el tile
            self.image = pygame.transform.scale(img_raw, (48, 48))
        except (FileNotFoundError, pygame.error):
            # Respaldo: cuadrado azul
            self.image = pygame.Surface((48, 48))
            self.image.fill((0, 0, 255))

        self.rect = self.image.get_rect()
        self.rect.center = (x + TILESIZE//2, y + TILESIZE//2)