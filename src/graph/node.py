from graph.position import Position

class Node:
    def __init__(self, position, id):
        self.id = id
        self.position = position
        self.neighbours = []
