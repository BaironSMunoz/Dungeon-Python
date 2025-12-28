import pygame
from src.settings import *

class Clue(pygame.sprite.Sprite):
    def __init__(self, x, y, texto_pista):
        super().__init__()
        # Intentamos cargar imagen de papel, si no, un cuadrado amarillo
        try:
            self.image = pygame.image.load('assets/paper.png').convert_alpha()
            self.image = pygame.transform.scale(self.image, (32, 32))
        except:
            self.image = pygame.Surface((32, 32))
            self.image.fill((240, 230, 140)) # Khaki
            
        self.rect = self.image.get_rect()
        self.rect.center = (x + TILESIZE//2, y + TILESIZE//2)
        self.texto = texto_pista
        self.leida = False

class Terminal(pygame.sprite.Sprite):
    def __init__(self, x, y, pregunta, respuesta_correcta):
        super().__init__()
        # Imagen de computadora
        try:
            self.image = pygame.image.load('assets/pc.png').convert_alpha()
            self.image = pygame.transform.scale(self.image, (48, 48))
        except:
            self.image = pygame.Surface((48, 48))
            self.image.fill((50, 50, 100)) # Azul grisáceo
            
        self.rect = self.image.get_rect()
        self.rect.center = (x + TILESIZE//2, y + TILESIZE//2)
        
        self.pregunta = pregunta
        self.respuesta_correcta = respuesta_correcta # Lo que el usuario debe escribir
        self.input_usuario = "" # Aquí guardamos lo que escribe el usuario
        self.resuelta = False
        self.activa = False # Si el jugador la está usando

    def handle_input(self, event):
        if not self.activa: return False
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                # Verificar respuesta
                if self.input_usuario.strip() == self.respuesta_correcta:
                    self.resuelta = True
                    self.activa = False
                    print("¡Acceso Concedido!")
                    return True # Indica que se resolvió
                else:
                    self.input_usuario = "" # Borrar si falla
                    print("Acceso Denegado")
            
            elif event.key == pygame.K_BACKSPACE:
                self.input_usuario = self.input_usuario[:-1]
            
            elif event.key == pygame.K_ESCAPE:
                self.activa = False # Salir sin resolver
                
            else:
                # Añadir letras (limitamos a 20 caracteres para que quepa)
                if len(self.input_usuario) < 20:
                    self.input_usuario += event.unicode
        return False