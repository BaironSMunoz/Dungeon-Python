import pygame
import random
import math 
from src.settings import *
from src.entities.projectile import Projectile

class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, player, walls):
        super().__init__()
        
        # ... (Todo el código de carga de imagen e init sigue IGUAL hasta self.hp) ...
        SIZE_VISUAL = 80   
        SIZE_FISICO = 40   
        try:
            img_raw = pygame.image.load('assets/enemy.png').convert_alpha()
            self.image = pygame.transform.scale(img_raw, (SIZE_VISUAL, SIZE_VISUAL))
        except:
            self.image = pygame.Surface((SIZE_VISUAL, SIZE_VISUAL)); self.image.fill(COLOR_ENEMIGO)
            
        self.rect = pygame.Rect(0, 0, SIZE_FISICO, SIZE_FISICO)
        self.rect.center = (x + TILESIZE//2, y + TILESIZE//2)
        
        self.player = player
        self.walls = walls 
        self.velocidad_base = VELOCIDAD_ENEMIGO
        self.velocidad_patrulla = 1
        self.velocidad_retorno = 1.5
        self.rango_vision = 450 
        self.home_pos = pygame.math.Vector2(x + TILESIZE//2, y + TILESIZE//2)
        self.hp = VIDA_ENEMIGO 
        
        self.rango_patrulla = 150 
        self.axis_patrulla = random.choice(['x', 'y'])
        self.dir_patrulla = random.choice([-1, 1])     
        
        self.vx = 0
        self.vy = 0

        # --- NUEVO: INVENCIBILIDAD ---
        self.ultimo_golpe = 0
        self.tiempo_invencible = 400 # 0.4 segundos de inmunidad tras un golpe

    def recibir_daño(self, cantidad):
        """Retorna True si el daño entró, False si estaba invencible"""
        ahora = pygame.time.get_ticks()
        if ahora - self.ultimo_golpe > self.tiempo_invencible:
            self.hp -= cantidad
            self.ultimo_golpe = ahora
            return True
        return False

    # ... (El resto de métodos can_see_player, move_towards, update siguen IGUAL) ...
    def can_see_player(self):
        # ... (código existente) ...
        if not self.player: return False
        vec_enemigo = pygame.math.Vector2(self.rect.center)
        vec_jugador = pygame.math.Vector2(self.player.rect.center)
        if vec_enemigo.distance_to(vec_jugador) > self.rango_vision: return False
        linea_vision = (self.rect.center, self.player.rect.center)
        for pared in self.walls:
            if pared.rect.clipline(linea_vision): return False 
        return True

    def move_towards(self, target_pos, velocidad):
        # ... (código existente) ...
        if self.rect.centerx < target_pos[0] - 5: self.vx = velocidad
        elif self.rect.centerx > target_pos[0] + 5: self.vx = -velocidad
        if self.rect.centery < target_pos[1] - 5: self.vy = velocidad
        elif self.rect.centery > target_pos[1] + 5: self.vy = -velocidad

    def behaviour_patrol(self):
        # ... (código existente) ...
        target = 0; current = 0; home = 0
        if self.axis_patrulla == 'x':
            current = self.rect.centerx; home = self.home_pos.x
            self.vx = self.velocidad_patrulla * self.dir_patrulla
            self.vy = 0
        else:
            current = self.rect.centery; home = self.home_pos.y
            self.vx = 0; self.vy = self.velocidad_patrulla * self.dir_patrulla
        distancia = abs(current - home)
        if distancia > self.rango_patrulla:
            if current > home: self.dir_patrulla = -1
            else: self.dir_patrulla = 1

    def update(self):
        # ... (código existente) ...
        self.vx = 0; self.vy = 0
        dist_home = pygame.math.Vector2(self.rect.center).distance_to(self.home_pos)
        if self.can_see_player(): self.move_towards(self.player.rect.center, self.velocidad_base)
        elif dist_home > self.rango_patrulla + 50: self.move_towards(self.home_pos, self.velocidad_retorno)
        else: self.behaviour_patrol()

        self.rect.x += self.vx
        hits_x = pygame.sprite.spritecollide(self, self.walls, False)
        if hits_x:
            self.dir_patrulla *= -1 
            for pared in hits_x:
                if self.vx > 0: self.rect.right = pared.rect.left
                elif self.vx < 0: self.rect.left = pared.rect.right
        self.rect.y += self.vy
        hits_y = pygame.sprite.spritecollide(self, self.walls, False)
        if hits_y:
            self.dir_patrulla *= -1
            for pared in hits_y:
                if self.vy > 0: self.rect.bottom = pared.rect.top
                elif self.vy < 0: self.rect.top = pared.rect.bottom

class Boss(Enemy):
    # Boss hereda recibir_daño de Enemy, así que ya tiene invencibilidad
    def __init__(self, x, y, player, walls, bullet_group):
        pygame.sprite.Sprite.__init__(self)
        SIZE_VISUAL = 228
        SIZE_FISICO = 50  
        try:
            img_raw = pygame.image.load('assets/boss.png').convert_alpha()
            self.image = pygame.transform.scale(img_raw, (SIZE_VISUAL, SIZE_VISUAL))
        except:
            self.image = pygame.Surface((SIZE_VISUAL, SIZE_VISUAL)); self.image.fill(COLOR_BOSS)
            
        self.rect = pygame.Rect(0, 0, SIZE_FISICO, SIZE_FISICO)
        self.rect.center = (x + TILESIZE//2, y + TILESIZE//2)
        
        self.player = player; self.walls = walls; self.bullet_group = bullet_group 
        self.velocidad_base = 1.5; self.velocidad_patrulla = 0.5; self.velocidad_retorno = 1.0  
        self.rango_vision = 700; self.hp = VIDA_BOSS
        self.home_pos = pygame.math.Vector2(x + TILESIZE//2, y + TILESIZE//2)
        
        self.rango_patrulla = 100; self.axis_patrulla = random.choice(['x', 'y']); self.dir_patrulla = 1
        self.vx = 0; self.vy = 0
        
        # Init invencibilidad (Manual por si acaso, aunque hereda)
        self.ultimo_golpe = 0
        self.tiempo_invencible = 400

        self.ultimo_disparo = 0
        self.cooldown_disparo = 2000 

    def shoot_at_player(self):
        ahora = pygame.time.get_ticks()
        if ahora - self.ultimo_disparo > self.cooldown_disparo:
            self.ultimo_disparo = ahora
            vec = pygame.math.Vector2(self.player.rect.center) - pygame.math.Vector2(self.rect.center)
            if vec.length() > 0:
                vec = vec.normalize() 
                direction_tuple = (vec.x, vec.y)
                bala = Projectile(self.rect.centerx, self.rect.centery, direction_tuple)
                bala.image.fill(COLOR_BALA_BOSS) 
                self.bullet_group.add(bala)

    def update(self):
        super().update()
        if self.can_see_player(): self.shoot_at_player()