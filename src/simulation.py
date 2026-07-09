import math
import random
from model.request import Request
from model.vehicle import VehicleStatus, EnergyType
from algorithms.uninformed.bfs import bfs_find_nearest


class SimulationManager:
    def __init__(self, state, algo_func, algo_name):
        self.state = state
        self.algo_func = algo_func
        self.algo_name = algo_name

        self.GREEN_REQUEST_PROBABILITY = 0.3

        self.total_kms = 0
        self.empty_kms = 0
        self.co2_emissions = 0
        self.completed_requests = 0
        self.expired_requests = 0

        self.total_busy_ticks = 0
        self.total_cost_euros = 0.0
        self.wait_times = []

        self.request_counter = len(state.requests)
        self.all_node_positions = list(state.graph.nodes.keys())

    def generate_random_request(self, current_time):
        if random.random() < 0.7:
            origin = random.choice(self.all_node_positions)
            dest = random.choice(self.all_node_positions)

            while origin == dest:
                dest = random.choice(self.all_node_positions)

            self.request_counter += 1

            is_green = random.random() < self.GREEN_REQUEST_PROBABILITY
            priority_val = random.choice([1, 2])
            passengers_val = random.randint(1, 4)

            new_req = Request(
                id=self.request_counter,
                origin_pos=origin,
                dest_pos=dest,
                n_passengers=passengers_val,
                time_limit=current_time + 10,
                priority=priority_val,
                green_preference=is_green
            )
            self.state.requests.append(new_req)

            passenger_text = "Passenger" if passengers_val == 1 else "Passengers"
            prio_text = "🔥 Priority" if priority_val > 1 else "Normal"
            green_text = "🌿 Green" if is_green else "Standard"
            print(f"🆕 [T={current_time}] New Request #{new_req.id}: [{prio_text}] [{green_text}] [{passengers_val} passengers]")

    def get_traffic_factor(self, current_time):
        if 20 <= current_time <= 40:
            return 1.5
        return 1.0

    def calculate_travel_time(self, distance_meters, traffic_factor=1.0):
        velocity = 833.0
        real_velocity = velocity / traffic_factor
        minutes = math.ceil(distance_meters / real_velocity)
        return max(1, minutes)

    def update_fleet_status(self, current_time):
        for v in self.state.vehicles:
            if v.status != VehicleStatus.IDLE:
                if v.busy_until != -1 and v.busy_until <= current_time:

                    print(f"🔓 [T={current_time}] Vehicle {v.id} became available at {v.pending_destination}.")

                    if v.pending_destination:
                        v.position = v.pending_destination

                    v.current_range -= v.pending_cost
                    self.total_kms += v.pending_cost

                    trip_cost = v.pending_cost * v.type.cost_per_km
                    self.total_cost_euros += trip_cost

                    if v.status == VehicleStatus.CHARGING:
                        v.current_range = v.type.max_range
                        print(f"   🔋 Full capacity: {v.current_range} km.")

                    v.status = VehicleStatus.IDLE
                    v.busy_until = -1
                    v.pending_destination = None
                    v.pending_cost = 0
                    v.active_request = None
                    if hasattr(v, 'pickup_arrival_time'):
                        del v.pickup_arrival_time

    def handle_refueling(self, vehicle, current_time):
        target_type = vehicle.get_compatible_station_type()

        def is_compatible_station(node):
            for s in self.state.stations:
                if s.position == node.position and s.type == target_type:
                    return True
            return False

        station_node, _ = bfs_find_nearest(self.state.graph, vehicle.position, is_compatible_station)

        if station_node:
            path, dist_m = self.algo_func(self.state.graph, vehicle.position, station_node.position)

            if path:
                traffic = self.get_traffic_factor(current_time)
                travel_time = self.calculate_travel_time(dist_m, traffic)

                speed = getattr(vehicle.type, 'charging_speed', 5)
                needed = vehicle.type.max_range - vehicle.current_range
                charge_time = math.ceil(needed / speed)

                total_time = travel_time + charge_time

                vehicle.status = VehicleStatus.CHARGING
                vehicle.busy_until = current_time + total_time
                vehicle.pending_destination = station_node.position
                vehicle.pending_cost = dist_m / 1000.0

                vehicle.animation_path = path
                vehicle.animation_start_time = current_time
                vehicle.animation_duration = travel_time

                self.empty_kms += vehicle.pending_cost
                if vehicle.type.energy_type == EnergyType.COMBUSTION:
                    self.co2_emissions += vehicle.pending_cost * 120

                print(f"🔌 [T={current_time}] Vehicle {vehicle.id} will refuel/recharge. Busy for {total_time} min.")
                return True
        return False

    def process_queue(self, current_time):
        self.update_fleet_status(current_time)

        traffic_factor = self.get_traffic_factor(current_time)
        if traffic_factor > 1.0:
            print(f"🚦 [T={current_time}] Intense traffic! Factor: {traffic_factor}x")

        for req in list(self.state.requests):
            if req.time_limit <= current_time:
                print(f"💀 [T={current_time}] Request {req.id} EXPIRED")
                self.state.requests.remove(req)
                self.expired_requests += 1

        busy_count = sum(1 for v in self.state.vehicles if v.status != VehicleStatus.IDLE)
        self.total_busy_ticks += busy_count

        if not self.state.requests:
            return

        self.state.requests.sort(key=lambda r: r.priority, reverse=True)

        for req in list(self.state.requests):
            best_taxi = None
            best_metric = float('inf')
            best_total_time = 0
            best_total_dist_km = 0
            best_pickup_dist_km = 0
            best_pickup_time = 0

            available_taxis = [v for v in self.state.vehicles if v.status == VehicleStatus.IDLE]

            for taxi in available_taxis:
                if taxi.type.max_capacity < req.n_passengers:
                    continue

                if taxi.needs_charging():
                    if self.handle_refueling(taxi, current_time):
                        continue
                    else:
                        continue

                if req.green_preference and taxi.type.energy_type != EnergyType.ELECTRIC:
                    continue

                path_pickup, dist_pickup = self.algo_func(self.state.graph, taxi.position, req.origin)

                if path_pickup:
                    path_trip, dist_trip = self.algo_func(self.state.graph, req.origin, req.destination)

                    if path_trip:
                        total_dist = dist_pickup + dist_trip

                        if taxi.current_range >= (total_dist / 1000.0):
                            if total_dist < best_metric:
                                best_metric = total_dist
                                best_taxi = taxi
                                best_total_dist_km = total_dist / 1000.0
                                best_pickup_dist_km = dist_pickup / 1000.0

                                time_pickup = self.calculate_travel_time(dist_pickup, traffic_factor)
                                time_trip = self.calculate_travel_time(dist_trip, traffic_factor)
                                best_total_time = time_pickup + time_trip
                                best_pickup_time = time_pickup

            if best_taxi:
                print(f"🚕 [T={current_time}] Taxi {best_taxi.id} accepted Request {req.id}")

                best_taxi.status = VehicleStatus.BUSY
                best_taxi.busy_until = current_time + best_total_time
                best_taxi.pending_destination = req.destination
                best_taxi.pending_cost = best_total_dist_km
                best_taxi.active_request = req

                best_taxi.pickup_arrival_time = current_time + best_pickup_time

                full_path = []
                if path_pickup: full_path += path_pickup
                if path_trip: full_path += path_trip[1:]

                best_taxi.animation_path = full_path
                best_taxi.animation_start_time = current_time
                best_taxi.animation_duration = best_total_time

                self.wait_times.append(best_pickup_time)
                self.empty_kms += best_pickup_dist_km

                if best_taxi.type.energy_type == EnergyType.COMBUSTION:
                    self.co2_emissions += best_total_dist_km * 120

                self.state.requests.remove(req)
                self.completed_requests += 1