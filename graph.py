
import heapq

EDGES = [
    ("W", "A", 4),
    ("W", "B", 7),
    ("A", "B", 2),
    ("A", "C", 5),
    ("B", "C", 3),
    ("B", "D", 6),
    ("C", "D", 2),
    ("C", "E", 7),
    ("D", "E", 3)
]


def create_graph():
    graph = {}

    for u, v, weight in EDGES:
        graph.setdefault(u, {})
        graph.setdefault(v, {})

        graph[u][v] = weight
        graph[v][u] = weight

    return graph


def dijkstra(graph, start):
    distances = {node: float("inf") for node in graph}
    previous = {node: None for node in graph}

    distances[start] = 0
    queue = [(0, start)]

    while queue:
        current_distance, current = heapq.heappop(queue)

        if current_distance > distances[current]:
            continue

        for neighbor, weight in graph[current].items():
            new_distance = current_distance + weight

            if new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                previous[neighbor] = current

                heapq.heappush(
                    queue,
                    (new_distance, neighbor)
                )

    return distances, previous


def get_path(previous, destination):
    path = []
    current = destination

    while current is not None:
        path.append(current)
        current = previous[current]

    return path[::-1]
