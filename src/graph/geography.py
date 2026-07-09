from graph.graph import Graph
from graph.position import Position
import osmnx as ox

def load_map_data_to_graph(place_name):
    print(f"Loading map from: {place_name}...")

    G = ox.graph_from_place(place_name, network_type="drive")

    my_graph = Graph()

    osm_id_to_internal_id = {}
    osm_id_to_position = {}

    current_id = 0

    for osm_id, data in G.nodes(data=True):
        position = Position(data['x'], data['y'])
        my_graph.add_node(position, current_id)
        osm_id_to_internal_id[osm_id] = current_id
        osm_id_to_position[osm_id] = position

        current_id += 1

    for u, v, data in G.edges(data=True):
        if u in osm_id_to_position and v in osm_id_to_position:
            pos1 = osm_id_to_position[u]
            pos2 = osm_id_to_position[v]

            weight = data.get('length', 1)

            my_graph.add_edge(pos1, pos2, weight=weight)

    print(f"Map loaded: {len(my_graph.nodes)} nodes created.")
    return my_graph