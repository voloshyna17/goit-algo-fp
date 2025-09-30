# Завдання 3. Графи. Алгоритм Дейкстри з використанням бінарної купи (піраміди)
# Python 3.x, достатньо стандартної бібліотеки (heapq)

from typing import Dict, List, Tuple, Any, Optional
import heapq


class Graph:
    """
    Орієнтовна реалізація зваженого графа на базі списку суміжності.
    Підтримує орієнтовані й неорієнтовані ребра.
    """
    def __init__(self, directed: bool = False):
        self.directed = directed
        self.adj: Dict[Any, List[Tuple[Any, float]]] = {}

    def add_edge(self, u: Any, v: Any, w: float):
        if w < 0:
            raise ValueError("Алгоритм Дейкстри не працює з від'ємними вагами ребер.")
        self.adj.setdefault(u, []).append((v, w))
        # гарантуємо, що вершина v також з'явиться у словнику
        self.adj.setdefault(v, [])
        if not self.directed:
            self.adj[v].append((u, w))

    def vertices(self) -> List[Any]:
        return list(self.adj.keys())


def dijkstra_heap(graph: Graph, source: Any) -> Tuple[Dict[Any, float], Dict[Any, Optional[Any]]]:
    """
    Алгоритм Дейкстри з бінарною купою (heapq).
    Повертає:
      - dist[v]: найкоротша відстань від source до v
      - parent[v]: попередник v у найкоротшому шляху (для відновлення маршруту)
    Складність: O( (V + E) log V )
    """
    # 1) ініціалізація
    dist: Dict[Any, float] = {v: float('inf') for v in graph.vertices()}
    parent: Dict[Any, Optional[Any]] = {v: None for v in graph.vertices()}
    if source not in dist:
        raise KeyError(f"Початкова вершина {source!r} відсутня в графі.")
    dist[source] = 0.0

    # 2) бінарна купа (мін-купа): елементи виду (поточна_відстань, вершина)
    heap: List[Tuple[float, Any]] = [(0.0, source)]
    heapq.heapify(heap)

    # 3) основний цикл
    visited = set()
    while heap:
        d_u, u = heapq.heappop(heap)  # дістаємо вершину з мінімальною відстанню
        if u in visited:
            continue
        visited.add(u)

        # Якщо з купи дістаємо застарілий запис (більший за актуальний dist[u]), пропускаємо
        if d_u > dist[u]:
            continue

        # Релаксація всіх ребер u -> v
        for v, w in graph.adj.get(u, []):
            alt = dist[u] + w
            if alt < dist[v]:
                dist[v] = alt
                parent[v] = u
                heapq.heappush(heap, (alt, v))  # кладемо оновлену оцінку у купу

    return dist, parent


def reconstruct_path(parent: Dict[Any, Optional[Any]], source: Any, target: Any) -> List[Any]:
    """
    Відновлення шляху за словником попередників parent.
    Якщо шляху немає, повертає порожній список.
    """
    if target not in parent or source not in parent:
        return []
    path = []
    cur = target
    while cur is not None:
        path.append(cur)
        if cur == source:
            break
        cur = parent[cur]
    path.reverse()
    return path if path and path[0] == source else []


# ==================== Демонстрація / Тест ====================
if __name__ == "__main__":
    # Створимо неорієнтований граф
    g = Graph(directed=False)
    # Додаємо ребра (u, v, w)
    edges = [
        ("A", "B", 4),
        ("A", "C", 2),
        ("B", "C", 1),
        ("B", "D", 5),
        ("C", "D", 8),
        ("C", "E", 10),
        ("D", "E", 2),
        ("D", "Z", 6),
        ("E", "Z", 3),
    ]
    for u, v, w in edges:
        g.add_edge(u, v, w)

    start = "A"
    dist, parent = dijkstra_heap(g, start)

    print(f"Найкоротші відстані від вершини {start}:")
    for v in sorted(g.vertices()):
        print(f"  {v}: {dist[v]}")

    # Приклади відновлення шляху
    for target in ["D", "Z", "E"]:
        path = reconstruct_path(parent, start, target)
        if path:
            print(f"Шлях {start} -> {target}: {' -> '.join(map(str, path))} (вартість = {dist[target]})")
        else:
            print(f"Немає шляху з {start} до {target}.")