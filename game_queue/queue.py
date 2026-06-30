"""Módulo Queue: Implementación de la estructura de datos Cola (FIFO).

Proporciona la clase Queue utilizada para gestionar las notas
en cada carril del juego mediante el principio FIFO
(First In, First Out).
"""


class Queue:
    """Cola FIFO para gestionar las notas de un carril del juego.

    Cada carril del juego posee su propia instancia de Queue.
    Las notas se encolan al generarse (arriba de la pantalla) y se
    desencolan al ser evaluadas o al salir del área visible.
    """

    def __init__(self):
        """Inicializa una cola vacía."""
        self.items = []

    def encolar(self, element):
        """Añade un elemento al final de la cola.

        Args:
            element: Diccionario con los datos de la nota (ej. {'y': -50.0}).
        """
        self.items.append(element)

    def desencolar(self):
        """Elimina y retorna el elemento del frente de la cola.

        Returns:
            El elemento del frente, o None si la cola está vacía.
        """
        if self.esta_vacia():
            return None
        return self.items.pop(0)

    def ver_frente(self):
        """Retorna el elemento del frente sin eliminarlo.

        Returns:
            El elemento del frente, o None si la cola está vacía.
        """
        if self.esta_vacia():
            return None
        return self.items[0]

    def esta_vacia(self):
        """Verifica si la cola no tiene elementos.

        Returns:
            True si la cola está vacía, False en caso contrario.
        """
        return len(self.items) == 0

    def obtener_elementos(self):
        """Retorna la lista interna de elementos.

        Permite a la Vista leer el arreglo para dibujar las notas
        en pantalla. No elimina elementos de la cola.

        Returns:
            Lista de elementos en la cola.
        """
        return self.items
