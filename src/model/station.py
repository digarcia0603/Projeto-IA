from enum import Enum

class StationType(Enum):
    CHARGING_STATION = 0
    GAS_STATION = 1

class Station:

    def __init__(self, id, position, s_type):
        self.id = id
        self.position = position
        self.type = s_type

    def __str__(self):
        return f"Station {self.id} ({self.type.name}) at {self.position}"