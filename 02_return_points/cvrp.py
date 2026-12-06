"""
CVRP: a van starts at a depot, collects returned packages at 12 return points
and must not carry more than CAPACITY packages per trip.
Compares a simple greedy plan with the OR-Tools routing solver.
Run: python cvrp.py
"""
import math
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ortools.constraint_solver import pywrapcp, routing_enums_pb2

N_POINTS, CAPACITY, SEED = 12, 20, 1


def make_instance(seed=SEED):
    rng = random.Random(seed)
    depot = (5.0, 5.0)
    points = [(rng.uniform(0, 10), rng.uniform(0, 10)) for _ in range(N_POINTS)]
    packages = [rng.randint(3, 9) for _ in range(N_POINTS)]
    return depot, points, packages


def route_length(route, coords):
    """route = list of point indices; the van starts and ends at the depot (coords[0])."""
    path = [0] + route + [0]
    return sum(math.dist(coords[a], coords[b]) for a, b in zip(path, path[1:]))


def greedy(coords, demand):
    """Nearest neighbour: go to the closest unvisited point that still fits; else return and start a new trip."""
    todo = set(range(1, len(coords)))
    trips = []
    while todo:
        trip, load, here = [], 0, 0
        while True:
            fits = [i for i in todo if load + demand[i] <= CAPACITY]
            if not fits:
                break
            nxt = min(fits, key=lambda i: math.dist(coords[here], coords[i]))
            trip.append(nxt)
            load += demand[nxt]
            todo.remove(nxt)
            here = nxt
        trips.append(trip)
    return trips


def solve_ortools(coords, demand, seconds=5):
    n = len(coords)
    dist = [[round(100 * math.dist(coords[a], coords[b])) for b in range(n)] for a in range(n)]
    max_trips = n - 1                                   # never need more trips than points
    manager = pywrapcp.RoutingIndexManager(n, max_trips, 0)
    routing = pywrapcp.RoutingModel(manager)
    transit = routing.RegisterTransitCallback(
        lambda a, b: dist[manager.IndexToNode(a)][manager.IndexToNode(b)])
    routing.SetArcCostEvaluatorOfAllVehicles(transit)
    load = routing.RegisterUnaryTransitCallback(lambda a: demand[manager.IndexToNode(a)])
    routing.AddDimensionWithVehicleCapacity(load, 0, [CAPACITY] * max_trips, True, "Load")
    params = pywrapcp.DefaultRoutingSearchParameters()
    params.first_solution_strategy = routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    params.local_search_metaheuristic = routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    params.time_limit.seconds = seconds
    sol = routing.SolveWithParameters(params)
    trips = []
    for v in range(max_trips):
        idx, trip = routing.Start(v), []
        while not routing.IsEnd(idx):
            node = manager.IndexToNode(idx)
            if node != 0:
                trip.append(node)
            idx = sol.Value(routing.NextVar(idx))
        if trip:
            trips.append(trip)
    return trips


def draw(coords, demand, trips, title, filename):
    fig, ax = plt.subplots(figsize=(7, 7))
    colors = plt.cm.tab10.colors
    for k, trip in enumerate(trips):
        path = [0] + trip + [0]
        xs, ys = zip(*[coords[i] for i in path])
        ax.plot(xs, ys, "-o", color=colors[k % 10], label=f"trip {k + 1}: {sum(demand[i] for i in trip)} packages")
    for i, (cx, cy) in enumerate(coords[1:], start=1):
        ax.annotate(f"{i}:{demand[i]}", (cx, cy), textcoords="offset points", xytext=(5, 5), fontsize=8)
    ax.scatter(*coords[0], marker="s", s=140, c="black", zorder=5, label="depot")
    ax.set_title(title)
    ax.legend(fontsize=8, loc="upper right")
    ax.set_aspect("equal")
    fig.savefig(filename, dpi=130, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    depot, points, packages = make_instance()
    coords = [depot] + points
    demand = [0] + packages
    lower = math.ceil(sum(demand) / CAPACITY)
    print(f"{N_POINTS} points, {sum(demand)} packages, capacity {CAPACITY} -> at least {lower} trips")
    for name, trips in [("greedy", greedy(coords, demand)), ("ortools", solve_ortools(coords, demand))]:
        assert sorted(i for t in trips for i in t) == list(range(1, len(coords)))   # everyone visited once
        assert all(sum(demand[i] for i in t) <= CAPACITY for t in trips)            # capacity respected
        total = sum(route_length(t, coords) for t in trips)
        print(f"{name:<8} trips={len(trips)}  total distance={total:.1f} km  routes={trips}")
        draw(coords, demand, trips, f"{name}: {len(trips)} trips, {total:.1f} km", f"routes_{name}.png")
