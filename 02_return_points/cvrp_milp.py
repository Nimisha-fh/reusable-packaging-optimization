"""
CVRP written by hand as a model (CP-SAT), then compared with greedy and the OR-Tools routing solver.

Variables
  x[i,j] = 1 if the van drives directly from i to j   (node 0 = depot)
  u[i]   = load on the van after visiting customer i  (the "counter")
Rules
  1. each customer has exactly one arrow out and one arrow in
  2. the depot has as many arrows out as arrows in (= number of trips)
  3. if x[i,j] = 1 then u[j] >= u[i] + packages[j]   (the counter only goes up, so no loop without the depot)
  4. packages[i] <= u[i] <= CAPACITY
Goal: minimise the sum of distance[i,j] * x[i,j]
Run: python cvrp_milp.py
"""
import math

from ortools.sat.python import cp_model

import cvrp
from cvrp import CAPACITY, greedy, make_instance, route_length, solve_ortools


def solve_milp(coords, demand, time_limit=30):
    n = len(coords) - 1                                   # number of customers, node 0 is the depot
    dist = [[round(100 * math.dist(coords[a], coords[b])) for b in range(n + 1)] for a in range(n + 1)]
    m = cp_model.CpModel()
    x = {(i, j): m.NewBoolVar(f"x_{i}_{j}") for i in range(n + 1) for j in range(n + 1) if i != j}
    u = {i: m.NewIntVar(demand[i], CAPACITY, f"u_{i}") for i in range(1, n + 1)}

    for i in range(1, n + 1):                             # rule 1
        m.AddExactlyOne(x[i, j] for j in range(n + 1) if j != i)
        m.AddExactlyOne(x[j, i] for j in range(n + 1) if j != i)
    trips = m.NewIntVar(math.ceil(sum(demand) / CAPACITY), n, "trips")
    m.Add(sum(x[0, j] for j in range(1, n + 1)) == trips)  # rule 2
    m.Add(sum(x[j, 0] for j in range(1, n + 1)) == trips)
    for i in range(1, n + 1):                             # rule 3
        for j in range(1, n + 1):
            if i != j:
                m.Add(u[j] >= u[i] + demand[j]).OnlyEnforceIf(x[i, j])
    m.Minimize(sum(dist[i][j] * x[i, j] for (i, j) in x))

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit
    status = solver.Solve(m)
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return solver.StatusName(status), None, None, solver.WallTime()
    routes = []
    for j in range(1, n + 1):                             # follow the arrows from each first stop
        if solver.Value(x[0, j]):
            route, here = [j], j
            while True:
                nxt = next(k for k in range(n + 1) if k != here and solver.Value(x[here, k]))
                if nxt == 0:
                    break
                route.append(nxt)
                here = nxt
            routes.append(route)
    return solver.StatusName(status), routes, solver.ObjectiveValue() / 100, solver.WallTime()


if __name__ == "__main__":
    depot, points, packages = make_instance()
    print(f"capacity {CAPACITY}; first n return points of the Project 2 instance (synthetic)\n")
    print(f"{'n':>3} {'packages':>9} {'greedy km':>10} {'OR-Tools km':>12} {'own model km':>13} {'status':>9} {'sec':>6}")
    for n in (6, 8, 10, 12):
        coords = [depot] + points[:n]
        demand = [0] + packages[:n]
        g = sum(route_length(t, coords) for t in greedy(coords, demand))
        r = sum(route_length(t, coords) for t in solve_ortools(coords, demand, seconds=3))
        status, routes, km, sec = solve_milp(coords, demand)
        total = f"{km:>13.1f}" if km is not None else f"{'-':>13}"
        print(f"{n:>3} {sum(demand):>9} {g:>10.1f} {r:>12.1f} {total} {status:>9} {sec:>6.1f}", flush=True)
        if routes and n == 6:
            for k, t in enumerate(routes, 1):
                print(f"      own model trip {k}: depot -> {' -> '.join(map(str, t))} -> depot, "
                      f"load {sum(demand[i] for i in t)}, {route_length(t, coords):.1f} km")
