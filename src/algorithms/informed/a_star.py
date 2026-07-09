import heapq
from algorithms.utils import manhattan_distance

def a_star_path(graph, start_pos, end_pos):
    start_node = graph.nodes.get(start_pos)
    end_node = graph.nodes.get(end_pos)
    if not start_node or not end_node: return None, 0

    pq = [(0, 0, start_node.id, start_node, [start_pos])]
    g_scores = {start_node.id: 0}

    while pq:
        f, g, _, current, path = heapq.heappop(pq)

        if current.id == end_node.id:
            return path, g

        if g > g_scores.get(current.id, float('inf')):
            continue

        for neighbor, weight, _ in current.neighbours:
            new_g = g + weight
            if new_g < g_scores.get(neighbor.id, float('inf')):
                g_scores[neighbor.id] = new_g
                h = manhattan_distance(neighbor.position, end_pos)
                f_new = new_g + h
                heapq.heappush(pq, (f_new, new_g, neighbor.id, neighbor, path + [neighbor.position]))
    return None, 0