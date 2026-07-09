from enum import Enum

class VehicleStatus(Enum):
    IDLE = 0
    BUSY = 1
    CHARGING = 2

class EnergyType(Enum):
    ELECTRIC = 0
    COMBUSTION = 1

class VehicleType:

    def __init__(self, name, energy_type, max_range, max_capacity, cost_per_km, charging_speed):
        self.name = name
        self.energy_type = energy_type
        self.max_range = max_range
        self.max_capacity = max_capacity
        self.cost_per_km = cost_per_km
        self.charging_speed = charging_speed

        self.velocity_m_per_min = (charging_speed * 1000) / 60 if name == "SpeedDummy" else 833

class Vehicle:

    def __init__(self, id, position, v_type, current_range, status=VehicleStatus.IDLE):
        self.id = id
        self.position = position
        self.type = v_type
        self.current_range = current_range
        self.status = status
        self.active_request = None

        self.busy_until = -1
        self.pending_destination = None
        self.pending_cost = 0

    def needs_charging(self):
        return self.current_range < (self.type.max_range * 0.2)

    def get_compatible_station_type(self):
        from model.station import StationType

        if self.type.energy_type == EnergyType.ELECTRIC:
            return StationType.CHARGING_STATION
        return StationType.GAS_STATION

    def __str__(self):
        return f"Taxi {self.id} ({self.type.name}) - {self.current_range:.1f}km range"