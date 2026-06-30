# Neon Rhythm - Guitar Hero ED1

¡Bienvenido a **Neon Rhythm - Guitar Hero ED1**! Este es un juego de ritmo estilo Guitar Hero desarrollado en Python utilizando la librería `pygame`. El juego destaca por su estética de luces de neón y su enfoque educativo en la implementación y uso de la estructura de datos **Cola (FIFO Queue)** para gestionar las notas musicales en los diferentes carriles.

## 🎵 Características

*   **Juego de ritmo clásico**: 4 carriles interactivos donde debes presionar la tecla correcta en el momento exacto para acertar las notas que caen.
*   **Múltiples canciones**: Elige entre las diferentes pistas de audio incluidas (Goth, Nose, Skin) desde el menú principal.
*   **Estética Neón**: Gráficos estilizados con colores neón, partículas decorativas de fondo, efectos de destello ("glow") y explosiones al acertar notas.
*   **Sistema de Puntuación**: Gana puntos por acertar notas. Mantén una racha de aciertos (combo) para multiplicar tus puntos.
*   **Estadísticas de Partida**: Al finalizar una canción, revisa tu puntuación total, tu combo máximo, cantidad de aciertos, fallos y tu porcentaje de precisión.
*   **Arquitectura MVC**: El código del juego está estructurado siguiendo el patrón Modelo-Vista-Controlador, lo que hace que el código sea limpio, mantenible y fácil de entender.

## ⚙️ Requisitos

Para poder ejecutar el juego, necesitas tener instalado **Python** (versión 3.x recomendada) y la librería **Pygame**.

Puedes instalar Pygame utilizando pip:

```bash
pip install pygame
```

## 🚀 Cómo jugar

1. Clona o descarga el repositorio en tu computadora.
2. Asegúrate de tener los archivos de audio en la carpeta `audio/` (Goth.mp3, nose.mp3, skin.mp3).
3. Abre una terminal y navega hasta el directorio del proyecto.
4. Ejecuta el archivo principal:

```bash
python main.py
```

### Controles

*   **Menú Principal**: Usa las flechas `Arriba`/`Abajo` (o `W`/`S`) para seleccionar una canción. Presiona `Enter` o `Espacio` para iniciar. También puedes usar el clic del ratón.
*   **Durante el Juego**:
    *   Carril 1 (Rojo): Tecla **`A`**
    *   Carril 2 (Cyan): Tecla **`S`**
    *   Carril 3 (Verde): Tecla **`D`**
    *   Carril 4 (Amarillo): Tecla **`F`**
*   **Pausa**: Presiona `Escape` durante el juego para pausar.
*   **Menú de Pausa**: Usa el ratón o presiona `R` para reanudar, o `X` para salir al menú principal.

## 📁 Estructura del Código

El proyecto está diseñado de forma modular:

*   `main.py`: El punto de entrada principal del programa.
*   `controller/controller.py`: Maneja la lógica principal del bucle del juego, las entradas del usuario (eventos de teclado/ratón), la reproducción de música y las transiciones entre estados (Menú, Jugando, Pausa, Fin).
*   `model/model.py`: Contiene la lógica pura del juego. Gestiona la generación de notas, el avance de las mismas, las detecciones de colisión (aciertos y fallos), el sistema de combo y puntuación.
*   `view/view.py`: Se encarga exclusivamente del renderizado gráfico en pantalla utilizando Pygame (dibujar los carriles, notas, partículas, interfaz de usuario y textos).
*   `game_queue/queue.py`: Implementación de la estructura de datos **Cola FIFO** (First-In, First-Out). Cada carril en el modelo utiliza una instancia de esta cola para asegurar el orden correcto y eficiente al evaluar las notas.

## 🎓 Propósito Educativo

Este juego es una excelente demostración práctica de cómo utilizar las **Colas FIFO**. Cada carril del juego (`lane`) es una instancia de la clase `Queue`. Cuando se genera una nueva nota, se *encola* en el carril correspondiente. A medida que las notas bajan por la pantalla y el jugador presiona una tecla o la nota sale del área visible, siempre se evalúa y se *desencola* la nota que está en el **frente** de la cola, respetando estrictamente el principio First-In, First-Out.

¡Disfruta del ritmo y la programación!
