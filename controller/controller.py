"""Módulo Controller: Controlador principal del juego.

Contiene la clase GameController que orquesta la interacción
entre el Modelo (GameModel) y la Vista (GameView), gestiona
los eventos del usuario, el bucle principal y los estados
del juego (menú, jugando, pausado, fin de partida).
"""

import os
import sys
import random

import pygame

# Asegurar que el directorio raíz del proyecto esté en el path
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from model.model import GameModel
from view.view import GameView

# ---------------------------------------------------------------------------
# Configuración del sistema
# ---------------------------------------------------------------------------
WIDTH = 800
HEIGHT = 600
FPS = 60

# Teclas del juego
KEYS = [pygame.K_a, pygame.K_s, pygame.K_d, pygame.K_f]
LANE_KEYS_TXT = ["A", "S", "D", "F"]

# Inicializar Pygame
pygame.init()
pygame.mixer.init()


class GameController:
    """Controlador principal del juego Neon Rhythm.

    Orquesta la comunicación entre el Modelo y la Vista,
    gestiona el bucle principal, los eventos del usuario,
    las transiciones de estado y la generación de notas.

    Attributes:
        screen: Superficie principal de Pygame.
        clock: Reloj de Pygame para controlar los FPS.
        view: Instancia de GameView (Vista).
        model: Instancia de GameModel (Modelo).
        active_lanes: Lista de booleanos por carril presionado.
        selected_song_idx: Índice de la canción seleccionada.
        songs: Lista de diccionarios con nombre y ruta de audio.
        state: Estado actual del juego.
    """

    # Constantes de spawn de notas
    FALLBACK_INTERVAL_BASE = 550
    FALLBACK_INTERVAL_VARIATION = 200

    # Duración máxima sin audio (milisegundos)
    MAX_DURATION_NO_AUDIO = 60000

    def __init__(self):
        """Inicializa el controlador, la pantalla y los componentes MVC."""
        self.screen = pygame.display.set_mode(
            (WIDTH, HEIGHT), pygame.RESIZABLE
        )
        pygame.display.set_caption("Neon Rhythm - Guitar Hero ED1")
        self.clock = pygame.time.Clock()

        # Componentes MVC
        self.view = GameView(self.screen)
        self.model = GameModel(WIDTH, HEIGHT)

        # Estado de los carriles (si la tecla está presionada)
        self.active_lanes = [False, False, False, False]

        # Canciones disponibles
        self.selected_song_idx = 0
        base_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), ".."
        )
        self.songs = [
            {"name": "Goth", "src": os.path.join(base_path, "audio", "Goth.mp3")},
            {"name": "Nose", "src": os.path.join(base_path, "audio", "nose.mp3")},
            {"name": "Skin", "src": os.path.join(base_path, "audio", "skin.mp3")},
        ]

        # Estado del juego: START_SCREEN | PLAYING | PAUSED | GAME_OVER
        self.state = "START_SCREEN"

        # Partículas decorativas de la pantalla de inicio
        self.particles = []
        self.iniciar_particulas()

        # Variables de control de spawn de notas
        self.last_note_spawn_time = 0
        self.last_fallback_spawn = 0
        self.next_fallback_interval = self.FALLBACK_INTERVAL_BASE

        # Barras del ecualizador decorativo
        self.eq_bars = [0.0] * 9

        # Control de audio
        self.music_playing = False
        self.game_start_time = 0

    # ------------------------------------------------------------------
    # Partículas decorativas
    # ------------------------------------------------------------------

    def iniciar_particulas(self):
        """Genera las partículas decorativas para la pantalla de inicio."""
        self.particles = []
        w, h = self.screen.get_size()
        count = min(80, int(w * h / 12000))

        for _ in range(count):
            self.particles.append({
                "x": random.random() * w,
                "y": random.random() * h,
                "radius": random.random() * 2 + 0.5,
                "speed_x": (random.random() - 0.5) * 0.4,
                "speed_y": (random.random() - 0.5) * 0.3 - 0.15,
                "opacity": random.random() * 0.5 + 0.1,
                "hue": 180 if random.random() > 0.5 else 300,
            })

    def actualizar_particulas(self):
        """Actualiza la posición de las partículas con wrap-around."""
        w, h = self.screen.get_size()

        for p in self.particles:
            p["x"] += p["speed_x"]
            p["y"] += p["speed_y"]

            if p["x"] < 0:
                p["x"] = w
            if p["x"] > w:
                p["x"] = 0
            if p["y"] < 0:
                p["y"] = h
            if p["y"] > h:
                p["y"] = 0

    def dibujar_particulas(self, surface):
        """Dibuja las partículas en la superficie indicada.

        Args:
            surface: Superficie de Pygame donde dibujar.
        """
        for p in self.particles:
            color = pygame.Color(0)
            color.hsla = (p["hue"], 100, 70, int(p["opacity"] * 100))
            pygame.draw.circle(
                surface, color,
                (int(p["x"]), int(p["y"])), int(p["radius"])
            )

    # ------------------------------------------------------------------
    # Lógica de spawn de notas
    # ------------------------------------------------------------------

    def intentar_generar_nota(self, now):
        """Intenta generar una nota nueva basándose en el tiempo.

        Usa un intervalo con variación aleatoria para evitar
        que el patrón sea monótono.

        Args:
            now: Tiempo actual en milisegundos (pygame.time.get_ticks).
        """
        if self.model.music_ended:
            return

        if now - self.last_fallback_spawn >= self.next_fallback_interval:
            self.model.generar_nota()
            self.last_fallback_spawn = now
            self.last_note_spawn_time = now

            # Variación aleatoria del intervalo
            variation = random.random() * self.FALLBACK_INTERVAL_VARIATION * 2
            self.next_fallback_interval = (
                self.FALLBACK_INTERVAL_BASE
                + variation
                - self.FALLBACK_INTERVAL_VARIATION
            )

    # ------------------------------------------------------------------
    # Gestión de estados del juego
    # ------------------------------------------------------------------

    def iniciar_juego(self):
        """Inicia una nueva partida con la canción seleccionada."""
        song = self.songs[self.selected_song_idx]
        self.music_playing = False

        if os.path.exists(song["src"]):
            try:
                pygame.mixer.music.load(song["src"])
                pygame.mixer.music.set_volume(0.5)
                pygame.mixer.music.play()
                self.music_playing = True
            except Exception as e:
                print(f"Error al reproducir audio: {e}")
        else:
            print(f"Archivo de audio no encontrado: {song['src']}")

        self.game_start_time = pygame.time.get_ticks()

        # Reiniciar modelo y ajustar a las dimensiones actuales
        self.model.reiniciar()
        w, h = self.screen.get_size()
        self.model.width = w
        self.model.height = h
        self.model.target_line_y = h * 0.85
        self.model.note_speed = h * 0.008
        self.model.hit_window = h * 0.08

        # Recalibrar timers de spawn
        now = pygame.time.get_ticks()
        self.last_note_spawn_time = now
        self.last_fallback_spawn = now
        self.next_fallback_interval = self.FALLBACK_INTERVAL_BASE

        self.state = "PLAYING"

    def pausar_juego(self):
        """Pausa la partida actual y detiene la música."""
        if self.state == "PLAYING":
            self.state = "PAUSED"
            pygame.mixer.music.pause()

    def reanudar_juego(self):
        """Reanuda la partida pausada y recalibra los timers."""
        if self.state == "PAUSED":
            self.state = "PLAYING"
            pygame.mixer.music.unpause()

            # Recalibrar timers para evitar burst de notas
            now = pygame.time.get_ticks()
            self.last_note_spawn_time = now
            self.last_fallback_spawn = now

    def salir_al_menu(self):
        """Sale al menú principal y reinicia el estado."""
        self.state = "START_SCREEN"
        pygame.mixer.music.stop()
        self.model.reiniciar()
        self.iniciar_particulas()

    def mostrar_fin_juego(self):
        """Muestra la pantalla de fin de partida."""
        self.state = "GAME_OVER"
        pygame.mixer.music.stop()

    # ------------------------------------------------------------------
    # Manejo de eventos
    # ------------------------------------------------------------------

    def _manejar_eventos(self, now):
        """Procesa todos los eventos de Pygame.

        Args:
            now: Tiempo actual en milisegundos.

        Returns:
            False si el usuario solicitó cerrar la ventana, True
            en caso contrario.
        """
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

            elif event.type == pygame.VIDEORESIZE:
                self._manejar_redimension(event)

            elif event.type == pygame.KEYDOWN:
                self._manejar_tecla_presionada(event)

            elif event.type == pygame.KEYUP:
                self._manejar_tecla_liberada(event)

            elif event.type == pygame.MOUSEBUTTONDOWN:
                self._manejar_clic_raton(event)

        return True

    def _manejar_redimension(self, event):
        """Ajusta las dimensiones al redimensionar la ventana.

        Args:
            event: Evento VIDEORESIZE de Pygame.
        """
        w, h = event.size
        self.screen = pygame.display.set_mode((w, h), pygame.RESIZABLE)
        self.model.width = w
        self.model.height = h
        self.model.target_line_y = h * 0.85
        self.model.note_speed = h * 0.008
        self.model.hit_window = h * 0.08
        self.iniciar_particulas()

    def _manejar_tecla_presionada(self, event):
        """Procesa las teclas presionadas según el estado actual.

        Args:
            event: Evento KEYDOWN de Pygame.
        """
        if event.key == pygame.K_ESCAPE:
            if self.state == "PLAYING":
                self.pausar_juego()
            elif self.state == "PAUSED":
                self.reanudar_juego()

        elif self.state == "START_SCREEN":
            self._manejar_teclas_menu(event)

        elif self.state == "PLAYING":
            self._manejar_teclas_juego(event)

        elif self.state == "PAUSED":
            self._manejar_teclas_pausa(event)

        elif self.state == "GAME_OVER":
            self._manejar_teclas_fin_juego(event)

    def _manejar_teclas_menu(self, event):
        """Procesa teclas en la pantalla de inicio.

        Args:
            event: Evento KEYDOWN de Pygame.
        """
        if event.key in (pygame.K_UP, pygame.K_w):
            self.selected_song_idx = (
                (self.selected_song_idx - 1) % len(self.songs)
            )
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.selected_song_idx = (
                (self.selected_song_idx + 1) % len(self.songs)
            )
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.iniciar_juego()

    def _manejar_teclas_juego(self, event):
        """Procesa teclas durante el juego activo.

        Args:
            event: Evento KEYDOWN de Pygame.
        """
        if event.key in KEYS:
            lane_idx = KEYS.index(event.key)
            hit = self.model.acertar_carril(lane_idx)
            self.active_lanes[lane_idx] = True
            if hit:
                self.view.mostrar_efecto_acierto(lane_idx)

    def _manejar_teclas_pausa(self, event):
        """Procesa teclas en la pantalla de pausa.

        Args:
            event: Evento KEYDOWN de Pygame.
        """
        if event.key == pygame.K_r:
            self.reanudar_juego()
        elif event.key == pygame.K_x:
            self.salir_al_menu()

    def _manejar_teclas_fin_juego(self, event):
        """Procesa teclas en la pantalla de fin de partida.

        Args:
            event: Evento KEYDOWN de Pygame.
        """
        if event.key in (pygame.K_RETURN, pygame.K_r):
            self.state = "START_SCREEN"
            self.iniciar_particulas()

    def _manejar_tecla_liberada(self, event):
        """Procesa la liberación de teclas.

        Args:
            event: Evento KEYUP de Pygame.
        """
        if self.state == "PLAYING" and event.key in KEYS:
            lane_idx = KEYS.index(event.key)
            self.active_lanes[lane_idx] = False

    def _manejar_clic_raton(self, event):
        """Procesa los clicks del ratón según el estado actual.

        Args:
            event: Evento MOUSEBUTTONDOWN de Pygame.
        """
        mx, my = event.pos
        w, h = self.screen.get_size()

        if self.state == "START_SCREEN":
            self._manejar_clic_menu(mx, my, w, h)
        elif self.state == "PAUSED":
            self._manejar_clic_pausa(mx, my, w, h)
        elif self.state == "GAME_OVER":
            self._manejar_clic_fin_juego(mx, my, w, h)

    def _manejar_clic_menu(self, mx, my, w, h):
        """Procesa clicks en el menú de inicio.

        Args:
            mx: Posición X del click.
            my: Posición Y del click.
            w: Ancho de la pantalla.
            h: Alto de la pantalla.
        """
        song_y_start = h * 0.5
        for idx in range(len(self.songs)):
            card_rect = pygame.Rect(
                w * 0.25, song_y_start + idx * 50, w * 0.5, 40
            )
            if card_rect.collidepoint(mx, my):
                self.selected_song_idx = idx

        btn_rect = pygame.Rect(w * 0.35, h * 0.8, w * 0.3, 50)
        if btn_rect.collidepoint(mx, my):
            self.iniciar_juego()

    def _manejar_clic_pausa(self, mx, my, w, h):
        """Procesa clicks en la pantalla de pausa.

        Args:
            mx: Posición X del click.
            my: Posición Y del click.
            w: Ancho de la pantalla.
            h: Alto de la pantalla.
        """
        btn_w = w * 0.3
        resume_rect = pygame.Rect(w * 0.5 - btn_w * 0.5, h * 0.5, btn_w, 45)
        exit_rect = pygame.Rect(w * 0.5 - btn_w * 0.5, h * 0.6, btn_w, 45)

        if resume_rect.collidepoint(mx, my):
            self.reanudar_juego()
        elif exit_rect.collidepoint(mx, my):
            self.salir_al_menu()

    def _manejar_clic_fin_juego(self, mx, my, w, h):
        """Procesa clicks en la pantalla de fin de partida.

        Args:
            mx: Posición X del click.
            my: Posición Y del click.
            w: Ancho de la pantalla.
            h: Alto de la pantalla.
        """
        btn_rect = pygame.Rect(w * 0.35, h * 0.8, w * 0.3, 50)
        if btn_rect.collidepoint(mx, my):
            self.state = "START_SCREEN"
            self.iniciar_particulas()

    # ------------------------------------------------------------------
    # Actualización de estados
    # ------------------------------------------------------------------

    def _actualizar_estado(self, now):
        """Actualiza la lógica del estado PLAYING.

        Comprueba si la música terminó, genera notas y actualiza
        el modelo. Detecta fin de partida.

        Args:
            now: Tiempo actual en milisegundos.
        """
        if self.state != "PLAYING":
            return

        # Comprobar si la música terminó
        if self.music_playing:
            if not pygame.mixer.music.get_busy():
                self.model.music_ended = True
        else:
            # Fallback sin audio: terminar a los 60 segundos
            if now - self.game_start_time > self.MAX_DURATION_NO_AUDIO:
                self.model.music_ended = True

        self.intentar_generar_nota(now)
        self.model.actualizar()

        if self.model.game_over:
            self.mostrar_fin_juego()

    # ------------------------------------------------------------------
    # Renderizado por estado
    # ------------------------------------------------------------------

    def _dibujar(self):
        """Renderiza la pantalla según el estado actual del juego."""
        w, h = self.screen.get_size()

        if self.state == "START_SCREEN":
            self._dibujar_pantalla_inicio(w, h)
        elif self.state == "PLAYING":
            self.view.renderizar(self.model, self.active_lanes)
        elif self.state == "PAUSED":
            self._dibujar_pantalla_pausa(w, h)
        elif self.state == "GAME_OVER":
            self._dibujar_pantalla_fin_juego(w, h)

        pygame.display.flip()

    def _dibujar_pantalla_inicio(self, w, h):
        """Renderiza la pantalla de inicio con menú de canciones.

        Args:
            w: Ancho de la pantalla.
            h: Alto de la pantalla.
        """
        self.screen.fill((10, 10, 15))
        self.actualizar_particulas()
        self.dibujar_particulas(self.screen)

        # Título
        title_surf = self.view.title_font.render(
            "NEON RHYTHM", True, (0, 229, 255)
        )
        title_rect = title_surf.get_rect(center=(w * 0.5, h * 0.2))
        self.screen.blit(title_surf, title_rect)

        # Subtítulo
        subtitle_surf = self.view.subtitle_font.render(
            "Estructuras de Datos \u2022 FIFO Queue", True, (255, 0, 85)
        )
        subtitle_rect = subtitle_surf.get_rect(center=(w * 0.5, h * 0.28))
        self.screen.blit(subtitle_surf, subtitle_rect)

        # Ecualizador decorativo animado
        eq_x_start = w * 0.5 - 90
        for i in range(9):
            self.eq_bars[i] = max(
                10, min(100, self.eq_bars[i] + random.randint(-15, 15))
            )
            pygame.draw.rect(
                self.screen, (0, 229, 255, 100),
                (
                    eq_x_start + i * 20,
                    h * 0.42 - self.eq_bars[i],
                    12,
                    self.eq_bars[i],
                ),
            )

        # Selector de canciones
        song_y_start = h * 0.5
        song_lbl = self.view.stat_label_font.render(
            "ELIGE TU CANCIÓN", True, (255, 255, 255)
        )
        self.screen.blit(
            song_lbl,
            song_lbl.get_rect(center=(w * 0.5, song_y_start - 25)),
        )

        for idx, song in enumerate(self.songs):
            card_rect = pygame.Rect(
                w * 0.25, song_y_start + idx * 50, w * 0.5, 40
            )
            is_selected = idx == self.selected_song_idx

            if is_selected:
                bg_color = (0, 229, 255, 60)
                border_color = (0, 229, 255)
            else:
                bg_color = (20, 20, 30)
                border_color = (60, 60, 80)

            pygame.draw.rect(
                self.screen, bg_color, card_rect, border_radius=8
            )
            pygame.draw.rect(
                self.screen, border_color, card_rect, 2, border_radius=8
            )

            name_txt = self.view.stat_val_font.render(
                song["name"], True, (255, 255, 255)
            )
            self.screen.blit(name_txt, (card_rect.x + 20, card_rect.y + 8))

            if is_selected:
                chk_txt = self.view.stat_val_font.render(
                    "\u2713", True, (57, 255, 20)
                )
                self.screen.blit(
                    chk_txt, (card_rect.right - 35, card_rect.y + 8)
                )

        # Botón de inicio
        btn_rect = pygame.Rect(w * 0.35, h * 0.8, w * 0.3, 50)
        pygame.draw.rect(
            self.screen, (255, 0, 85), btn_rect, border_radius=10
        )
        btn_txt = self.view.ui_font.render(
            "INICIAR JUEGO", True, (255, 255, 255)
        )
        self.screen.blit(btn_txt, btn_txt.get_rect(center=btn_rect.center))

    def _dibujar_pantalla_pausa(self, w, h):
        """Renderiza la pantalla de pausa sobre el fondo del juego.

        Args:
            w: Ancho de la pantalla.
            h: Alto de la pantalla.
        """
        # Fondo del juego oscurecido
        self.view.renderizar(self.model, self.active_lanes)
        overlay = pygame.Surface((w, h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))

        # Título de pausa
        pause_txt = self.view.go_title_font.render(
            "\u23f8 PAUSA", True, (0, 229, 255)
        )
        self.screen.blit(
            pause_txt, pause_txt.get_rect(center=(w * 0.5, h * 0.35))
        )

        # Botón continuar
        btn_w = w * 0.3
        resume_rect = pygame.Rect(w * 0.5 - btn_w * 0.5, h * 0.5, btn_w, 45)
        pygame.draw.rect(
            self.screen, (0, 229, 255), resume_rect, border_radius=8
        )
        res_txt = self.view.ui_font.render(
            "CONTINUAR (R)", True, (10, 10, 15)
        )
        self.screen.blit(
            res_txt, res_txt.get_rect(center=resume_rect.center)
        )

        # Botón salir
        exit_rect = pygame.Rect(w * 0.5 - btn_w * 0.5, h * 0.6, btn_w, 45)
        pygame.draw.rect(
            self.screen, (255, 0, 85), exit_rect, border_radius=8
        )
        ex_txt = self.view.ui_font.render(
            "SALIR (X)", True, (255, 255, 255)
        )
        self.screen.blit(ex_txt, ex_txt.get_rect(center=exit_rect.center))

    def _dibujar_pantalla_fin_juego(self, w, h):
        """Renderiza la pantalla de resultados al finalizar la partida.

        Args:
            w: Ancho de la pantalla.
            h: Alto de la pantalla.
        """
        self.screen.fill((10, 10, 15))
        self.actualizar_particulas()
        self.dibujar_particulas(self.screen)

        # Título
        go_txt = self.view.go_title_font.render(
            "CANCIÓN COMPLETADA", True, (57, 255, 20)
        )
        self.screen.blit(
            go_txt, go_txt.get_rect(center=(w * 0.5, h * 0.15))
        )

        # Grid de resultados
        res_data = [
            ("PUNTUACIÓN", f"{self.model.score:,}"),
            ("COMBO MÁXIMO", str(self.model.max_combo)),
            ("ACIERTOS", str(self.model.total_hits)),
            ("FALLOS", str(self.model.total_misses)),
        ]

        grid_y = h * 0.26
        for i, (label, val) in enumerate(res_data):
            gx = w * 0.25 if i % 2 == 0 else w * 0.55
            gy = grid_y + (i // 2) * 90
            card_rect = pygame.Rect(gx, gy, w * 0.20, 70)

            pygame.draw.rect(
                self.screen, (20, 20, 30), card_rect, border_radius=8
            )
            pygame.draw.rect(
                self.screen, (40, 40, 50), card_rect, 1, border_radius=8
            )

            lbl_txt = self.view.stat_label_font.render(
                label, True, (150, 150, 150)
            )
            self.screen.blit(
                lbl_txt,
                lbl_txt.get_rect(
                    center=(card_rect.centerx, card_rect.y + 20)
                ),
            )

            val_txt = self.view.stat_val_font.render(
                val, True, (255, 255, 255)
            )
            self.screen.blit(
                val_txt,
                val_txt.get_rect(
                    center=(card_rect.centerx, card_rect.y + 48)
                ),
            )

        # Barra de precisión
        acc_y = h * 0.60
        acc_lbl = self.view.stat_label_font.render(
            "PRECISIÓN", True, (150, 150, 150)
        )
        self.screen.blit(
            acc_lbl, acc_lbl.get_rect(center=(w * 0.5, acc_y))
        )

        accuracy = self.model.obtener_precision()
        bar_w = w * 0.5
        bar_h = 16
        bar_x = w * 0.5 - bar_w * 0.5
        bar_y = acc_y + 15

        pygame.draw.rect(
            self.screen, (30, 30, 40),
            (bar_x, bar_y, bar_w, bar_h), border_radius=8,
        )
        pygame.draw.rect(
            self.screen, (0, 229, 255),
            (bar_x, bar_y, bar_w * (accuracy / 100.0), bar_h),
            border_radius=8,
        )

        acc_txt = self.view.ui_font.render(
            f"{accuracy}%", True, (0, 229, 255)
        )
        self.screen.blit(
            acc_txt, acc_txt.get_rect(center=(w * 0.5, bar_y + 35))
        )

        # Botón volver a jugar
        btn_rect = pygame.Rect(w * 0.35, h * 0.8, w * 0.3, 50)
        pygame.draw.rect(
            self.screen, (0, 229, 255), btn_rect, border_radius=10
        )
        btn_txt = self.view.ui_font.render(
            "VOLVER A JUGAR", True, (10, 10, 15)
        )
        self.screen.blit(btn_txt, btn_txt.get_rect(center=btn_rect.center))

    # ------------------------------------------------------------------
    # Bucle principal del juego
    # ------------------------------------------------------------------

    def ejecutar(self):
        """Ejecuta el bucle principal del juego.

        Ciclo infinito que:
        1. Procesa eventos del usuario (teclado, ratón, ventana).
        2. Actualiza la lógica del estado actual.
        3. Renderiza la pantalla correspondiente.
        4. Controla la velocidad de fotogramas con el reloj.
        """
        running = True

        while running:
            now = pygame.time.get_ticks()

            running = self._manejar_eventos(now)
            self._actualizar_estado(now)
            self._dibujar()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()
