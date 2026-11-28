
from graph import dijkstra


def nearest_neighbor(graph, start, destinations):
    remaining = list(set(destinations) - {start})

    route = [start]
    current = start

    while remaining:
        distances, _ = dijkstra(graph, current)

        nearest = min(
            remaining,
            key=lambda node: distances.get(node, float("inf"))
        )

        if distances.get(nearest, float("inf")) == float("inf"):
            raise ValueError("A delivery location is unreachable.")

        route.append(nearest)
        remaining.remove(nearest)
        current = nearest

    route.append(start)

    return route


def calculate_distance(graph, route):
    total = 0

    for i in range(len(route) - 1):
        distances, _ = dijkstra(graph, route[i])
        distance = distances.get(route[i + 1], float("inf"))

        if distance == float("inf"):
            raise ValueError("Unreachable route.")

        total += distance

    return total
