# Завдання 7. Метод Монте-Карло: суми при киданні двох кубиків
# Запуск приклади:
#   python task7_dice_monte_carlo.py
#   python task7_dice_monte_carlo.py 500000   # інша кількість кидків
#
# Результати:
# - друк таблиці у консоль
# - файл CSV: dice_probabilities.csv
# - файл README: readme.md (з порівнянням і висновками)
# - за наявності matplotlib — стовпчиковий графік (png)

import sys
import random
from collections import Counter
from datetime import datetime
from typing import Dict, List, Tuple

def simulate(n_throws: int) -> Counter:
    """Монте-Карло симуляція кидків двох шестигранних кубиків."""
    cnt = Counter()
    rand = random.randint
    for _ in range(n_throws):
        s = rand(1, 6) + rand(1, 6)
        cnt[s] += 1
    return cnt

def analytical_probs() -> Dict[int, float]:
    """Аналітичні ймовірності для сум 2..12."""
    counts = {2:1, 3:2, 4:3, 5:4, 6:5, 7:6, 8:5, 9:4, 10:3, 11:2, 12:1}
    return {k: v/36.0 for k, v in counts.items()}

def to_percent(x: float) -> str:
    return f"{x*100:5.2f}%"

def build_table(emp_counts: Counter, n_throws: int) -> List[Tuple[int, int, float, float, float]]:
    """Рядки таблиці: (sum, count, p_emp, p_theor, abs_diff)."""
    theor = analytical_probs()
    rows = []
    for s in range(2, 13):
        c = emp_counts.get(s, 0)
        p_emp = c / n_throws
        p_theor = theor[s]
        rows.append((s, c, p_emp, p_theor, abs(p_emp - p_theor)))
    return rows

def print_table(rows: List[Tuple[int, int, float, float, float]], n_throws: int) -> None:
    print(f"\nМонте-Карло кидки: N = {n_throws:,}")
    print("Сума | Кількість |  P_емпірична |  P_аналітична | |Δ|")
    print("-----+-----------+--------------+---------------+-----------")
    for s, c, p_emp, p_theor, diff in rows:
        print(f"{s:>4} | {c:>9} | {to_percent(p_emp):>12} | {to_percent(p_theor):>13} | {to_percent(diff):>9}")
    mae = sum(r[4] for r in rows) / len(rows)
    maxd = max(rows, key=lambda r: r[4])[4]
    print("-----+-----------+--------------+---------------+-----------")
    print(f"MAE  (середня абсолютна похибка): {to_percent(mae)}")
    print(f"MAX |Δ| (макс. абсолютна похибка): {to_percent(maxd)}\n")

def save_csv(rows: List[Tuple[int, int, float, float, float]]) -> str:
    path = "dice_probabilities.csv"
    with open(path, "w", encoding="utf-8") as f:
        f.write("sum,count,p_empirical,p_theoretical,abs_diff\n")
        for s, c, p_emp, p_theor, diff in rows:
            f.write(f"{s},{c},{p_emp:.6f},{p_theor:.6f},{diff:.6f}\n")
    return path

def try_plot(rows: List[Tuple[int, int, float, float, float]]) -> str:
    """Будує графік, якщо є matplotlib. Інакше повертає пустий рядок."""
    try:
        import matplotlib.pyplot as plt
    except Exception:
        return ""
    sums = [r[0] for r in rows]
    p_emp = [r[2]*100 for r in rows]
    p_th  = [r[3]*100 for r in rows]

    plt.figure(figsize=(9,5))
    plt.bar(sums, p_emp, width=0.8, label="Монте-Карло, %")
    plt.plot(sums, p_th, marker="o", linewidth=2, label="Аналітика, %")
    plt.xlabel("Сума на двох кубиках")
    plt.ylabel("Імовірність, %")
    plt.title("Ймовірності сум (Монте-Карло vs Аналітика)")
    plt.xticks(sums)
    plt.legend()
    plt.tight_layout()
    out = "dice_probabilities.png"
    plt.savefig(out, dpi=160)
    # plt.show()  # розкоментуй, якщо хочеш показувати вікно
    return out

def write_readme(rows: List[Tuple[int, int, float, float, float]], n: int, csv_path: str, png_path: str) -> str:
    mae = sum(r[4] for r in rows)/len(rows)
    maxd = max(rows, key=lambda r: r[4])[4]
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    md = [
        "# Завдання 7. Метод Монте-Карло для двох кубиків",
        "",
        f"- Кількість кидків: **{n:,}**",
        f"- Середня абсолютна похибка (MAE): **{mae*100:.2f}%**",
        f"- Макс. абсолютна похибка: **{maxd*100:.2f}%**",
        "",
        "## Таблиця (сума, P_емп, P_теор, |Δ|)",
        "",
        "| Сума | P_емпірична | P_аналітична | |Δ| |",
        "|-----:|------------:|-------------:|----:|",
    ]
    for s, _, p_emp, p_th, diff in rows:
        md.append(f"| {s} | {p_emp*100:.2f}% | {p_th*100:.2f}% | {diff*100:.2f}% |")
    md.extend([
        "",
        "Аналітичні значення відповідають співвідношенням `1..6 / 36` для сум `2..12`.",
        "За законом великих чисел емпіричні ймовірності збігаються з теоретичними при зростанні кількості кидків N.",
        "",
        f"CSV: `{csv_path}`" + (f"  \nГрафік: `{png_path}`" if png_path else ""),
        "",
        f"_Автоматично згенеровано: {now}_",
    ])
    path = "readme.md"
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    return path

def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1_000_000  # дефолт: 1 млн
    if n <= 0:
        raise SystemExit("N має бути додатним цілим числом.")
    random.seed()  # системне зерно

    counts = simulate(n)
    rows = build_table(counts, n)
    print_table(rows, n)
    csv_path = save_csv(rows)
    png_path = try_plot(rows)
    md_path = write_readme(rows, n, csv_path, png_path)
    print(f"Збережено: {csv_path}" + (f", {png_path}" if png_path else ""))
    print(f"Згенеровано висновки: {md_path}")

if __name__ == "__main__":
    main()