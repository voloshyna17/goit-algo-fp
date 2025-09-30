# Завдання 6. Жадібні алгоритми та динамічне програмування
# Мета: за заданого бюджету обрати набір страв з максимальною сумарною калорійністю.
# Варіант: 0/1-рюкзак (кожну страву можна взяти 0 або 1 раз).

from typing import Dict, List, Tuple

ItemsDict = Dict[str, Dict[str, int]]

def greedy_algorithm(items: ItemsDict, budget: int) -> Tuple[int, int, List[Tuple[str, int, int]]]:
    """
    Жадібний підхід: сортуємо страви за спаданням відношення calories/cost
    і додаємо, поки вистачає бюджету. Дає швидке, але не завжди оптимальне рішення.
    Повертає (total_cost, total_calories, picked_list[(name, cost, calories), ...]).
    """
    if budget < 0:
        raise ValueError("Бюджет має бути невід'ємним.")

    # список (name, cost, calories, ratio)
    items_list = [
        (name, data["cost"], data["calories"], data["calories"] / data["cost"])
        for name, data in items.items()
    ]
    items_list.sort(key=lambda t: t[3], reverse=True)

    total_cost = 0
    total_calories = 0
    picked: List[Tuple[str, int, int]] = []

    for name, cost, cal, _ in items_list:
        if total_cost + cost <= budget:
            picked.append((name, cost, cal))
            total_cost += cost
            total_calories += cal

    return total_cost, total_calories, picked


def dynamic_programming(items: ItemsDict, budget: int) -> Tuple[int, int, List[Tuple[str, int, int]]]:
    """
    Динамічне програмування для задачі 0/1-рюкзака.
    Максимізує калорійність при обмеженні загальної вартості не більше budget.
    Повертає (total_cost, total_calories, picked_list[(name, cost, calories), ...]).
    Складність: O(N * budget) за часом та пам'яттю, де N — кількість страв.
    """
    if budget < 0:
        raise ValueError("Бюджет має бути невід'ємним.")

    names = list(items.keys())
    costs = [items[n]["cost"] for n in names]
    cals  = [items[n]["calories"] for n in names]
    n = len(names)

    # dp[i][b] = максимальні калорії, використовуючи перші i предметів та бюджет b
    dp = [[0] * (budget + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        cost_i = costs[i - 1]
        cal_i  = cals[i - 1]
        for b in range(budget + 1):
            # не беремо i-й
            dp[i][b] = dp[i - 1][b]
            # беремо i-й, якщо влазить
            if cost_i <= b:
                cand = dp[i - 1][b - cost_i] + cal_i
                if cand > dp[i][b]:
                    dp[i][b] = cand

    # Відновлення вибору
    picked_idx: List[int] = []
    b = budget
    for i in range(n, 0, -1):
        if dp[i][b] != dp[i - 1][b]:  # i-й узяли
            picked_idx.append(i - 1)
            b -= costs[i - 1]
    picked_idx.reverse()

    picked: List[Tuple[str, int, int]] = [(names[i], costs[i], cals[i]) for i in picked_idx]
    total_cost = sum(costs[i] for i in picked_idx)
    total_calories = dp[n][budget]

    return total_cost, total_calories, picked


def pretty_print(method_name: str, budget: int, result: Tuple[int, int, List[Tuple[str, int, int]]]) -> None:
    total_cost, total_calories, picked = result
    print(f"\n=== {method_name} (budget = {budget}) ===")
    if not picked:
        print("Нічого не вибрано.")
        return
    for name, cost, cal in picked:
        print(f"- {name:<10} | cost = {cost:>3} | calories = {cal:>3}")
    print(f"TOTAL: cost = {total_cost}, calories = {total_calories}")


if __name__ == "__main__":
    items = {
        "pizza":     {"cost": 50, "calories": 300},
        "hamburger": {"cost": 40, "calories": 250},
        "hot-dog":   {"cost": 30, "calories": 200},
        "pepsi":     {"cost": 10, "calories": 100},
        "cola":      {"cost": 15, "calories": 220},
        "potato":    {"cost": 25, "calories": 350},
    }

    # Приклади запуску:
    for budget in (50, 75, 100, 120):
        g = greedy_algorithm(items, budget)
        d = dynamic_programming(items, budget)
        pretty_print("Greedy", budget, g)
        pretty_print("DP",     budget, d)