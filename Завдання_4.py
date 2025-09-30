# Завдання 4. Візуалізація бінарної купи без зовнішніх пакетів (tkinter)
# Запуск: просто python Завдання_4.py

import math
import tkinter as tk
from typing import List, Optional

# ---------- Налаштування вигляду ----------
NODE_RADIUS = 22          # радіус вузла (кола)
LEVEL_HEIGHT = 90         # вертикальний крок між рівнями
FONT_MAIN = ("Arial", 11) # шрифт підписів
CANVAS_W = 1000
CANVAS_H = 650
BG_COLOR = "white"

# Кольори за замовчуванням
COLOR_ROOT = "orange"
COLOR_INTERNAL = "skyblue"
COLOR_LEAF = "lightgreen"
COLOR_EDGE = "#444444"
COLOR_TEXT = "black"
OUTLINE = "#222222"


def draw_heap(heap: List[int], colors: Optional[List[str]] = None, title: str = "Візуалізація бінарної купи"):
    """
    Малює бінарну купу (масив у level-order) як дерево:
    - вузли: кола, підпис 'значення [індекс]'
    - ребра: лінії від батька до дітей
    Використовує тільки tkinter (стандартна бібліотека).
    """
    if not heap:
        print("Порожня купа — нічого малювати.")
        return

    n = len(heap)
    max_depth = math.floor(math.log2(n)) if n > 0 else 0

    # якщо список кольорів не даний — виставимо автоматично:
    if colors is None or len(colors) != n:
        colors = [COLOR_INTERNAL] * n
        colors[0] = COLOR_ROOT
        for i in range(n // 2, n):  # листя
            colors[i] = COLOR_LEAF

    # створюємо вікно
    root = tk.Tk()
    root.title(title)
    canvas = tk.Canvas(root, width=CANVAS_W, height=CANVAS_H, bg=BG_COLOR, highlightthickness=0)
    canvas.pack()

    # початкова позиція для кореня
    x0 = CANVAS_W // 2
    y0 = 60

    def node_center(i: int, depth: int, x_parent: float) -> float:
        """
        Горизонтальний офсет зменшуємо вдвічі на кожному рівні.
        Для лівої дитини віднімаємо dx, для правої — додаємо.
        """
        # базовий офсет для поточного depth (чим глибше — тим менше відхилення)
        dx = CANVAS_W / (2 ** (depth + 2))
        # визначимо, чи цей індекс зліва чи справа від свого батька
        if i == 0:
            return x0  # корінь
        parent = (i - 1) // 2
        is_right = (i == parent * 2 + 2)
        return (x_parent + dx) if is_right else (x_parent - dx)

    # кеш координат центрів для з'єднання ребрами
    centers = {}

    def draw_node(i: int, depth: int, x_parent: float, y_parent: float):
        """Рекурсивно малюємо вузол i та його дітей."""
        if i >= n:
            return

        x = node_center(i, depth, x_parent) if i != 0 else x0
        y = y_parent + (LEVEL_HEIGHT if i != 0 else 0)

        centers[i] = (x, y)

        # якщо не корінь — намалювати ребро від батька
        if i != 0:
            canvas.create_line(x_parent, y_parent, x, y, fill=COLOR_EDGE, width=2)

        # коло вузла
        canvas.create_oval(x - NODE_RADIUS, y - NODE_RADIUS,
                           x + NODE_RADIUS, y + NODE_RADIUS,
                           fill=colors[i], outline=OUTLINE)

        # підпис: значення і індекс
        label = f"{heap[i]}\n[{i}]"
        canvas.create_text(x, y, text=label, font=FONT_MAIN, fill=COLOR_TEXT)

        # діти
        left = 2 * i + 1
        right = 2 * i + 2
        if left < n:
            draw_node(left, depth + 1, x, y)
        if right < n:
            draw_node(right, depth + 1, x, y)

    # старт з кореня
    draw_node(0, 0, x0, y0 - LEVEL_HEIGHT)  # щоб корінь став на (x0, y0)

    # підпис заголовка
    canvas.create_text(CANVAS_W // 2, 20, text=title, font=("Arial", 14, "bold"))

    root.mainloop()


# ------------------------- ДЕМО -------------------------
if __name__ == "__main__":
    # приклад: мін-heap у масивному поданні
    min_heap = [1, 3, 2, 7, 6, 4, 5, 9, 8]

    # (необов'язково) свої кольори для кожного індексу:
    custom_colors = ["orange"] + ["skyblue"] * (len(min_heap) - 1)
    for i in range(len(min_heap) // 2, len(min_heap)):
        custom_colors[i] = "lightgreen"

    draw_heap(min_heap, colors=custom_colors, title="Візуалізація бінарної купи (tkinter)")