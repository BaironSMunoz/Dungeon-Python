import pygame
import sys
import random
import math
from src.settings import *
from src.entities.player import Player
from src.entities.enemy import Enemy, Boss
from src.entities.chest import Chest
from src.entities.wall import Wall
from src.entities.items import Heart
from src.entities.interactive import Clue, Terminal 
from src.maps import MAPA_NIVEL_1
from src.save_manager import guardar_partida, cargar_partida

class CameraGroup(pygame.sprite.Group):
    def __init__(self, map_width, map_height):
        super().__init__()
        self.display_surface = pygame.display.get_surface()
        self.half_w = self.display_surface.get_size()[0] // 2
        self.half_h = self.display_surface.get_size()[1] // 2
        self.offset = pygame.math.Vector2()
        self.map_width = map_width
        self.map_height = map_height

        try:
            self.floor_surf = pygame.image.load('assets/floor.png').convert()
            self.floor_surf = pygame.transform.scale(self.floor_surf, (TILESIZE, TILESIZE))
            self.has_floor_image = True
        except (FileNotFoundError, pygame.error):
            self.has_floor_image = False

    def custom_draw(self, player):
        self.offset.x = player.rect.centerx - self.half_w
        self.offset.y = player.rect.centery - self.half_h

        if self.offset.x < 0: self.offset.x = 0
        if self.offset.x > self.map_width - ANCHO: self.offset.x = self.map_width - ANCHO
        if self.offset.y < 0: self.offset.y = 0
        if self.offset.y > self.map_height - ALTO: self.offset.y = self.map_height - ALTO

        if self.has_floor_image:
            start_col = int(self.offset.x // TILESIZE)
            start_row = int(self.offset.y // TILESIZE)
            cols_visible = int(ANCHO // TILESIZE) + 2
            rows_visible = int(ALTO // TILESIZE) + 2
            for col in range(start_col, start_col + cols_visible):
                for row in range(start_row, start_row + rows_visible):
                    pos_x = col * TILESIZE - self.offset.x
                    pos_y = row * TILESIZE - self.offset.y
                    self.display_surface.blit(self.floor_surf, (pos_x, pos_y))
        else:
            self.display_surface.fill(GRIS_SUELO)

        for sprite in sorted(self.sprites(), key=lambda s: s.rect.centery):
            offset_pos = sprite.rect.topleft - self.offset
            img_x = offset_pos.x - (sprite.image.get_width() - sprite.rect.width) // 2
            img_y = offset_pos.y - (sprite.image.get_height() - sprite.rect.height) // 2
            self.display_surface.blit(sprite.image, (img_x, img_y))
            
            if MODO_DEBUG:
                pygame.draw.rect(self.display_surface, (255, 0, 0), (offset_pos.x, offset_pos.y, sprite.rect.width, sprite.rect.height), 1)

            if isinstance(sprite, Boss):
                ratio = sprite.hp / VIDA_BOSS
                bar_x = img_x + (sprite.image.get_width() // 2) - 60
                bar_y = img_y + 20
                rect_bar_bg = pygame.Rect(bar_x, bar_y, 120, 10)
                pygame.draw.rect(self.display_surface, (255, 0, 0), rect_bar_bg)
                rect_bar_fg = pygame.Rect(bar_x, bar_y, 120 * ratio, 10)
                pygame.draw.rect(self.display_surface, (0, 255, 0), rect_bar_fg)

class Game:
    def __init__(self):
        pygame.init()
        self.pantalla = pygame.display.set_mode((ANCHO, ALTO), pygame.SCALED | pygame.RESIZABLE)
        pygame.display.set_caption("Ingeniería Quest: Hacker Mode")
        self.reloj = pygame.time.Clock()
        
        self.font = pygame.font.SysFont("Consolas", 16)
        self.font_terminal = pygame.font.SysFont("Consolas", 20) 
        self.font_big = pygame.font.SysFont("Consolas", 30) 
        
        self.estado = 'EXPLORANDO' 
        self.creditos = 0
        # Agregamos "Controles" al menú
        self.menu_opciones = ["Reanudar", "Inventario (I)", "Controles", "Guardar", "Salir"]
        self.menu_seleccion = 0 
        
        self.inventario_scroll = 0
        self.pista_actual_texto = ""
        self.prompt_interaccion = ""

        # --- SISTEMA DE CONTROLES ---
        self.teclas = TECLAS_DEFAULT.copy() # Copia para poder modificar
        self.accion_a_cambiar = None # Para saber qué tecla estamos cambiando

        self.load_level()
        datos = cargar_partida()
        if datos:
            self.jugador.salud = datos.get('salud', SALUD_MAXIMA)
            self.jugador.monedas = datos.get('monedas', 0)
            self.creditos = datos.get('puntos', 0)
            self.jugador.municion = datos.get('municion', MUNICION_INICIAL)
            self.jugador.inventario = datos.get('inventario', [])

    def get_random_floor(self, map_data):
        valid_spots = []
        for r in range(len(map_data)):
            for c in range(len(map_data[0])):
                if map_data[r][c] == '.':
                    valid_spots.append((c * TILESIZE, r * TILESIZE))
        if not valid_spots: return (100, 100)
        return random.choice(valid_spots)

    def generate_room_content(self, x_tiles, y_tiles, w_tiles, h_tiles, num_enemies):
        min_x = x_tiles + 1; max_x = x_tiles + w_tiles - 2
        if max_x < min_x: max_x = min_x
        min_y = y_tiles + 1; max_y = y_tiles + h_tiles - 2
        if max_y < min_y: max_y = min_y

        for _ in range(num_enemies):
            for _ in range(20): 
                ex = random.randint(min_x, max_x) * TILESIZE
                ey = random.randint(min_y, max_y) * TILESIZE
                dummy = pygame.Rect(ex, ey, 32, 32)
                
                if not any(dummy.colliderect(w.rect) for w in self.walls):
                    dist_jugador = pygame.math.Vector2(ex, ey).distance_to(self.jugador.rect.center)
                    cerca_de_terminal = False
                    for term in self.terminals:
                        if pygame.math.Vector2(ex, ey).distance_to(term.rect.center) < 500:
                            cerca_de_terminal = True
                            break
                    
                    if dist_jugador >= 500 and not cerca_de_terminal:
                        enemigo = Enemy(ex, ey, self.jugador, self.walls)
                        self.all_sprites.add(enemigo); self.enemies.add(enemigo)
                        enemigo.player = self.jugador
                        break
        
        if num_enemies > 0 and random.random() < 0.5:
             for _ in range(10):
                hx = random.randint(min_x, max_x) * TILESIZE
                hy = random.randint(min_y, max_y) * TILESIZE
                dummy = pygame.Rect(hx, hy, 20, 20)
                if not any(dummy.colliderect(w.rect) for w in self.walls):
                    corazon = Heart(hx, hy)
                    self.all_sprites.add(corazon); self.items.add(corazon)
                    break

        cofres_config = [200] if num_enemies > 0 else []
        for valor in cofres_config:
            for _ in range(10):
                cx = random.randint(min_x, max_x) * TILESIZE
                cy = random.randint(min_y, max_y) * TILESIZE
                dummy = pygame.Rect(cx, cy, 32, 32)
                if not any(dummy.colliderect(w.rect) for w in self.walls):
                    cofre = Chest(cx, cy, valor)
                    self.all_sprites.add(cofre); self.chests.add(cofre)
                    break

    def load_level(self):
        mapa_data = MAPA_NIVEL_1
        self.map_width = len(mapa_data[0]) * TILESIZE
        self.map_height = len(mapa_data) * TILESIZE
        
        self.all_sprites = CameraGroup(self.map_width, self.map_height)
        self.enemies = pygame.sprite.Group()
        self.player_bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.walls = pygame.sprite.Group()
        self.chests = pygame.sprite.Group()
        self.items = pygame.sprite.Group()
        self.terminals = pygame.sprite.Group()
        self.clues = pygame.sprite.Group()

        map_rect = pygame.Rect(0, 0, self.map_width, self.map_height)

        for row_index, row in enumerate(mapa_data):
            for col_index, char in enumerate(row):
                x = col_index * TILESIZE
                y = row_index * TILESIZE
                if char == '#':
                    wall = Wall(x, y)
                    self.all_sprites.add(wall); self.walls.add(wall)
                elif char == 'P':
                    self.jugador = Player(x, y, (self.all_sprites, self.player_bullets), self.walls, map_rect)
                    self.all_sprites.add(self.jugador)

        misiones_data = [
            {
                "term_tile": (2, 4), 
                "boss_offset": (2, 0),
                "preg": "TERMINAL 1:\nImprime 'Hola' en Python:", 
                "resp": "print('Hola')",
                "pista_txt": "PISTA 1:\nUsa print() y comillas."
            },
            {
                "term_tile": (20, 1), 
                "boss_offset": (0, 2),
                "preg": "TERMINAL 2:\nCalcula el resto de 10 / 3:", 
                "resp": "10%3",
                "pista_txt": "PISTA 2:\nEl operador de módulo es %."
            },
            {
                "term_tile": (50, 14), 
                "boss_offset": (-2, 0),
                "preg": "TERMINAL 3:\nLista L=[5,8,2].\n¿Cómo obtienes el 8?", 
                "resp": "L[1]",
                "pista_txt": "PISTA 3:\nLos índices empiezan en 0."
            },
            {
                "term_tile": (10, 18), 
                "boss_offset": (3, 0),
                "preg": "TERMINAL 4:\nTrue y False es:", 
                "resp": "False",
                "pista_txt": "PISTA 4:\nEn lógica 'AND' todo debe ser verdad."
            }
        ]

        pistas_posibles_lejos = [] 

        for m in misiones_data:
            tx = m["term_tile"][0] * TILESIZE
            ty = m["term_tile"][1] * TILESIZE
            term = Terminal(tx, ty, m["preg"], m["resp"])
            self.all_sprites.add(term); self.terminals.add(term)
            
            bx = tx + (m["boss_offset"][0] * TILESIZE)
            by = ty + (m["boss_offset"][1] * TILESIZE)
            
            boss = Boss(bx, by, self.jugador, self.walls, self.enemy_bullets)
            boss.home_pos = pygame.math.Vector2(tx, ty) 
            self.all_sprites.add(boss); self.enemies.add(boss)
            pistas_posibles_lejos.append(m["pista_txt"])

        for txt in pistas_posibles_lejos:
            cx, cy = self.get_random_floor(mapa_data)
            pista = Clue(cx, cy, txt)
            self.all_sprites.add(pista); self.clues.add(pista)

        salas_config = [
            (19, 1, 15, 2, 0), (1, 4, 5, 3, 0), (46, 4, 8, 3, 0), 
            (46, 14, 8, 3, 0), (1, 10, 10, 4, 2), (20, 8, 10, 7, 3), 
            (1, 17, 16, 3, 3), (1, 1, 15, 2, 1)   
        ]
        for config in salas_config:
            self.generate_room_content(*config)

        self.puertas_resueltas = 0

    def draw_ui(self):
        rect_fondo = pygame.Rect(10, 10, ANCHO_BARRA_VIDA, ALTO_BARRA_VIDA)
        pygame.draw.rect(self.pantalla, COLOR_VIDA_VACIA, rect_fondo)
        ratio = self.jugador.salud / SALUD_MAXIMA; ratio = max(0, ratio)
        rect_vida = pygame.Rect(10, 10, ANCHO_BARRA_VIDA * ratio, ALTO_BARRA_VIDA)
        pygame.draw.rect(self.pantalla, COLOR_VIDA_LLENA, rect_vida)
        pygame.draw.rect(self.pantalla, BLANCO, rect_fondo, 2)
        
        txt_score = self.font.render(f"Ptos: {self.creditos}", True, BLANCO)
        self.pantalla.blit(txt_score, (10, 30))
        txt_coins = self.font.render(f"Oro: {self.jugador.monedas}", True, COLOR_MONEDA)
        self.pantalla.blit(txt_coins, (10, 50))
        txt_ammo = self.font.render(f"Balas: {self.jugador.municion}", True, COLOR_BALA)
        self.pantalla.blit(txt_ammo, (10, 70))
        
        # Mostrar la tecla configurada para inventario
        key_name = pygame.key.name(self.teclas['INVENTARIO']).upper()
        txt_inv = self.font.render(f"INV: [{key_name}]", True, (200, 200, 0))
        self.pantalla.blit(txt_inv, (ANCHO - 100, 10))

    def draw_terminal_screen(self, terminal):
        overlay = pygame.Surface((600, 400))
        overlay.fill(COLOR_TERMINAL_BG)
        rect_overlay = overlay.get_rect(center=(ANCHO//2, ALTO//2))
        self.pantalla.blit(overlay, rect_overlay)
        pygame.draw.rect(self.pantalla, COLOR_TERMINAL_TEXT, rect_overlay, 3)

        for i, linea in enumerate(terminal.pregunta.split('\n')):
             self.pantalla.blit(self.font_terminal.render(linea, True, COLOR_TERMINAL_TEXT), (rect_overlay.x + 20, rect_overlay.y + 40 + i*25))

        txt_input = self.font_terminal.render(f"$ {terminal.input_usuario}_", True, BLANCO)
        self.pantalla.blit(txt_input, (rect_overlay.x + 20, rect_overlay.y + 150))
        txt_help = self.font.render("[ENTER] Ejecutar  [ESC] Salir", True, (100, 200, 100))
        self.pantalla.blit(txt_help, (rect_overlay.x + 20, rect_overlay.bottom - 40))

    def draw_clue_screen(self, texto):
        overlay = pygame.Surface((500, 300))
        overlay.fill(COLOR_PISTA_BG)
        rect_overlay = overlay.get_rect(center=(ANCHO//2, ALTO//2))
        self.pantalla.blit(overlay, rect_overlay)
        pygame.draw.rect(self.pantalla, (0,0,0), rect_overlay, 2)
        
        self.pantalla.blit(self.font.render("¡PISTA ENCONTRADA!", True, (0,0,0)), (rect_overlay.x + 20, rect_overlay.y + 20))

        lineas = texto.split('\n')
        for i, linea in enumerate(lineas):
            txt = self.font_terminal.render(linea, True, COLOR_PISTA_TEXT)
            rect_txt = txt.get_rect(center=(rect_overlay.centerx, rect_overlay.y + 80 + i*30))
            self.pantalla.blit(txt, rect_txt)
        
        txt_close = self.font.render("[ESPACIO] Guardar y Cerrar", True, (50, 50, 50))
        self.pantalla.blit(txt_close, (rect_overlay.centerx - 100, rect_overlay.bottom - 30))

    def draw_inventory(self):
        overlay = pygame.Surface((ANCHO - 100, ALTO - 100))
        overlay.fill((20, 20, 30))
        rect_overlay = overlay.get_rect(center=(ANCHO//2, ALTO//2))
        self.pantalla.blit(overlay, rect_overlay)
        pygame.draw.rect(self.pantalla, BLANCO, rect_overlay, 3)

        titulo = self.font_big.render("INVENTARIO DE PISTAS", True, BLANCO)
        self.pantalla.blit(titulo, (rect_overlay.x + 20, rect_overlay.y + 20))

        area_texto = pygame.Rect(rect_overlay.x + 20, rect_overlay.y + 70, rect_overlay.width - 40, rect_overlay.height - 120)
        self.pantalla.set_clip(area_texto)

        if not self.jugador.inventario:
            txt = self.font.render("No tienes pistas todavía...", True, (100, 100, 100))
            self.pantalla.blit(txt, (area_texto.x, area_texto.y))
        else:
            y_actual = area_texto.y - self.inventario_scroll
            for i, pista_texto in enumerate(self.jugador.inventario):
                header = self.font.render(f"--- PISTA {i+1} ---", True, (255, 255, 0))
                self.pantalla.blit(header, (area_texto.x, y_actual))
                y_actual += 25
                lineas = pista_texto.split('\n')
                for linea in lineas:
                    txt_linea = self.font.render(linea, True, (220, 220, 220))
                    self.pantalla.blit(txt_linea, (area_texto.x + 20, y_actual))
                    y_actual += 20
                y_actual += 20 

        self.pantalla.set_clip(None)
        
        # Mostrar teclas dinámicas en el mensaje
        key_inv = pygame.key.name(self.teclas['INVENTARIO']).upper()
        key_esc = pygame.key.name(self.teclas['PAUSA']).upper()
        
        txt_info = self.font.render(f"[Scroll] Bajar - [{key_inv}] o [{key_esc}] Cerrar", True, BLANCO)
        self.pantalla.blit(txt_info, (rect_overlay.right - 350, rect_overlay.bottom - 30))

    def draw_menu(self):
        overlay = pygame.Surface((ANCHO, ALTO))
        overlay.fill((0, 0, 0))
        overlay.set_alpha(200) 
        self.pantalla.blit(overlay, (0,0))
        
        titulo = self.font_big.render("PAUSA", True, (0, 255, 255))
        rect_titulo = titulo.get_rect(center=(ANCHO//2, 50))
        self.pantalla.blit(titulo, rect_titulo)
        
        for i, opcion in enumerate(self.menu_opciones):
            color = (255, 255, 0) if i == self.menu_seleccion else (255, 255, 255)
            texto = self.font_big.render(opcion, True, color)
            rect_texto = texto.get_rect(center=(ANCHO//2, 120 + i * 50))
            self.pantalla.blit(texto, rect_texto)
            if i == self.menu_seleccion:
                self.pantalla.blit(self.font_big.render(">", True, (255, 255, 0)), (rect_texto.left - 30, rect_texto.y))

    # --- PANTALLA DE CONFIGURACIÓN DE CONTROLES ---
    def draw_controls_menu(self):
        overlay = pygame.Surface((ANCHO, ALTO))
        overlay.fill((10, 10, 20)) # Fondo oscuro azulado
        self.pantalla.blit(overlay, (0,0))
        
        titulo = self.font_big.render("CONFIGURACIÓN DE CONTROLES", True, (0, 255, 255))
        self.pantalla.blit(titulo, (ANCHO//2 - titulo.get_width()//2, 30))
        
        y_off = 100
        x_col1 = 200
        x_col2 = 500
        
        # Lista de acciones disponibles para cambiar
        acciones_ordenadas = ['ARRIBA', 'ABAJO', 'IZQUIERDA', 'DERECHA', 'ESCUDO', 'INTERACTUAR', 'INVENTARIO']
        
        for i, accion in enumerate(acciones_ordenadas):
            color = BLANCO
            # Si estamos esperando que el usuario presione una tecla para ESTA acción
            if self.accion_a_cambiar == accion:
                texto_tecla = "PRESIONA UNA TECLA..."
                color = (255, 0, 0) # Rojo parpadeante
            else:
                code = self.teclas[accion]
                texto_tecla = pygame.key.name(code).upper()
            
            # Dibujar Acción
            txt_accion = self.font_terminal.render(accion, True, color)
            self.pantalla.blit(txt_accion, (x_col1, y_off))
            
            # Dibujar Tecla (Botón simulado)
            rect_boton = pygame.Rect(x_col2, y_off, 200, 30)
            pygame.draw.rect(self.pantalla, (50, 50, 50), rect_boton)
            pygame.draw.rect(self.pantalla, BLANCO, rect_boton, 2)
            
            txt_tecla = self.font_terminal.render(texto_tecla, True, color)
            rect_txt = txt_tecla.get_rect(center=rect_boton.center)
            self.pantalla.blit(txt_tecla, rect_txt)
            
            # Detectar clic para cambiar
            mouse_pos = pygame.mouse.get_pos()
            if self.estado == 'CONTROLES' and pygame.mouse.get_pressed()[0]:
                if rect_boton.collidepoint(mouse_pos) and self.accion_a_cambiar is None:
                    self.accion_a_cambiar = accion # Entrar en modo "esperando tecla"
                    pygame.time.delay(200) # Evitar rebotes
            
            y_off += 40

        # Instrucción para salir
        txt_salir = self.font.render("Presiona [ESC] para Volver", True, (150, 150, 150))
        self.pantalla.blit(txt_salir, (ANCHO//2 - txt_salir.get_width()//2, ALTO - 50))

    def run(self):
        obj_interactivo = None 

        while True:
            interactuar = False 
            
            events = pygame.event.get()
            for event in events:
                if event.type == pygame.QUIT: pygame.quit(); sys.exit()
                
                # --- LÓGICA DE REBINDING (CAMBIO DE TECLA) ---
                if self.estado == 'CONTROLES' and self.accion_a_cambiar is not None:
                    if event.type == pygame.KEYDOWN:
                        if event.key != pygame.K_ESCAPE: # No dejar bindear ESC
                            self.teclas[self.accion_a_cambiar] = event.key
                        self.accion_a_cambiar = None # Salir del modo espera
                    continue # No procesar más inputs si estamos cambiando tecla

                # --- SCROLL MOUSE ---
                if event.type == pygame.MOUSEWHEEL:
                    if self.estado == 'EXPLORANDO':
                        self.jugador.weapon_switch_scroll(event.y)
                    elif self.estado == 'INVENTARIO':
                        self.inventario_scroll -= event.y * 30
                        if self.inventario_scroll < 0: self.inventario_scroll = 0

                # --- TECLADO GENERAL ---
                if event.type == pygame.KEYDOWN:
                    # SALIR DE CONTROLES
                    if self.estado == 'CONTROLES' and event.key == pygame.K_ESCAPE:
                        self.estado = 'PAUSA'

                    elif event.key == pygame.K_ESCAPE:
                        if self.estado == 'TERMINAL': self.estado = 'EXPLORANDO'
                        elif self.estado == 'LEYENDO_PISTA': self.estado = 'EXPLORANDO'
                        elif self.estado == 'INVENTARIO': self.estado = 'EXPLORANDO'
                        elif self.estado == 'EXPLORANDO': self.estado = 'PAUSA'
                        elif self.estado == 'PAUSA': self.estado = 'EXPLORANDO'

                    # ABRIR INVENTARIO (USANDO TECLA CONFIGURADA)
                    if event.key == self.teclas['INVENTARIO']:
                         if self.estado == 'EXPLORANDO': 
                             self.estado = 'INVENTARIO'
                             self.inventario_scroll = 0
                         elif self.estado == 'INVENTARIO': self.estado = 'EXPLORANDO'
                    
                    if self.estado == 'INVENTARIO':
                        if event.key == pygame.K_DOWN: self.inventario_scroll += 30
                        if event.key == pygame.K_UP: 
                            self.inventario_scroll -= 30
                            if self.inventario_scroll < 0: self.inventario_scroll = 0
                    
                    # TECLA DE INTERACCIÓN CONFIGURABLE
                    if event.key == self.teclas['INTERACTUAR']:
                        interactuar = True

                # --- MENÚ PAUSA ---
                if self.estado == 'PAUSA' and event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP or event.key == pygame.K_w:
                        self.menu_seleccion = (self.menu_seleccion - 1) % len(self.menu_opciones)
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        self.menu_seleccion = (self.menu_seleccion + 1) % len(self.menu_opciones)
                    elif event.key == pygame.K_RETURN or event.key == pygame.K_SPACE:
                        opcion = self.menu_opciones[self.menu_seleccion]
                        if opcion == "Reanudar": self.estado = 'EXPLORANDO'
                        elif opcion == "Inventario (I)": self.estado = 'INVENTARIO'
                        elif opcion == "Controles": self.estado = 'CONTROLES' # <--- NUEVO
                        elif opcion == "Guardar":
                            datos = {
                                'salud': self.jugador.salud, 'monedas': self.jugador.monedas,
                                'puntos': self.creditos, 'municion': self.jugador.municion,
                                'inventario': self.jugador.inventario
                            }
                            guardar_partida(datos)
                            self.estado = 'EXPLORANDO' 
                        elif opcion == "Salir": pygame.quit(); sys.exit()

                # --- INPUT TERMINAL (SEGURO) ---
                if self.estado == 'TERMINAL' and obj_interactivo:
                    if obj_interactivo.handle_input(event):
                        self.creditos += 100
                        self.puertas_resueltas += 1
                        self.estado = 'EXPLORANDO'
                        obj_interactivo = None
                    elif not obj_interactivo.activa: 
                        self.estado = 'EXPLORANDO'

                # --- CERRAR PISTA ---
                if self.estado == 'LEYENDO_PISTA' and event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        self.estado = 'EXPLORANDO'
                        if self.jugador.rect.x < obj_interactivo.rect.x: self.jugador.rect.x -= 30
                        else: self.jugador.rect.x += 30
                        self.jugador.constrain_screen()
                        self.pista_actual_texto = ""

            # --- LÓGICA DE JUEGO ---
            if self.estado == 'EXPLORANDO':
                # --- PASAMOS LAS TECLAS AL JUGADOR ---
                self.jugador.update(self.all_sprites.offset, self.teclas) # <--- AQUÍ
                
                for s in self.all_sprites: 
                    if s != self.jugador: s.update()
                
                pygame.sprite.groupcollide(self.player_bullets, self.walls, True, False)
                hits = pygame.sprite.groupcollide(self.enemies, self.player_bullets, False, False)
                for e, p in hits.items():
                    for bala in p:
                        dmg = DAÑO_FLECHA if bala.tipo == "FLECHA" else DAÑO_ESPADA
                        if e.recibir_daño(dmg): pass
                        if bala.tipo == "FLECHA": bala.kill()
                        if e.hp <= 0:
                            if isinstance(e, Boss): self.enemy_bullets.empty()
                            e.kill()

                hits_balas = pygame.sprite.spritecollide(self.jugador, self.enemy_bullets, True)
                for bala in hits_balas:
                    self.jugador.recibir_daño(DAÑO_BALA_BOSS)
                    if self.jugador.salud <= 0: self.estado = 'GAME_OVER'

                hits_jugador = pygame.sprite.spritecollide(self.jugador, self.enemies, False)
                for enemigo in hits_jugador:
                    damage = DAÑO_BOSS if isinstance(enemigo, Boss) else DAÑO_ENEMIGO
                    if self.jugador.recibir_daño(damage):
                        dx = self.jugador.rect.centerx - enemigo.rect.centerx
                        dy = self.jugador.rect.centery - enemigo.rect.centery
                        
                        fuerza = 30
                        orig_x = self.jugador.rect.x
                        orig_y = self.jugador.rect.y
                        
                        if dx > 0: self.jugador.rect.x += fuerza
                        else: self.jugador.rect.x -= fuerza
                        if pygame.sprite.spritecollideany(self.jugador, self.walls):
                            self.jugador.rect.x = orig_x

                        if dy > 0: self.jugador.rect.y += fuerza
                        else: self.jugador.rect.y -= fuerza
                        if pygame.sprite.spritecollideany(self.jugador, self.walls):
                             self.jugador.rect.y = orig_y
                        
                        self.jugador.constrain_screen()
                    if self.jugador.salud <= 0: self.estado = 'GAME_OVER'

                hits_cofre = pygame.sprite.spritecollide(self.jugador, self.chests, False)
                for cofre in hits_cofre:
                    if not cofre.abierto:
                        self.prompt_interaccion = f"Presiona [{pygame.key.name(self.teclas['INTERACTUAR']).upper()}] para ABRIR"
                        if interactuar:
                            valor = cofre.open()
                            if valor > 0: 
                                self.jugador.monedas += valor
                                self.jugador.municion += MUNICION_CAJA 
                                self.jugador.salud = min(self.jugador.salud + 10, SALUD_MAXIMA)

                hits_items = pygame.sprite.spritecollide(self.jugador, self.items, True)
                for item in hits_items:
                    if isinstance(item, Heart):
                        self.jugador.salud = min(self.jugador.salud + CURACION_CORAZON, SALUD_MAXIMA)

                # --- INTERACCIÓN MANUAL (PISTAS) ---
                self.prompt_interaccion = ""
                
                hits_clue = pygame.sprite.spritecollide(self.jugador, self.clues, False) 
                if hits_clue:
                    key_name = pygame.key.name(self.teclas['INTERACTUAR']).upper()
                    self.prompt_interaccion = f"Presiona [{key_name}] para LEER"
                    if interactuar:
                        pista = hits_clue[0]
                        self.estado = 'LEYENDO_PISTA'
                        obj_interactivo = pista 
                        self.pista_actual_texto = pista.texto
                        if pista.texto not in self.jugador.inventario:
                            self.jugador.inventario.append(pista.texto)
                        pista.kill()

                # --- INTERACCIÓN MANUAL (TERMINALES) ---
                hits_term = pygame.sprite.spritecollide(self.jugador, self.terminals, False)
                if hits_term:
                    term = hits_term[0]
                    if not term.resuelta:
                        key_name = pygame.key.name(self.teclas['INTERACTUAR']).upper()
                        self.prompt_interaccion = f"Presiona [{key_name}] para HACKEAR"
                        if interactuar:
                            self.estado = 'TERMINAL'
                            obj_interactivo = term
                            term.activa = True
                            if self.jugador.rect.centerx < term.rect.centerx: self.jugador.rect.x -= 20
                            else: self.jugador.rect.x += 20
            
            if self.estado != 'GAME_OVER':
                self.all_sprites.custom_draw(self.jugador)
                self.draw_ui()
                
                if self.prompt_interaccion and self.estado == 'EXPLORANDO':
                    txt = self.font.render(self.prompt_interaccion, True, (0, 255, 255))
                    rect = txt.get_rect(center=(ANCHO//2, ALTO - 100))
                    bg_rect = rect.inflate(20, 10)
                    pygame.draw.rect(self.pantalla, (0, 0, 0), bg_rect)
                    pygame.draw.rect(self.pantalla, (255, 255, 255), bg_rect, 2)
                    self.pantalla.blit(txt, rect)

                if self.estado == 'TERMINAL' and obj_interactivo: self.draw_terminal_screen(obj_interactivo)
                elif self.estado == 'LEYENDO_PISTA': self.draw_clue_screen(self.pista_actual_texto)
                elif self.estado == 'INVENTARIO': self.draw_inventory()
                elif self.estado == 'PAUSA': self.draw_menu()
                elif self.estado == 'CONTROLES': self.draw_controls_menu()
                
                if self.puertas_resueltas >= 4:
                    cartel = self.font_big.render("¡CURSO APROBADO!", True, (0, 255, 0))
                    rect_cartel = cartel.get_rect(center=(ANCHO//2, ALTO//2))
                    self.pantalla.blit(cartel, rect_cartel)
            else:
                self.pantalla.fill(NEGRO)
                self.pantalla.blit(self.font_big.render("GAME OVER - R para Reiniciar", True, (255,0,0)), (ANCHO//2-100, ALTO//2))

            pygame.display.update()
            self.reloj.tick(FPS)

if __name__ == '__main__':
    juego = Game()
    juego.run()