"""Módulo Model: Lógica de negocio y estado del juego.

Contiene la clase GameModel que gestiona las mecánicas del juego:
puntuación, combo, generación de notas, detección de aciertos
y estado general de la partida.
"""

import random

from game_queue.queue import Queue


class GameModel:
    """Modelo del juego que encapsula toda la lógica y el estado.

    Administra las colas FIFO de notas por carril, el puntaje,
    combos, aciertos, fallos y la detección de fin de partida.

    Attributes:
        width: Ancho del área de juego en píxeles.
        height: Alto del área de juego en píxeles.
        score: Puntuación acumulada del jugador.
        combo: Racha actual de aciertos consecutivos.
        max_combo: Racha máxima alcanzada en la partida.
        total_hits: Cantidad total de notas acertadas.
        total_misses: Cantidad total de notas falladas.
        num_lanes: Número de carriles del juego.
        target_line_y: Posición Y de la línea de meta.
        note_speed: Velocidad de caída de las notas por frame.
        hit_window: Margen de error permitido para acertar una nota.
        game_over: Indica si la partida ha terminado.
        music_ended: Indica si la música ha dejado de sonar.
        lanes: Lista de colas Queue, una por cada carril.
    """

    def __init__(self, canvas_width, canvas_height):
        """Inicializa el modelo del juego con las dimensiones dadas.

        Args:
            canvas_width: Ancho del área de juego en píxeles.
            canvas_height: Alto del área de juego en píxeles.
        """
        # Dimensiones del área de juego
        self.width = canvas_width
        self.height = canvas_height

        # Estado del jugador
        self.score = 0
        self.combo = 0
        self.max_combo = 0
        self.total_hits = 0
        self.total_misses = 0

        # Configuración de las mecánicas
        self.num_lanes = 4

        # La línea de meta estará al 85% de la altura de la pantalla
        self.target_line_y = self.height * 0.85

        # La velocidad y el margen de error escalan según el tamaño
        self.note_speed = self.height * 0.008
        self.hit_window = self.height * 0.08

        # Estado del juego
        self.game_over = False
        self.music_ended = False

        # Inicializamos las colas (una por cada carril)
        self.lanes = [Queue() for _ in range(self.num_lanes)]

    def generar_nota(self):
        """Genera una nota nueva en un carril aleatorio.

        La nota se encola con su posición Y inicial justo arriba
        de la pantalla visible (-50 píxeles).
        """
        if self.music_ended:
            return

        random_lane = random.randint(0, self.num_lanes - 1)
        self.lanes[random_lane].encolar({"y": -50.0})

    def actualizar(self):
        """Actualiza el estado del juego en cada frame.

        Mueve todas las notas hacia abajo según la velocidad
        configurada. Verifica si la nota del frente de cada cola
        salió de la pantalla (FIFO estricto) para penalizar.
        Detecta el fin de la partida cuando la música terminó
        y no quedan notas en pantalla.
        """
        if self.game_over:
            return

        for i in range(self.num_lanes):
            queue = self.lanes[i]
            notes = queue.obtener_elementos()

            # Mover todas las notas de este carril hacia abajo
            for j in range(len(notes)):
                notes[j]["y"] += self.note_speed

            # REGLA FIFO ESTRICTA: la nota del frente salió de pantalla
            if not queue.esta_vacia():
                front_note = queue.ver_frente()
                if front_note["y"] > self.height:
                    queue.desencolar()
                    self.combo = 0
                    self.total_misses += 1

        # Si la música terminó y no quedan notas, fin de partida
        if self.music_ended and self.estan_todas_vacias():
            self.game_over = True

    def acertar_carril(self, lane_index):
        """Evalúa si el jugador acertó al presionar un carril.

        Aplica la regla FIFO: solo se evalúa la nota del frente
        de la cola del carril indicado.

        Args:
            lane_index: Índice del carril presionado (0 a 3).

        Returns:
            True si la nota fue acertada, False en caso contrario.
        """
        if self.game_over:
            return False

        queue = self.lanes[lane_index]

        if not queue.esta_vacia():
            front_note = queue.ver_frente()
            distance = abs(front_note["y"] - self.target_line_y)

            if distance <= self.hit_window:
                queue.desencolar()
                self.combo += 1
                self.total_hits += 1
                if self.combo > self.max_combo:
                    self.max_combo = self.combo
                # Más puntos por combos altos
                self.score += 100 + (self.combo * 10)
                return True

            # Presionó muy pronto o muy tarde
            self.combo = 0
            return False

        # Carril vacío: se rompe el combo por error
        self.combo = 0
        return False

    def estan_todas_vacias(self):
        """Verifica si todas las colas están vacías.

        Returns:
            True si no quedan notas en ningún carril.
        """
        return all(lane.esta_vacia() for lane in self.lanes)

    def obtener_precision(self):
        """Calcula la precisión del jugador como porcentaje.

        Returns:
            Entero redondeado con el porcentaje de precisión (0-100).
        """
        total = self.total_hits + self.total_misses
        if total == 0:
            return 0
        return round((self.total_hits / total) * 100)

    def reiniciar(self):
        """Reinicia todo el estado para una nueva partida."""
        self.score = 0
        self.combo = 0
        self.max_combo = 0
        self.total_hits = 0
        self.total_misses = 0
        self.game_over = False
        self.music_ended = False

        # Vaciar todas las colas
        self.lanes = [Queue() for _ in range(self.num_lanes)]