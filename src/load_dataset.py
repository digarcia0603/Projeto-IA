import json
from graph.geography import load_map_data_to_graph
from model.vehicle import Vehicle, VehicleType, EnergyType
from model.station import Station, StationType
from model.request import Request

class SimulationState:
    def __init__(self, graph, vehicles, stations, requests):
        self.graph = graph
        self.vehicles = vehicles
        self.stations = stations
        self.requests = requests

    def __str__(self):
        return f"Simulation with {len(self.graph.nodes)} nodes, {len(self.vehicles)} vehicles and {len(self.requests)} requests."

def load_dataset(file_path):
    print(f"Reading configuration from: {file_path}")
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    place_name = data['geography']
    graph = load_map_data_to_graph(place_name)

    id_to_position = {}
    for pos, node in graph.nodes.items():
        id_to_position[node.id] = node.position

    def get_pos(node_id):
        if node_id not in id_to_position:
            print(f"Warning: Node {node_id} not found in the map. Using node 0.")
            return id_to_position[0]
        return id_to_position[node_id]

    vehicles = []
    for v_data in data['vehicles']:
        v_type_data = v_data['type']
        energy_enum = EnergyType[v_type_data['energy_type']]

        v_type = VehicleType(
            name=v_type_data['name'],
            energy_type=energy_enum,
            max_range=v_type_data['max_range'],
            max_capacity=v_type_data['max_capacity'],
            cost_per_km=v_type_data['cost_per_km'],
            charging_speed=v_type_data['charging_speed']
        )

        start_pos = get_pos(v_data['start_node_id'])

        vehicle = Vehicle(
            id=v_data['id'],
            position=start_pos,
            v_type=v_type,
            current_range=v_data['current_range']
        )
        vehicles.append(vehicle)

    stations = []
    for s_data in data['stations']:
        pos = get_pos(s_data['node_id'])
        s_type = StationType[s_data['type']]
        stations.append(Station(s_data['id'], pos, s_type))

    requests = []
    for r_data in data['requests']:
        origin = get_pos(r_data['origin_node_id'])
        dest = get_pos(r_data['dest_node_id'])

        req = Request(
            id=r_data['id'],
            origin_pos=origin,
            dest_pos=dest,
            n_passengers=r_data['n_passengers'],
            time_limit=r_data['time_limit'],
            priority=r_data['priority'],
            green_preference=r_data.get('green_preference', False)
        )
        requests.append(req)

    return SimulationState(graph, vehicles, stations, requests)