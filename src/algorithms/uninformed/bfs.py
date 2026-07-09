from collections import deque

def bfs_path(graph, start_pos, end_pos):
    start_node = graph.nodes.get(start_pos)
    end_node = graph.nodes.get(end_pos)

    if not start_node or not end_node: return None, 0

    queue = deque([(start_node, [start_pos], 0)])
    visited = set()
    visited.add(start_node.id)

    while queue:
        current, path, cost = queue.popleft()

        if current.id == end_node.id:
            return path, cost

        for neighbor, weight, _ in current.neighbours:
            if neighbor.id not in visited:
                visited.add(neighbor.id)
                queue.append((neighbor, path + [neighbor.position], cost + weight))
    return None, 0

def bfs_find_nearest(graph, start_pos, target_condition_func):
    start_node = graph.nodes.get(start_pos)
    if not start_node:
        return None, []

    queue = deque([(start_node, [start_node.position])])
    visited = set()
    visited.add(start_node.id)

    while queue:
        current_node, path = queue.popleft()

        if target_condition_func(current_node):
            return current_node, path

        for neighbor, weight, is_open in current_node.neighbours:
            if is_open and neighbor.id not in visited:
                visited.add(neighbor.id)
                new_path = path + [neighbor.position]
                queue.append((neighbor, new_path))

    return None, []