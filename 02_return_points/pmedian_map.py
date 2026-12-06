"""
p-median on a 2D map: 30 customers, 10 possible return-point sites.
1) picture for p = 3   2) total distance for p = 1..8
Run: python pmedian_map.py
"""
import math
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ortools.sat.python import cp_model

N_CUSTOMERS, N_SITES, SEED = 30, 10, 1


def make_city(seed=SEED):
    rng = random.Random(seed)
    customers = [(rng.uniform(0, 10), rng.uniform(0, 10)) for _ in range(N_CUSTOMERS)]
    sites = [(rng.uniform(0, 10), rng.uniform(0, 10)) for _ in range(N_SITES)]
    return customers, sites


def solve(customers, sites, p):
    n, k = len(customers), len(sites)
    # CP-SAT needs whole numbers, so distance in units of 10 metres (1 map unit = 1 km)
    d = [[round(100 * math.dist(c, s)) for s in sites] for c in customers]
    m = cp_model.CpModel()
    y = [m.NewBoolVar(f"y{j}") for j in range(k)]
    x = {(i, j): m.NewBoolVar(f"x{i}_{j}") for i in range(n) for j in range(k)}
    for i in range(n):
        m.AddExactlyOne(x[i, j] for j in range(k))      # Rule 1
        for j in range(k):
            m.Add(x[i, j] <= y[j])                       # Rule 2
    m.Add(sum(y) == p)                                   # Rule 3
    m.Minimize(sum(d[i][j] * x[i, j] for i in range(n) for j in range(k)))
    s = cp_model.CpSolver()
    status = s.Solve(m)
    opened = [j for j in range(k) if s.Value(y[j])]
    assign = [next(j for j in range(k) if s.Value(x[i, j])) for i in range(n)]
    return s.StatusName(status), s.ObjectiveValue() / 100, opened, assign


def draw(customers, sites, opened, assign, total, p, filename):
    fig, ax = plt.subplots(figsize=(7, 7))
    for i, j in enumerate(assign):
        ax.plot(*zip(customers[i], sites[j]), color="lightgray", zorder=1)
    ax.scatter(*zip(*customers), c="tab:blue", label="customers", zorder=2)
    closed = [s for j, s in enumerate(sites) if j not in opened]
    ax.scatter(*zip(*closed), marker="x", c="gray", s=70, label="possible site (closed)", zorder=3)
    ax.scatter(*zip(*[sites[j] for j in opened]), marker="s", c="tab:red", s=130,
               label="open return point", zorder=4)
    ax.set_title(f"p = {p} return points, total distance {total:.1f} km")
    ax.legend(loc="upper right", fontsize=8)
    ax.set_aspect("equal")
    fig.savefig(filename, dpi=130, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    customers, sites = make_city()
    print(f"{'p':>2} {'status':<8} {'total km':>9} {'avg km per customer':>20}")
    totals = []
    for p in range(1, 9):
        status, total, opened, assign = solve(customers, sites, p)
        totals.append(total)
        print(f"{p:>2} {status:<8} {total:>9.1f} {total / N_CUSTOMERS:>20.2f}")
        if p == 3:
            draw(customers, sites, opened, assign, total, p, "map_p3.png")
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(range(1, 9), totals, marker="o")
    ax.set_xlabel("number of return points p")
    ax.set_ylabel("total distance (km)")
    ax.set_title("More return points: less distance, but with diminishing gains")
    fig.savefig("distance_vs_p.png", dpi=130, bbox_inches="tight")
    print("Saved map_p3.png and distance_vs_p.png")
