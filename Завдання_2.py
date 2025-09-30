# Завдання 2. Рекурсія. Фрактал "дерево Піфагора"
# Візуалізація за допомогою matplotlib. Користувач задає рівень рекурсії.
#
# Запуск приклади:
#   python pythagoras_tree.py --depth 9
#   python pythagoras_tree.py --depth 11 --angle 45
#   python pythagoras_tree.py --depth 10 --angle 35 --cmap viridis
#
# Якщо не вказати параметри, програма запитає depth (рівень рекурсії) через input().

import argparse
import math
import sys
from typing import Tuple

import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib.collections import PatchCollection


def square_corners(z: complex, size: float, rot: complex) -> Tuple[complex, complex, complex, complex]:
    """
    Обчислити кути квадрата:
    z   — комплексна координата "нижнього-лівого" кута (з урахуванням повороту),
    size — довжина сторони,
    rot — комплекс e^{i*phi}, напрямок ребра "вправо" з урахуванням повороту.
    Повертає (p0, p1, p2, p3) по колу (проти год. стрілки).
    """
    i = 1j
    p0 = z
    p1 = z + size * rot
    p2 = p1 + size * (i * rot)
    p3 = z + size * (i * rot)
    return p0, p1, p2, p3


def add_square(patches, z: complex, size: float, rot: complex):
    p0, p1, p2, p3 = square_corners(z, size, rot)
    poly = Polygon([(p0.real, p0.imag),
                    (p1.real, p1.imag),
                    (p2.real, p2.imag),
                    (p3.real, p3.imag)], closed=True)
    patches.append(poly)
    return p0, p1, p2, p3


def draw_tree(patches, z: complex, size: float, rot: complex, depth: int, theta_rad: float):
    """
    Рекурсивно будує дерево Піфагора.
    z     — база (нижньо-лівий кут) поточного квадрата
    size  — розмір сторони поточного квадрата
    rot   — комплексний поворот e^{i*phi} для орієнтації квадрата
    depth — залишкова глибина рекурсії (0 = стоп)
    theta_rad — кут розгалуження у радіанах (наприклад, 45° = pi/4)
    """
    if depth < 0 or size <= 0:
        return

    # Намалювати поточний квадрат
    p0, p1, p2, p3 = add_square(patches, z, size, rot)

    if depth == 0:
        return

    # Верхня грань квадрата: від p1 до p2
    # Далі додаємо два дочірні квадрати ("гілки"):
    # лівий повертаємо на +theta, правий — на -theta.
    # Розміри дочірніх квадратів відповідають катетам прямокутного трикутника:
    # left_size = size * cos(theta), right_size = size * sin(theta)
    # Для theta = 45° вони однакові: size / sqrt(2)
    left_size = size * math.cos(theta_rad)
    right_size = size * math.sin(theta_rad)

    if left_size <= 0 and right_size <= 0:
        return

    e = complex(math.cos(theta_rad), math.sin(theta_rad))
    rot_left = rot * e
    rot_right = rot * e.conjugate()

    # Позиції базових точок дочірніх квадратів:
    # Лівий квадрат "сидить" на куті p1 (йде всередину вздовж rot_left)
    z_left = p1
    # Правий квадрат прилягає до відрізка p1->p2 з іншого боку,
    # його базову точку зручно взяти як: верхній правий кут мінус його "вправо" ребро
    z_right = p2 - right_size * rot_right

    # Рекурсія
    if left_size > 0:
        draw_tree(patches, z_left, left_size, rot_left, depth - 1, theta_rad)
    if right_size > 0:
        draw_tree(patches, z_right, right_size, rot_right, depth - 1, theta_rad)


def positive_int_or_exit(s: str) -> int:
    try:
        v = int(s)
        if v < 0:
            raise ValueError
        return v
    except Exception:
        print("Помилка: depth має бути невід'ємним цілим числом.", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Фрактал 'дерево Піфагора' (рекурсія, matplotlib)."
    )
    parser.add_argument("--depth", type=int, default=None, help="Рівень рекурсії (0..15+).")
    parser.add_argument("--angle", type=float, default=45.0, help="Кут розгалуження у градусах (напр., 45).")
    parser.add_argument("--size", type=float, default=1.0, help="Базовий розмір початкового квадрата (умовні одиниці).")
    parser.add_argument("--cmap", type=str, default="plasma",
                        help="Назва колірної мапи matplotlib (наприклад, 'plasma', 'viridis', 'magma').")
    args = parser.parse_args()

    # Якщо depth не задано прапором — запитати у користувача
    if args.depth is None:
        user_depth = input("Вкажіть рівень рекурсії (напр., 10): ").strip()
        depth = positive_int_or_exit(user_depth)
    else:
        depth = args.depth
        if depth < 0:
            print("Помилка: depth має бути невід'ємним.", file=sys.stderr)
            sys.exit(1)

    theta_rad = math.radians(args.angle)

    # Створюємо фігуру
    fig, ax = plt.subplots(figsize=(8, 8))
    patches = []

    # Початковий квадрат ставимо на "землю": нижній лівий кут у (0, 0), без повороту (rot = 1 + 0j)
    base_rot = complex(1.0, 0.0)
    base_size = float(args.size)
    base_z = complex(0.0, 0.0)

    draw_tree(patches, base_z, base_size, base_rot, depth, theta_rad)

    # Збір і відображення
    collection = PatchCollection(patches, cmap=args.cmap, edgecolor="black", linewidths=0.3)
    # Забарвлення за "рівнем висоти": беремо y-координати центрів полігонів як значення
    # (щоб кольори плавно змінювалися зверху вниз)
    import numpy as np
    centers_y = []
    for poly in patches:
        xy = np.array(poly.get_xy())
        centers_y.append(xy[:, 1].mean())
    if len(centers_y) == 0:
        centers_y = [0.0]
    collection.set_array(np.array(centers_y))

    ax.add_collection(collection)

    # Межі вікна: на око під глибину й кут (щоб усе влазило)
    # Розумна рамка по X,Y, з запасом
    # Для типових depth 8..12 і angle близько 45° цього достатньо.
    ax.set_aspect("equal", adjustable="datalim")
    ax.autoscale_view()

    # Трохи падінгів навколо
    x_min, x_max = ax.get_xlim()
    y_min, y_max = ax.get_ylim()
    dx = (x_max - x_min) * 0.05
    dy = (y_max - y_min) * 0.05
    ax.set_xlim(x_min - dx, x_max + dx)
    ax.set_ylim(y_min - dy, y_max + dy)

    ax.axis("off")
    ax.set_title(f"Дерево Піфагора (depth={depth}, angle={args.angle}°)", fontsize=12)

    plt.show()


if __name__ == "__main__":
    main()