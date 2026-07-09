from graph.node import Node

def manhattan_distance(p1, p2):
    pos1 = p1.position if hasattr(p1, 'position') else p1
    pos2 = p2.position if hasattr(p2, 'position') else p2

    return abs(pos1.x - pos2.x) + abs(pos1.y - pos2.y)