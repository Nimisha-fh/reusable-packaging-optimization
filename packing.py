"""
Project 1 - Packing model (1D bin packing)

Idea (link to the RELABEL job): pack reusable parcels into transport units
(trucks) while minimising the number of trucks needed.

We compare:
  1. First-Fit Decreasing (FFD)  - a simple, fast heuristic
  2. MILP / CP-SAT (OR-Tools)    - an exact optimisation model

Run:  .venv\\Scripts\\python.exe packing.py
"""
import random
import time

from ortools.sat.python import cp_model


def make_instance(n_items=40, capacity=100, seed=1):
    """Random parcel sizes (volume units). Truck capacity = `capacity`."""
    rng = random.Random(seed)
    sizes = [rng.randint(10, 60) for _ in range(n_items)]
    return sizes, capacity


def first_fit_decreasing(sizes, capacity):
    """Sort big -> small, put each item into the first truck where it fits."""
    order = sorted(range(len(sizes)), key=lambda i: -sizes[i])
    trucks = []  # each truck = [remaining_capacity, [item indices]]
    for i in order:
        for t in trucks:
            if t[0] >= sizes[i]:
                t[0] -= sizes[i]
                t[1].append(i)
                break
        else:
            trucks.append([capacity - sizes[i], [i]])
    return [t[1] for t in trucks]


def solve_exact(sizes, capacity, time_limit=20):
    """
    Decision variables
      x[i, j] = 1 if item i is put in truck j
      y[j]    = 1 if truck j is used
    Objective:   minimise sum_j y[j]
    Constraints: each item in exactly one truck;
                 total size in truck j <= capacity * y[j]
    """
    n = len(sizes)
    max_trucks = len(first_fit_decreasing(sizes, capacity))  # upper bound from FFD
    m = cp_model.CpModel()
    x = {(i, j): m.NewBoolVar(f"x_{i}_{j}") for i in range(n) for j in range(max_trucks)}
    y = [m.NewBoolVar(f"y_{j}") for j in range(max_trucks)]

    for i in range(n):
        m.AddExactlyOne(x[i, j] for j in range(max_trucks))
    for j in range(max_trucks):
        m.Add(sum(sizes[i] * x[i, j] for i in range(n)) <= capacity * y[j])
    # Tested "no gaps" symmetry breaking (see experiment.py): no clear extra benefit, so it is off.
    # for j in range(max_trucks - 1):
    #     m.Add(y[j] >= y[j + 1])

    m.Minimize(sum(y))

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit
    status = solver.Solve(m)
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return None, status, solver
    plan = [[i for i in range(n) if solver.Value(x[i, j])] for j in range(max_trucks)]
    plan = [p for p in plan if p]
    return plan, status, solver


def report(name, plan, sizes, capacity, seconds):
    loads = [sum(sizes[i] for i in t) for t in plan]
    print(f"{name:<22} trucks = {len(plan):>2}   avg fill = {100*sum(loads)/(len(plan)*capacity):5.1f}%   time = {seconds:.2f}s")


if __name__ == "__main__":
    sizes, capacity = make_instance(n_items=40, capacity=100, seed=2)
    lower_bound = -(-sum(sizes) // capacity)  # ceil(total / capacity)
    print(f"{len(sizes)} parcels, total volume {sum(sizes)}, truck capacity {capacity}")
    print(f"Simple lower bound on trucks: {lower_bound}\n")

    t0 = time.time()
    ffd = first_fit_decreasing(sizes, capacity)
    report("First-Fit Decreasing", ffd, sizes, capacity, time.time() - t0)

    t0 = time.time()
    plan, status, solver = solve_exact(sizes, capacity)
    report("Exact model (CP-SAT)", plan, sizes, capacity, time.time() - t0)
    print("Solver status:", solver.StatusName(status))
