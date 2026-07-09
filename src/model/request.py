class Request:

    def __init__(self, id, origin_pos, dest_pos, n_passengers, time_limit, priority, green_preference=False):
        self.id = id
        self.origin = origin_pos
        self.destination = dest_pos
        self.n_passengers = n_passengers
        self.time_limit = time_limit
        self.priority = priority
        self.green_preference = green_preference

    def __str__(self):
        pref = " (Green) " if self.green_preference else ""
        return f"Req {self.id}: {self.n_passengers} pax -> {self.destination}{pref}"

    def __eq__(self, other):
        return self.id == other.id

    def __hash__(self):
        return hash(self.id)