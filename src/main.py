import pygame
from load_dataset import load_dataset
from simulation import SimulationManager
from ui import SimulationUI

try:
    from algorithms.uninformed.bfs import bfs_path
    from algorithms.uninformed.dfs import dfs_path
    from algorithms.uninformed.uniform_cost import ucs_path
    from algorithms.informed.greedy import greedy_path
    from algorithms.informed.a_star import a_star_path
except ImportError as e:
    print(f"⚠️ Warning: An algorithm file is still missing ({e}).")


    def dfs_path(*args):
        return [], 0


    def bfs_path(*args):
        return [], 0


    def ucs_path(*args):
        return [], 0


    def greedy_path(*args):
        return [], 0


    def a_star_path(*args):
        return [], 0

ALGORITHMS = {
    "1": ("BFS (Breadth-First Search)", bfs_path),
    "2": ("DFS (Depth-First Search)", dfs_path),
    "3": ("UCS (Uniform Cost Search)", ucs_path),
    "4": ("Greedy Search", greedy_path),
    "5": ("A* (A-Star)", a_star_path)
}


def main():
    print("\n" + "=" * 50)
    print(" 🚖 TAXI GREEN SIMULATOR")
    print("=" * 50)

    print("\nChoose the algorithm you want to use:")
    for key, (name, _) in ALGORITHMS.items():
        print(f" [{key}] {name}")

    choice = input("\nOpção > ")
    if choice not in ALGORITHMS:
        print("❌ Invalid option. Exitng...")
        return

    algo_name, algo_func = ALGORITHMS[choice]

    try:
        dataset_path = "data/dataset.json"
        state = load_dataset(dataset_path)
        print(f"🌍 World loaded: {len(state.graph.nodes)} nodes, {len(state.vehicles)} vehicles.")
    except Exception as e:
        print(f"❌ Critical error loading dataset: {e}")
        return

    sim = SimulationManager(state, algo_func, algo_name)
    ui = SimulationUI(state)
    clock = pygame.time.Clock()

    SIMULATION_DURATION = 120
    print(f"\n🚀 Starting simulation of {SIMULATION_DURATION} seconds...")

    running = True
    logic_tick = 0

    sim.generate_random_request(logic_tick)
    sim.process_queue(logic_tick)

    MS_PER_TICK = 1000
    last_update_time = pygame.time.get_ticks()
    accumulator = 0.0

    while running and logic_tick < SIMULATION_DURATION:
        running = ui.handle_events()
        if not running: break

        current_time = pygame.time.get_ticks()
        dt = current_time - last_update_time
        last_update_time = current_time

        accumulator += dt

        while accumulator >= MS_PER_TICK:
            logic_tick += 1
            accumulator -= MS_PER_TICK

            if logic_tick == 30:
                print("\n💥 WARNING: Station 101 failure! (Removed from the network)")
                state.stations = [s for s in state.stations if s.id != 101]

            sim.generate_random_request(logic_tick)
            sim.process_queue(logic_tick)

            if logic_tick >= SIMULATION_DURATION:
                break

        visual_time = logic_tick + (accumulator / MS_PER_TICK)

        current_occupancy = 0
        if sim.total_busy_ticks > 0:
            total_cap = (logic_tick + 1) * len(state.vehicles)
            current_occupancy = (sim.total_busy_ticks / total_cap) * 100

        ui.draw(visual_time, current_occupancy)

        clock.tick(60)

    if running:
        print("\n🏁 Simulation finished. Close the graphics window to see the report.")
        while running:
            running = ui.handle_events()
            clock.tick(10)

    pygame.quit()

    print("\n" + "=" * 40)
    print(" 📊 FINAL REPORT OF THE SIMULATION")
    print("=" * 40)
    print(f"Used Algorithm:        {algo_name}")
    print(f"Simulation Time:       {logic_tick} virtual minutes")
    print("-" * 40)
    print(f"✅ Completed Requests: {sim.completed_requests}")
    print(f"⏳ Pending Requests:   {len(state.requests)}")
    print(f"💀 Expired Requests:   {sim.expired_requests}")
    print("-" * 40)
    print(f"🛣️  Total Km:           {sim.total_kms:.2f} km")
    if sim.total_kms > 0:
        empty_perc = (sim.empty_kms / sim.total_kms) * 100
        print(f"⚠️  Empty Km:           {sim.empty_kms:.2f} km ({empty_perc:.1f}%)")
    print(f"💨 CO2 Emissions:      {sim.co2_emissions / 1000:.2f} kg")
    print(f"💰 Operational Cost:   {sim.total_cost_euros:.2f} €")

    total_capacity_minutes = logic_tick * len(state.vehicles)
    if total_capacity_minutes > 0:
        occupancy_rate = (sim.total_busy_ticks / total_capacity_minutes) * 100
        print(f"🚕 Occupancy Rate:     {occupancy_rate:.1f}%")

    if sim.wait_times:
        avg_wait = sum(sim.wait_times) / len(sim.wait_times)
        print(f"⏱️  Average Wait Time:  {avg_wait:.1f} min")
    else:
        print(f"⏱️  Average Wait Time:  N/A")
    print("=" * 40)


if __name__ == "__main__":
    main()