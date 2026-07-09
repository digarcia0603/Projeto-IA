import heapq
from algorithms.utils import manhattan_distance

def greedy_path(graph, start_pos, end_pos):
    start_node = graph.nodes.get(start_pos)
    end_node = graph.nodes.get(end_pos)
    if not start_node or not end_node: return None, 0

    pq = [(0, start_node.id, start_node, [start_pos], 0)]
    visited = set()

    while pq:
        _, _, current, path, cost = heapq.heappop(pq)

        if current.id == end_node.id:
            return path, cost

        if current.id in visited: continue
        visited.add(current.id)

        for neighbor, weight, _ in current.neighbours:
            if neighbor.id not in visited:
                h = manhattan_distance(neighbor.position, end_pos)
                heapq.heappush(pq, (h, neighbor.id, neighbor, path + [neighbor.position], cost + weight))
    return None, 0