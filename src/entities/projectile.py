import pygame
import math
from src.settings import *

class Projectile(pygame.sprite.Sprite):
    def __init__(self, x, y, target_pos, tipo="FLECHA"):
        super().__init__()
        self.tipo = tipo
        
        if self.tipo == "FLECHA":
            # --- CAMBIO: USAMOS UNA BOLA DIBUJADA (CÍRCULO) ---
            # Creamos una superficie transparente de 16x16
            self.image = pygame.Surface((16, 16), pygame.SRCALPHA)
            
            # Dibujamos un círculo amarillo brillante
            # (Superficie, Color, Centro(x,y), Radio)
            pygame.draw.circle(self.image, (255, 255, 0), (8, 8), 6) 
            pygame.draw.circle(self.image, (255, 255, 255), (8, 8), 3) # Brillo blanco centro
            
            self.rect = self.image.get_rect()
            self.rect.center = (x, y)
            
            # Matemáticas de dirección (Vectoriales)
            start_vec = pygame.math.Vector2(x, y)
            end_vec = pygame.math.Vector2(target_pos)
            direction = (end_vec - start_vec)
            
            if direction.length() > 0:
                direction = direction.normalize()
            
            self.velocity = direction * VELOCIDAD_FLECHA
            self.pos = pygame.math.Vector2(self.rect.center)
            self.creation_time = pygame.time.get_ticks()
            self.life_time = 2000 
            
        elif self.tipo == "ESPADA":
            # --- ESPADA SIGUE IGUAL (GOLPE INVISIBLE) ---
            self.image = pygame.Surface((40, 40)) 
            self.image.fill(COLOR_ESPADA)
            self.image.set_alpha(150)
            self.rect = self.image.get_rect()
            
            start_vec = pygame.math.Vector2(x, y)
            end_vec = pygame.math.Vector2(target_pos)
            direction = (end_vec - start_vec)
            if direction.length() > 0:
                direction = direction.normalize()
            
            offset = direction * 40 
            self.rect.center = (x + offset.x, y + offset.y)
            
            self.creation_time = pygame.time.get_ticks()
            self.life_time = DURACION_GOLPE

    def update(self):
        current_time = pygame.time.get_ticks()
        
        if self.tipo == "FLECHA":
            self.pos += self.velocity
            self.rect.center = self.pos
            
        if current_time - self.creation_time > self.life_time:
            self.kill()