import pygame
import math
from model.vehicle import VehicleStatus
from model.station import StationType
from graph.position import Position

# Cores
BLACK = (20, 20, 20)
DARK_GRAY = (40, 40, 40)
WHITE = (240, 240, 240)
GREEN = (0, 255, 100)
RED = (255, 50, 50)
BLUE = (50, 100, 255)
YELLOW = (255, 200, 0)
ORANGE = (255, 165, 0)


class SimulationUI:
    def __init__(self, state, width=1200, height=800):
        pygame.init()
        self.screen = pygame.display.set_mode((width, height))
        pygame.display.set_caption("TaxiGreen Simulator")

        self.width = width
        self.height = height

        self.sidebar_width = 250
        self.map_width = self.width - self.sidebar_width

        self.state = state
        self.font = pygame.font.SysFont("Arial", 16)
        self.legend_font = pygame.font.SysFont("Arial", 14)
        self.title_font = pygame.font.SysFont("Arial", 20, bold=True)

        all_x = [node.position.x for node in state.graph.nodes.values()]
        all_y = [node.position.y for node in state.graph.nodes.values()]
        self.min_x, self.max_x = min(all_x), max(all_x)
        self.min_y, self.max_y = min(all_y), max(all_y)
        self.padding = 40

    def to_screen_coords(self, position):
        norm_x = (position.x - self.min_x) / (self.max_x - self.min_x)
        norm_y = (position.y - self.min_y) / (self.max_y - self.min_y)

        screen_x = self.padding + norm_x * (self.map_width - 2 * self.padding)
        screen_y = self.height - (self.padding + norm_y * (self.height - 2 * self.padding))

        return int(screen_x), int(screen_y)

    def get_position_on_path(self, path, progress):
        if not path or len(path) < 2:
            return path[0] if path else Position(0, 0)
        if progress >= 1.0:
            return path[-1]

        distances = []
        total_len = 0
        for i in range(len(path) - 1):
            p1, p2 = path[i], path[i + 1]
            dist = math.sqrt((p2.x - p1.x) ** 2 + (p2.y - p1.y) ** 2)
            distances.append(dist)
            total_len += dist

        if total_len == 0: return path[0]

        target_dist = total_len * progress
        current_dist = 0

        for i, segment_len in enumerate(distances):
            if current_dist + segment_len >= target_dist:
                remain = target_dist - current_dist
                seg_progress = remain / segment_len if segment_len > 0 else 0
                p1, p2 = path[i], path[i + 1]
                x = p1.x + (p2.x - p1.x) * seg_progress
                y = p1.y + (p2.y - p1.y) * seg_progress
                return Position(x, y)
            current_dist += segment_len
        return path[-1]

    def draw_sidebar(self, sim_time, occupancy_rate):
        sidebar_rect = pygame.Rect(self.map_width, 0, self.sidebar_width, self.height)
        pygame.draw.rect(self.screen, DARK_GRAY, sidebar_rect)
        pygame.draw.line(self.screen, WHITE, (self.map_width, 0), (self.map_width, self.height), 2)

        x_start = self.map_width + 20
        y = 20

        title = self.title_font.render("Statistics", True, GREEN)
        self.screen.blit(title, (x_start, y))
        y += 40

        hud_text = [
            f"Time: {int(sim_time)} min",
            f"Occupancy Rate: {occupancy_rate:.1f}%",
            f"Pending Requests: {len(self.state.requests)}"
        ]

        for line in hud_text:
            text_surf = self.font.render(line, True, WHITE)
            self.screen.blit(text_surf, (x_start, y))
            y += 30

        y += 40
        # Legenda
        title_leg = self.title_font.render("CAPTION", True, GREEN)
        self.screen.blit(title_leg, (x_start, y))
        y += 40

        items = [
            ("Vehicle (Free)", GREEN, "circle"),
            ("Vehicle (Busy)", RED, "circle"),
            ("Vehicle (Recharging/Refuelling)", YELLOW, "circle"),
            ("Recharging Station", GREEN, "rect"),
            ("Refuelling Station", ORANGE, "rect"),
            ("Request (Green)", BLUE, "circle_small"),
            ("Request (Normal)", WHITE, "circle_small"),
            ("Trip Destiny", WHITE, "cross"),
        ]

        for text, color, shape in items:
            if shape == "circle":
                pygame.draw.circle(self.screen, color, (x_start + 10, y + 10), 8)
            elif shape == "circle_small":
                pygame.draw.circle(self.screen, color, (x_start + 10, y + 10), 5)
            elif shape == "rect":
                pygame.draw.rect(self.screen, color, (x_start + 2, y + 2, 16, 16))
            elif shape == "cross":
                cx, cy = x_start + 10, y + 10
                pygame.draw.line(self.screen, color, (cx - 6, cy - 6), (cx + 6, cy + 6), 2)
                pygame.draw.line(self.screen, color, (cx - 6, cy + 6), (cx + 6, cy - 6), 2)

            label = self.legend_font.render(text, True, WHITE)
            self.screen.blit(label, (x_start + 35, y))
            y += 35

    def draw(self, sim_time, occupancy_rate):
        self.screen.fill(BLACK)

        for node in self.state.graph.nodes.values():
            p1 = self.to_screen_coords(node.position)
            for neighbor, weight, is_open in node.neighbours:
                if is_open:
                    p2 = self.to_screen_coords(neighbor.position)
                    pygame.draw.line(self.screen, (30, 30, 30), p1, p2, 1)

        for station in self.state.stations:
            pos = self.to_screen_coords(station.position)
            color = GREEN if station.type == StationType.CHARGING_STATION else ORANGE
            pygame.draw.rect(self.screen, color, (pos[0] - 6, pos[1] - 6, 12, 12))
            text = self.font.render(f"S{station.id}", True, WHITE)
            self.screen.blit(text, (pos[0] + 8, pos[1] - 8))

        for req in self.state.requests:
            pos = self.to_screen_coords(req.origin)
            color = BLUE if req.green_preference else WHITE
            pygame.draw.circle(self.screen, color, pos, 5)
            text = self.font.render(f"P{req.id}", True, color)
            self.screen.blit(text, (pos[0] + 8, pos[1] - 8))

        for v in self.state.vehicles:
            if v.status == VehicleStatus.BUSY and v.active_request:
                req = v.active_request

                has_picked_up = False
                if hasattr(v, 'pickup_arrival_time') and sim_time >= v.pickup_arrival_time:
                    has_picked_up = True
                elif not hasattr(v, 'pickup_arrival_time'):
                    has_picked_up = True

                if not has_picked_up:
                    pos = self.to_screen_coords(req.origin)
                    color = BLUE if req.green_preference else WHITE
                    pygame.draw.circle(self.screen, color, pos, 5, 1)
                    text = self.font.render(f"P{req.id}", True, color)
                    self.screen.blit(text, (pos[0] + 8, pos[1] - 8))
                else:
                    pos = self.to_screen_coords(req.destination)
                    pygame.draw.line(self.screen, WHITE, (pos[0] - 6, pos[1] - 6), (pos[0] + 6, pos[1] + 6), 2)
                    pygame.draw.line(self.screen, WHITE, (pos[0] - 6, pos[1] + 6), (pos[0] + 6, pos[1] - 6), 2)
                    text = self.font.render(f"D{req.id}", True, WHITE)
                    self.screen.blit(text, (pos[0] + 8, pos[1] - 8))

        for vehicle in self.state.vehicles:
            draw_pos = vehicle.position
            if hasattr(vehicle, 'animation_path') and vehicle.status != VehicleStatus.IDLE:
                time_passed = sim_time - vehicle.animation_start_time
                duration = vehicle.animation_duration
                if duration > 0 and time_passed <= duration:
                    progress = time_passed / duration
                    draw_pos = self.get_position_on_path(vehicle.animation_path, progress)
                elif time_passed > duration:
                    draw_pos = vehicle.animation_path[-1]

            pos = self.to_screen_coords(draw_pos)
            color = GREEN
            if vehicle.status == VehicleStatus.CHARGING:
                color = YELLOW
            elif vehicle.status == VehicleStatus.BUSY:
                color = RED

            pygame.draw.circle(self.screen, color, pos, 8)

            info = f"T{vehicle.id}"
            text = self.font.render(info, True, color)
            text_rect = text.get_rect(center=(pos[0], pos[1] - 15))
            self.screen.blit(text, text_rect)

            range_str = f"{int(vehicle.current_range)} km"
            range_surf = self.legend_font.render(range_str, True, WHITE)
            range_rect = range_surf.get_rect(center=(pos[0], pos[1] + 15))
            self.screen.blit(range_surf, range_rect)

        self.draw_sidebar(sim_time, occupancy_rate)

        pygame.display.flip()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
        return True
