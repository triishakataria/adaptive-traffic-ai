import json
import random
import networkx as nx
from traffic_model import train_model, predict_speed

def build_city_and_simulate(hour=18, day_of_week=2, rain=0):
    model, mae = train_model()
    random.seed(7)

    # 4x4 city grid (nodes "0,0" to "3,3")
    G = nx.Graph()
    nodes = []
    for r in range(4):
        for c in range(4):
            node_id = f"{r},{c}"
            nodes.append({"id": node_id, "r": r, "c": c})
            G.add_node(node_id, pos=(c, r))

    edges_out = []
    for r in range(4):
        for c in range(4):
            u = f"{r},{c}"
            for dr, dc in [(0, 1), (1, 0)]:
                nr, nc = r + dr, c + dc
                if nr < 4 and nc < 4:
                    v = f"{nr},{nc}"
                    dist_km = round(random.uniform(0.8, 1.5), 2)
                    density = round(random.uniform(0.35, 0.95), 2)
                    pred_speed = round(predict_speed(model, hour, day_of_week, rain, density), 2)
                    travel_time_min = round((dist_km / pred_speed) * 60, 2)

                    G.add_edge(u, v, distance=dist_km, density=density, speed=pred_speed, weight=travel_time_min)
                    edges_out.append({
                        "u": u, "v": v, "dist_km": dist_km,
                        "density": density, "speed": pred_speed,
                        "time_min": travel_time_min
                    })

    start, end = "0,0", "3,3"  # Hospital -> Emergency Site

    # 1. Static route (shortest distance only, ignores predicted congestion)
    static_path = nx.shortest_path(G, start, end, weight="distance")
    static_drive_time = sum(G[u][v]["weight"] for u, v in zip(static_path[:-1], static_path[1:]))
    static_signal_delay = (len(static_path) - 2) * 1.1  # ~1.1 min avg red-light delay per junction
    static_total_min = round(static_drive_time + static_signal_delay, 2)

    # 2. AI Adaptive route (A* using ML-predicted travel time + Green Corridor)
    def heuristic(a, b):
        ar, ac = map(int, a.split(","))
        br, bc = map(int, b.split(","))
        return ((abs(ar - br) + abs(ac - bc)) * 0.8 / 50.0) * 60

    ai_path = nx.astar_path(G, start, end, heuristic=heuristic, weight="weight")
    ai_drive_time = sum(G[u][v]["weight"] for u, v in zip(ai_path[:-1], ai_path[1:]))
    green_corridor_delay = (len(ai_path) - 2) * 0.15  # signals preempted to green
    ai_total_min = round(ai_drive_time + green_corridor_delay, 2)

    time_saved = round(static_total_min - ai_total_min, 2)
    pct_saved = round((time_saved / static_total_min) * 100, 1)

    output = {
        "scenario": {"hour": hour, "day_of_week": day_of_week, "rain": rain, "model_mae_kmph": mae},
        "nodes": nodes,
        "edges": edges_out,
        "start": start,
        "end": end,
        "static_path": static_path,
        "ai_path": ai_path,
        "metrics": {
            "static_evtt_min": static_total_min,
            "ai_evtt_min": ai_total_min,
            "time_saved_min": time_saved,
            "pct_saved": pct_saved
        }
    }

    with open("simulation_out.json", "w") as f:
        json.dump(output, f, indent=2)
    print(f"Done! Static: {static_total_min} min | AI Green Corridor: {ai_total_min} min (Saved {pct_saved}%)")

if __name__ == "__main__":
    build_city_and_simulate(hour=18, day_of_week=2, rain=1)