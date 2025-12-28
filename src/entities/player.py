import pygame
import math
from src.settings import *
from src.entities.projectile import Projectile

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y, groups, walls, map_rect): 
        super().__init__()
        
        SIZE_VISUAL = 80
        SIZE_FISICO = 40
        
        # --- CARGAR IMÁGENES ---
        try:
            img_raw = pygame.image.load('assets/player.png').convert_alpha()
            self.image_base = pygame.transform.scale(img_raw, (SIZE_VISUAL, SIZE_VISUAL))
        except:
            self.image_base = pygame.Surface((SIZE_VISUAL, SIZE_VISUAL))
            self.image_base.fill(COLOR_JUGADOR)

        # Cargar Arco
        try:
            img_bow = pygame.image.load('assets/bow.png').convert_alpha()
            self.img_bow = pygame.transform.scale(img_bow, (50, 50)) 
        except:
            self.img_bow = pygame.Surface((10, 30)); self.img_bow.fill((139,69,19))

        # Cargar Espada
        try:
            img_sword = pygame.image.load('assets/sword.png').convert_alpha()
            self.img_sword = pygame.transform.scale(img_sword, (50, 50))
        except:
            self.img_sword = pygame.Surface((10, 30)); self.img_sword.fill((200,200,200))

        self.image = self.image_base.copy()
        self.rect = pygame.Rect(0, 0, SIZE_FISICO, SIZE_FISICO)
        self.rect.center = (x + TILESIZE//2, y + TILESIZE//2)
        
        self.groups = groups
        self.walls = walls
        self.map_rect = map_rect 
        
        self.velocidad = VELOCIDAD_JUGADOR
        self.salud = SALUD_MAXIMA 
        self.monedas = 0
        self.municion = MUNICION_INICIAL
        
        self.vx = 0
        self.vy = 0
        
        self.arma_actual = 'ESPADA' 
        self.ultimo_ataque = 0
        
        self.ultimo_golpe = 0
        self.tiempo_invencible = 1000 
        
        self.escudo_activo = False
        self.ultimo_uso_escudo = -COOLDOWN_ESCUDO
        
        # Inventario de Pistas
        self.inventario = []

    def recibir_daño(self, cantidad):
        if self.escudo_activo: return False
        ahora = pygame.time.get_ticks()
        if ahora - self.ultimo_golpe > self.tiempo_invencible:
            self.salud -= cantidad
            self.ultimo_golpe = ahora
            return True 
        return False 

    def get_input(self, offset_camara, teclas):
        self.vx = 0
        self.vy = 0
        keys = pygame.key.get_pressed()
        
        # MOVIMIENTO (Usando teclas configurables O flechas por defecto)
        if keys[teclas['IZQUIERDA']] or keys[pygame.K_LEFT]: 
            self.vx = -self.velocidad
        elif keys[teclas['DERECHA']] or keys[pygame.K_RIGHT]: 
            self.vx = self.velocidad
        
        if keys[teclas['ARRIBA']] or keys[pygame.K_UP]: 
            self.vy = -self.velocidad
        elif keys[teclas['ABAJO']] or keys[pygame.K_DOWN]: 
            self.vy = self.velocidad
        
        # ESCUDO
        if keys[teclas['ESCUDO']]:
            ahora = pygame.time.get_ticks()
            if not self.escudo_activo and ahora - self.ultimo_uso_escudo > COOLDOWN_ESCUDO:
                self.escudo_activo = True
                self.ultimo_uso_escudo = ahora

        # CAMBIO DE ARMA (Teclas 1 y 2 fijas)
        if keys[pygame.K_1]: self.arma_actual = 'ESPADA'
        if keys[pygame.K_2]: self.arma_actual = 'ARCO'

        mouse_buttons = pygame.mouse.get_pressed()
        mouse_pos_screen = pygame.mouse.get_pos()
        mouse_pos_world = (mouse_pos_screen[0] + offset_camara.x, 
                           mouse_pos_screen[1] + offset_camara.y)

        # ATAQUE (Clics del mouse o tecla configurada)
        if self.arma_actual == 'ARCO':
            if mouse_buttons[2]: # Clic Derecho para apuntar
                if mouse_buttons[0] or keys[teclas['ATACAR']]: 
                    self.atacar(mouse_pos_world)
        elif self.arma_actual == 'ESPADA':
            if mouse_buttons[0] or keys[teclas['ATACAR']]:
                self.atacar(mouse_pos_world)

    def atacar(self, target_pos):
        ahora = pygame.time.get_ticks()
        if self.arma_actual == 'ARCO':
            if self.municion > 0 and ahora - self.ultimo_ataque > COOLDOWN_ARCO:
                self.municion -= 1
                self.ultimo_ataque = ahora
                # La flecha sale desde el centro del jugador
                flecha = Projectile(self.rect.centerx, self.rect.centery, target_pos, "FLECHA")
                self.groups[0].add(flecha)
                self.groups[1].add(flecha)

        elif self.arma_actual == 'ESPADA':
            if ahora - self.ultimo_ataque > COOLDOWN_ESPADA:
                self.ultimo_ataque = ahora
                tajo = Projectile(self.rect.centerx, self.rect.centery, target_pos, "ESPADA")
                self.groups[0].add(tajo)
                self.groups[1].add(tajo)

    def weapon_switch_scroll(self, y):
        if y > 0: self.arma_actual = 'ARCO'
        else: self.arma_actual = 'ESPADA'

    def move(self):
        self.rect.x += self.vx
        hits = pygame.sprite.spritecollide(self, self.walls, False)
        for pared in hits:
            if self.vx > 0: self.rect.right = pared.rect.left
            elif self.vx < 0: self.rect.left = pared.rect.right
        self.rect.y += self.vy
        hits = pygame.sprite.spritecollide(self, self.walls, False)
        for pared in hits:
            if self.vy > 0: self.rect.bottom = pared.rect.top
            elif self.vy < 0: self.rect.top = pared.rect.bottom

    def constrain_screen(self):
        if self.rect.left < 0: self.rect.left = 0
        if self.rect.right > self.map_rect.width: self.rect.right = self.map_rect.width
        if self.rect.top < 0: self.rect.top = 0
        if self.rect.bottom > self.map_rect.height: self.rect.bottom = self.map_rect.height
                
    def update(self, offset_camara, teclas):
        # Pasamos 'teclas' al input
        self.get_input(offset_camara, teclas)
        self.move()
        self.constrain_screen()
        
        ahora = pygame.time.get_ticks()
        
        # 1. Base del jugador
        self.image = self.image_base.copy()
        
        # 2. Calcular ángulo y Voltear Personaje
        mouse_pos = pygame.mouse.get_pos()
        player_screen_x = self.rect.centerx - offset_camara.x
        player_screen_y = self.rect.centery - offset_camara.y
        
        dx = mouse_pos[0] - player_screen_x
        dy = mouse_pos[1] - player_screen_y
        
        # Flip horizontal si mira a la izquierda
        if dx < 0:
            self.image = pygame.transform.flip(self.image, True, False)

        # 3. Dibujar Arma Rotada (Orbital)
        angle = math.degrees(math.atan2(-dy, dx))
        
        # Seleccionar arma
        img_arma = self.img_bow if self.arma_actual == 'ARCO' else self.img_sword
        
        # Si estamos mirando a la izquierda, volteamos verticalmente el arma
        # para que no quede "cabeza abajo"
        if abs(angle) > 90:
            img_arma = pygame.transform.flip(img_arma, False, True)

        # Rotar la imagen
        rotated_arma = pygame.transform.rotate(img_arma, angle) 
        
        # Posición orbital: El arma flota a 30px del centro
        vec = pygame.math.Vector2(dx, dy)
        if vec.length() > 0:
            vec = vec.normalize()
        offset_arma = vec * 30
        
        arma_center_x = (self.image.get_width() // 2) + offset_arma.x
        arma_center_y = (self.image.get_height() // 2) + offset_arma.y
        
        rect_arma = rotated_arma.get_rect(center=(int(arma_center_x), int(arma_center_y)))
        self.image.blit(rotated_arma, rect_arma.topleft)

        # 4. Efectos extra (Escudo y Daño)
        if self.escudo_activo:
            center = (self.image.get_width()//2, self.image.get_height()//2)
            pygame.draw.circle(self.image, COLOR_ESCUDO, center, 35, 3) 
            if ahora - self.ultimo_uso_escudo > DURACION_ESCUDO:
                self.escudo_activo = False

        if ahora - self.ultimo_golpe < self.tiempo_invencible:
            if (ahora // 100) % 2 == 0: self.image.set_alpha(128)
            else: self.image.set_alpha(255)
        else:
            self.image.set_alpha(255)