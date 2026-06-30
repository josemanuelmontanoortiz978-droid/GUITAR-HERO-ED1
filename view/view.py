"""Módulo View: Renderizado visual del juego.

Contiene la clase GameView que se encarga de dibujar todos los
elementos gráficos del juego en pantalla: carriles, notas,
efectos de hit, puntuación y combo.
"""

import pygame


class GameView:
    """Vista del juego que renderiza todos los elementos gráficos.

    Dibuja los carriles, las notas cayendo, los receptores,
    efectos de hit, puntuación y combo sobre la pantalla de Pygame.

    Attributes:
        screen: Superficie principal de Pygame para dibujar.
        lane_colors: Lista de colores RGB para cada carril.
        lane_keys: Letras de las teclas asignadas a cada carril.
        hit_effects: Lista de efectos visuales activos al acertar.
    """

    # Colores neón (RGB) para cada carril
    LANE_COLORS = [
        (255, 0, 85),    # Rojo neón
        (0, 229, 255),   # Cyan neón
        (57, 255, 20),   # Verde neón
        (255, 234, 0),   # Amarillo neón
    ]

    # Teclas asignadas a cada carril
    LANE_KEYS = ["A", "S", "D", "F"]

    def __init__(self, screen):
        """Inicializa la vista con la pantalla de Pygame.

        Args:
            screen: Superficie principal de Pygame.
        """
        self.screen = screen

        self.lane_colors = list(self.LANE_COLORS)
        self.lane_keys = list(self.LANE_KEYS)

        # Efectos visuales de hit
        self.hit_effects = []

        # Fuentes
        pygame.font.init()
        self.title_font = pygame.font.SysFont("Orbitron", 64, bold=True)
        self.subtitle_font = pygame.font.SysFont("Inter", 20)
        self.ui_font = pygame.font.SysFont("Orbitron", 24, bold=True)
        self.key_font = pygame.font.SysFont("Orbitron", 18, bold=True)
        self.go_title_font = pygame.font.SysFont("Orbitron", 40, bold=True)
        self.stat_label_font = pygame.font.SysFont("Inter", 16)
        self.stat_val_font = pygame.font.SysFont("Orbitron", 22, bold=True)

    def mostrar_efecto_acierto(self, lane_index):
        """Registra un efecto visual de acierto en el carril indicado.

        Args:
            lane_index: Índice del carril donde ocurrió el acierto.
        """
        self.hit_effects.append({
            "lane": lane_index,
            "alpha": 1.0,
            "scale": 1.0,
            "time": 0.0,
        })

    def renderizar(self, model, active_lanes):
        """Renderiza todos los elementos del juego en pantalla.

        Dibuja el fondo, separadores de carril, línea de meta,
        receptores, notas, efectos de hit y la interfaz de usuario.

        Args:
            model: Instancia de GameModel con el estado actual.
            active_lanes: Lista de booleanos indicando qué carriles
                están siendo presionados.
        """
        width, height = self.screen.get_size()

        # Limpiar pantalla (fondo oscuro)
        self.screen.fill((10, 10, 15))

        lane_width = width / model.num_lanes
        note_radius = min(lane_width * 0.14, 18)

        self._dibujar_separadores_carril(model, width, height, lane_width)
        self._dibujar_linea_meta(model, width)
        self._dibujar_receptores(model, active_lanes, height, lane_width)
        self._dibujar_notas(model, lane_width, note_radius)
        self._dibujar_efectos_acierto(model, lane_width, width, height, note_radius)
        self._dibujar_interfaz(model)

    def _dibujar_separadores_carril(self, model, width, height, lane_width):
        """Dibuja las líneas separadoras entre carriles.

        Args:
            model: Instancia de GameModel.
            width: Ancho de la pantalla.
            height: Alto de la pantalla.
            lane_width: Ancho de cada carril.
        """
        for i in range(1, model.num_lanes):
            x = i * lane_width
            pygame.draw.line(
                self.screen, (40, 40, 50), (x, 0), (x, height), 1
            )

    def _dibujar_linea_meta(self, model, width):
        """Dibuja la línea de meta con efecto de glow.

        Args:
            model: Instancia de GameModel.
            width: Ancho de la pantalla.
        """
        target_y = model.target_line_y

        # Línea principal
        pygame.draw.line(
            self.screen, (0, 255, 255, 90),
            (0, target_y), (width, target_y), 2
        )
        # Glow superior e inferior
        pygame.draw.line(
            self.screen, (0, 200, 200, 40),
            (0, target_y - 2), (width, target_y - 2), 1
        )
        pygame.draw.line(
            self.screen, (0, 200, 200, 40),
            (0, target_y + 2), (width, target_y + 2), 1
        )

    def _dibujar_receptores(self, model, active_lanes, height, lane_width):
        """Dibuja los receptores de cada carril con flash al presionar.

        Args:
            model: Instancia de GameModel.
            active_lanes: Lista de booleanos de carriles activos.
            height: Alto de la pantalla.
            lane_width: Ancho de cada carril.
        """
        for i in range(model.num_lanes):
            cx = int(i * lane_width + lane_width / 2)
            color = self.lane_colors[i]

            # Flash de fondo al presionar
            if active_lanes[i]:
                flash_surf = pygame.Surface(
                    (int(lane_width), int(height)), pygame.SRCALPHA
                )
                for y in range(0, int(height)):
                    alpha = int((1.0 - (y / height)) * 40)
                    pygame.draw.line(
                        flash_surf,
                        (color[0], color[1], color[2], alpha),
                        (0, height - y), (lane_width, height - y),
                    )
                self.screen.blit(flash_surf, (i * lane_width, 0))

            # Anillo receptor
            receptor_radius = int(model.hit_window / 2)
            ring_width = 2 if active_lanes[i] else 1
            pygame.draw.circle(
                self.screen, color,
                (cx, int(model.target_line_y)), receptor_radius, ring_width
            )

            # Anillo interior decorativo
            inner_color = (color[0] // 4, color[1] // 4, color[2] // 4)
            pygame.draw.circle(
                self.screen, inner_color,
                (cx, int(model.target_line_y)),
                int(receptor_radius * 0.6), 1
            )

            # Label de la tecla debajo del receptor
            if active_lanes[i]:
                lbl_color = color
            else:
                lbl_color = (color[0] // 2, color[1] // 2, color[2] // 2)

            lbl_text = self.key_font.render(self.lane_keys[i], True, lbl_color)
            lbl_rect = lbl_text.get_rect(
                center=(cx, int(model.target_line_y + receptor_radius + 15))
            )
            self.screen.blit(lbl_text, lbl_rect)

    def _dibujar_notas(self, model, lane_width, note_radius):
        """Dibuja las notas (elementos de la cola) con estela visual.

        Args:
            model: Instancia de GameModel.
            lane_width: Ancho de cada carril.
            note_radius: Radio de cada nota en píxeles.
        """
        for i in range(model.num_lanes):
            notes = model.lanes[i].obtener_elementos()
            cx = int(i * lane_width + lane_width / 2)
            color = self.lane_colors[i]

            for note in notes:
                ny = int(note["y"])

                # Proximidad a la línea de meta
                dist_to_target = abs(ny - model.target_line_y)
                proximity = 1.0 - min(
                    dist_to_target / model.target_line_y, 1.0
                )

                # Estela/trail detrás de la nota
                trail_h = int(note_radius * 4)
                trail_w = int(note_radius * 1.2)
                trail_surf = pygame.Surface(
                    (trail_w, trail_h), pygame.SRCALPHA
                )
                for ty in range(trail_h):
                    alpha = int((ty / trail_h) * 48)
                    pygame.draw.line(
                        trail_surf,
                        (color[0], color[1], color[2], alpha),
                        (0, ty), (trail_w, ty),
                    )
                self.screen.blit(
                    trail_surf, (cx - trail_w // 2, ny - trail_h)
                )

                # Círculo exterior (color del carril)
                pygame.draw.circle(
                    self.screen, color, (cx, ny), int(note_radius)
                )

                # Centro blanco brillante
                white_intensity = int(178 + proximity * 77)
                pygame.draw.circle(
                    self.screen,
                    (white_intensity, white_intensity, white_intensity),
                    (cx, ny), int(note_radius * 0.55),
                )

    def _dibujar_efectos_acierto(self, model, lane_width, width, height,
                          note_radius):
        """Dibuja los efectos de explosión al acertar una nota.

        Itera en reversa para poder eliminar efectos expirados
        de forma segura.

        Args:
            model: Instancia de GameModel.
            lane_width: Ancho de cada carril.
            width: Ancho de la pantalla.
            height: Alto de la pantalla.
            note_radius: Radio de cada nota en píxeles.
        """
        for e in range(len(self.hit_effects) - 1, -1, -1):
            effect = self.hit_effects[e]
            cx = int(effect["lane"] * lane_width + lane_width / 2)

            effect["time"] += 0.04
            effect["alpha"] = max(0.0, 1.0 - effect["time"])
            effect["scale"] = 1.0 + effect["time"] * 3.0

            if effect["alpha"] <= 0:
                self.hit_effects.pop(e)
                continue

            color = self.lane_colors[effect["lane"]]
            alpha_int = int(effect["alpha"] * 255)

            # Anillo expansivo con transparencia
            hit_surf = pygame.Surface(
                (int(width), int(height)), pygame.SRCALPHA
            )
            outer_radius = int(note_radius * effect["scale"] * 2)
            outer_width = int(max(1, 3 * effect["alpha"]))
            pygame.draw.circle(
                hit_surf,
                (color[0], color[1], color[2], alpha_int),
                (cx, int(model.target_line_y)),
                outer_radius, outer_width,
            )

            # Segundo anillo más pequeño
            inner_radius = int(note_radius * effect["scale"])
            inner_alpha = int(effect["alpha"] * 150)
            inner_width = int(max(1, 2 * effect["alpha"]))
            pygame.draw.circle(
                hit_surf,
                (255, 255, 255, inner_alpha),
                (cx, int(model.target_line_y)),
                inner_radius, inner_width,
            )
            self.screen.blit(hit_surf, (0, 0))

    def _dibujar_interfaz(self, model):
        """Dibuja la puntuación y el combo en la parte superior.

        Args:
            model: Instancia de GameModel.
        """
        score_text = self.ui_font.render(
            f"SCORE: {model.score:,}", True, (255, 255, 255)
        )
        self.screen.blit(score_text, (20, 20))

        combo_text = self.ui_font.render(
            f"COMBO: {model.combo}", True, (255, 255, 255)
        )
        self.screen.blit(combo_text, (20, 55))
