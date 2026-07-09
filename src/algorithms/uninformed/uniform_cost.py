import heapq

def ucs_path(graph, start_pos, end_pos):
    start_node = graph.nodes.get(start_pos)
    end_node = graph.nodes.get(end_pos)
    if not start_node or not end_node: return None, 0

    pq = [(0, start_node.id, start_node, [start_pos])]
    visited_costs = {}

    while pq:
        cost, _, current, path = heapq.heappop(pq)

        if current.id == end_node.id:
            return path, cost

        if current.id in visited_costs and visited_costs[current.id] <= cost:
            continue
        visited_costs[current.id] = cost

        for neighbor, weight, _ in current.neighbours:
            new_cost = cost + weight
            if neighbor.id not in visited_costs or new_cost < visited_costs[neighbor.id]:
                heapq.heappush(pq, (new_cost, neighbor.id, neighbor, path + [neighbor.position]))
    return None, 0