# Завдання 5. Візуалізація обходу бінарного дерева (BFS/DFS) без рекурсії.
# Запуск:
#   python "Завдання_5.py"                 # BFS
#   python "Завдання_5.py" --mode dfs
#   python "Завдання_5.py" --delay 350 --base "#1296F0"
#   python "Завдання_5.py" --headless      # без вікна: збереже PNG

import argparse
import math
import os
import tkinter as tk
from collections import deque
from typing import List, Tuple

# --- Візуальні налаштування ---
CANVAS_W, CANVAS_H = 1100, 700
LEVEL_HEIGHT = 95
NODE_R = 22
FONT_MAIN = ("Arial", 11)
BG = "white"
EDGE = "#444444"
OUTLINE = "#222222"
IDLE_COLOR = "#d0d7de"

# --- Кольори ---
def clamp(x: float, lo: int = 0, hi: int = 255) -> int:
    return int(max(lo, min(hi, round(x))))

def hex_to_rgb(h: str) -> Tuple[int, int, int]:
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    if len(h) != 6:
        raise ValueError("Колір має бути #RRGGBB або #RGB.")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)

def rgb_to_hex(rgb: Tuple[float, float, float]) -> str:
    r, g, b = [clamp(c) for c in rgb]
    return f"#{r:02X}{g:02X}{b:02X}"

def gradient(base_hex: str, n: int) -> List[str]:
    if n <= 0:
        return []
    br, bg, bb = hex_to_rgb(base_hex)
    dark = (int(br * 0.35), int(bg * 0.35), int(bb * 0.35))
    light = (
        int(br + (255 - br) * 0.80),
        int(bg + (255 - bg) * 0.80),
        int(bb + (255 - bb) * 0.80),
    )
    cols: List[str] = []
    for i in range(n):
        t = i / max(1, n - 1)
        r = dark[0] + (light[0] - dark[0]) * t
        g = dark[1] + (light[1] - dark[1]) * t
        b = dark[2] + (light[2] - dark[2]) * t
        cols.append(rgb_to_hex((r, g, b)))
    return cols

# --- Геометрія вузлів ---
def node_depth(i: int) -> int:
    return math.floor(math.log2(i + 1))

def index_in_level(i: int) -> Tuple[int, int]:
    d = node_depth(i)
    first_idx = 2 ** d - 1
    pos = i - first_idx
    return d, pos

def node_center_from_index(i: int) -> Tuple[float, float]:
    d, pos = index_in_level(i)
    nodes_on_level = 2 ** d
    x = (pos + 1) / (nodes_on_level + 1) * CANVAS_W
    y = 60 + d * LEVEL_HEIGHT
    return x, y

# --- Полотно та анімація ---
class TraversalApp:
    def __init__(self, values: List[int], title: str, delay_ms: int,
                 base_hex: str, mode: str, headless: bool) -> None:
        self.values = values
        self.n = len(values)
        self.title = title
        self.delay = delay_ms
        self.mode = mode
        self.headless = headless
        self.colors_visit = gradient(base_hex, self.n)

        self.root = tk.Tk()
        if self.headless:
            self.root.withdraw()
        self.root.title(self.title)
        self.canvas = tk.Canvas(self.root, width=CANVAS_W, height=CANVAS_H,
                                bg=BG, highlightthickness=0)
        self.canvas.pack()

        self.node_oval_id: List[int] = [0] * self.n
        self.node_text_id: List[int] = [0] * self.n
        self.centers: List[Tuple[float, float]] = [(0.0, 0.0)] * self.n

        self._draw_static_tree()
        self.root.after(300, self._start_animation)

    def _draw_static_tree(self) -> None:
        self.canvas.create_text(
            CANVAS_W // 2, 24,
            text=f"{self.title}  |  mode={self.mode.upper()}  |  delay={self.delay}ms",
            font=("Arial", 14, "bold"),
        )
        for i in range(self.n):
            self.centers[i] = node_center_from_index(i)
        for i in range(1, self.n):
            p = (i - 1) // 2
            x1, y1 = self.centers[p]
            x2, y2 = self.centers[i]
            self.canvas.create_line(x1, y1, x2, y2, fill=EDGE, width=2)
        for i in range(self.n):
            x, y = self.centers[i]
            self.node_oval_id[i] = self.canvas.create_oval(
                x - NODE_R, y - NODE_R, x + NODE_R, y + NODE_R,
                fill=IDLE_COLOR, outline=OUTLINE,
            )
            self.node_text_id[i] = self.canvas.create_text(
                x, y, text=f"{self.values[i]}\n[{i}]", font=FONT_MAIN
            )

    # --- Обходи (ітеративно) ---
    def bfs_order(self) -> List[int]:
        order: List[int] = []
        q: deque[int] = deque([0] if self.n else [])
        seen = set()
        while q:
            i = q.popleft()
            if i in seen or i >= self.n:
                continue
            seen.add(i)
            order.append(i)
            li, ri = 2 * i + 1, 2 * i + 2
            if li < self.n: q.append(li)
            if ri < self.n: q.append(ri)
        return order

    def dfs_order(self) -> List[int]:
        order: List[int] = []
        st: List[int] = [0] if self.n else []
        seen = set()
        while st:
            i = st.pop()
            if i in seen or i >= self.n:
                continue
            seen.add(i)
            order.append(i)
            ri, li = 2 * i + 2, 2 * i + 1
            if ri < self.n: st.append(ri)
            if li < self.n: st.append(li)
        return order

    # --- Анімація ---
    def _start_animation(self) -> None:
        print(f"[OK] Старт анімації: mode={self.mode}, delay={self.delay} ms, вузлів={self.n}")
        order = self.bfs_order() if self.mode == "bfs" else self.dfs_order()
        self._animate_step(order, 0)

    def _animate_step(self, order: List[int], step: int) -> None:
        if step >= len(order):
            self.root.title(self.title + " — Готово ✔")
            self._save_final_png()
            if self.headless:
                self.root.quit()
            return
        i = order[step]
        self.canvas.itemconfig(self.node_oval_id[i], fill=self.colors_visit[step])
        self.canvas.itemconfig(self.node_text_id[i],
                               text=f"{self.values[i]}\n[{i}]#{step+1}")
        self.root.after(self.delay, lambda: self._animate_step(order, step + 1))

    def _save_final_png(self) -> None:
        ps_path = "traversal_final.ps"
        self.canvas.postscript(file=ps_path, colormode="color")
        png_path = "traversal_final.png"
        try:
            ret = os.system(f'sips -s format png "{ps_path}" --out "{png_path}" >/dev/null 2>&1')
            if ret == 0 and os.path.exists(png_path):
                print(f"[OK] Збережено: {png_path}")
            else:
                print(f"[i] Збережено PostScript: {ps_path}")
        except Exception as e:
            print(f"[i] Не вдалося конвертувати у PNG: {e}. Файл PS: {ps_path}")

    def run(self) -> None:
        if not self.headless:
            self.root.mainloop()
        else:
            self.root.update()
            self.root.after(self.delay * (self.n + 2), self.root.quit)
            self.root.mainloop()

## --- Точка входу ---
def main() -> None:
    parser = argparse.ArgumentParser(
        description="Візуалізація обходу бінарного дерева (BFS/DFS) без рекурсії."
    )
    parser.add_argument("--mode", choices=["bfs", "dfs"], default="bfs", help="Тип обходу.")
    parser.add_argument("--delay", type=int, default=500, help="Затримка між кроками, мс.")
    parser.add_argument("--base", type=str, default="#1296F0", help="Базовий колір #RRGGBB.")
    parser.add_argument("--values", type=str, default="1,3,2,7,6,4,5,9,8",
                        help="Коми-розділений список значень (level-order).")
    parser.add_argument("--headless", action="store_true", help="Без вікна: збереже PNG.")
    args = parser.parse_args()

    try:
        values = [int(s.strip()) for s in args.values.split(",") if s.strip()]
    except ValueError:
        raise SystemExit("Помилка: --values має містити цілі числа, розділені комами.")

    app = TraversalApp(
        values=values,
        title="Обхід бінарного дерева (анімація)",
        delay_ms=args.delay,
        base_hex=args.base,
        mode=args.mode,
        headless=args.headless,
    )
    app.run()

if __name__ == "__main__":
    main()