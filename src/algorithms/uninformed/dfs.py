def dfs_path(graph, start_pos, end_pos):
    start_node = graph.nodes.get(start_pos)
    end_node = graph.nodes.get(end_pos)

    if not start_node or not end_node: return None, 0

    stack = [(start_node, [start_pos], 0)]
    visited = set()

    while stack:
        current, path, cost = stack.pop()

        if current.id == end_node.id:
            return path, cost

        if current.id not in visited:
            visited.add(current.id)
            for neighbor, weight, _ in current.neighbours:
                if neighbor.id not in visited:
                    stack.append((neighbor, path + [neighbor.position], cost + weight))

    return None, 0