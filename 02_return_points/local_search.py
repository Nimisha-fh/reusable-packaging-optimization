"""
Local search for the van problem (CVRP) from cvrp.py: improve a plan with small changes.

Small changes (moves) that we try:
  1. relocate: take one return point out and put it at another place (same or other trip)
  2. swap:     exchange two return points (same or other trip)
  3. reverse:  turn around a part of one trip (2-opt)
A change is kept only if the total distance gets shorter and no trip carries more than CAPACITY.
We stop when no change helps (= local optimum).
Then: restart from random plans and keep the best (idea "a" from the lesson).
Compared with greedy, OR-Tools routing and the exact model (cvrp_milp.py).
Run: python local_search.py
"""
import math
import random

import cvrp
from cvrp import CAPACITY, greedy, make_instance, route_length, solve_ortools
from cvrp_milp import solve_milp


def total(trips, coords):
    return sum(route_length(t, coords) for t in trips)


def load(trip, demand):
    return sum(demand[i] for i in trip)


def neighbours(trips, demand):
    """Yield every plan that is one small change away (only feasible ones)."""
    n_trips = len(trips)
    # 1. relocate
    for a in range(n_trips):
        for pos, p in enumerate(trips[a]):
            for b in range(n_trips + 1):                       # b == n_trips: open a new trip
                if b == a:
                    targets = range(len(trips[a]))             # other positions in the same trip
                elif b < n_trips:
                    if load(trips[b], demand) + demand[p] > CAPACITY:
                        continue
                    targets = range(len(trips[b]) + 1)
                else:
                    targets = range(1)
                for q in targets:
                    new = [list(t) for t in trips]
                    new[a].pop(pos)
                    if b == n_trips:
                        new.append([p])
                    else:
                        new[b].insert(q, p)
                    yield [t for t in new if t]
    # 2. swap two points
    flat = [(a, i) for a in range(n_trips) for i in range(len(trips[a]))]
    for x in range(len(flat)):
        for y in range(x + 1, len(flat)):
            (a, i), (b, j) = flat[x], flat[y]
            if a != b:
                if load(trips[a], demand) - demand[trips[a][i]] + demand[trips[b][j]] > CAPACITY:
                    continue
                if load(trips[b], demand) - demand[trips[b][j]] + demand[trips[a][i]] > CAPACITY:
                    continue
            new = [list(t) for t in trips]
            new[a][i], new[b][j] = new[b][j], new[a][i]
            yield new
    # 3. reverse a part of one trip
    for a in range(n_trips):
        for i in range(len(trips[a])):
            for j in range(i + 2, len(trips[a]) + 1):
                new = [list(t) for t in trips]
                new[a][i:j] = reversed(new[a][i:j])
                yield new


def local_search(trips, coords, demand, log=None):
    """Keep the best small change until nothing helps. Returns the final plan."""
    best = total(trips, coords)
    steps = 0
    while True:
        best_plan = None
        for cand in neighbours(trips, demand):
            d = total(cand, coords)
            if d < best - 1e-9:
                best, best_plan = d, cand
        if best_plan is None:
            return trips, steps                                 # local optimum
        trips = best_plan
        steps += 1
        if log is not None:
            log.append(best)


def random_plan(coords, demand, rng):
    """A random feasible plan: random order of points, new trip when the van is full."""
    order = list(range(1, len(coords)))
    rng.shuffle(order)
    trips, cur, cur_load = [], [], 0
    for p in order:
        if cur_load + demand[p] > CAPACITY:
            trips.append(cur)
            cur, cur_load = [], 0
        cur.append(p)
        cur_load += demand[p]
    trips.append(cur)
    return trips


if __name__ == "__main__":
    # Part 1: watch one run on the Project 2 instance (seed 1)
    depot, points, packages = make_instance(1)
    coords, demand = [depot] + points, [0] + packages
    start = greedy(coords, demand)
    log = [total(start, coords)]
    final, steps = local_search(start, coords, demand, log)
    print("One run, starting from the greedy plan (instance seed 1, 12 points):")
    print("  distance after each kept change:", " -> ".join(f"{d:.1f}" for d in log))
    print(f"  {steps} kept changes, local optimum {total(final, coords):.1f} km\n")

    # Part 2: 10 instances, compare methods
    print(f"{'seed':>4} {'greedy':>7} {'LS from greedy':>15} {'LS 30 restarts':>15} {'OR-Tools':>9} {'exact':>7}  (km, 12 points)")
    sums = {"g": 0, "ls": 0, "rs": 0, "or": 0, "ex": 0}
    hits = 0
    seeds = range(1, 11)
    for seed in seeds:
        depot, points, packages = make_instance(seed)
        coords, demand = [depot] + points, [0] + packages
        g = total(greedy(coords, demand), coords)
        ls = total(local_search(greedy(coords, demand), coords, demand)[0], coords)
        rng = random.Random(seed)
        rs = min(ls, *[total(local_search(random_plan(coords, demand, rng), coords, demand)[0], coords)
                       for _ in range(30)])
        orr = total(solve_ortools(coords, demand, seconds=3), coords)
        status, _, ex, _ = solve_milp(coords, demand)
        assert status == "OPTIMAL"
        print(f"{seed:>4} {g:>7.1f} {ls:>15.1f} {rs:>15.1f} {orr:>9.1f} {ex:>7.1f}", flush=True)
        for k, v in zip(sums, (g, ls, rs, orr, ex)):
            sums[k] += v
        hits += rs <= ex + 0.05
    n = len(seeds)
    print(f"{'avg':>4} {sums['g']/n:>7.1f} {sums['ls']/n:>15.1f} {sums['rs']/n:>15.1f} {sums['or']/n:>9.1f} {sums['ex']/n:>7.1f}")
    print(f"\nExtra distance above the exact optimum (average over {n} instances):")
    for name, k in (("greedy", "g"), ("local search from greedy", "ls"), ("local search, 30 restarts", "rs"), ("OR-Tools", "or")):
        print(f"  {name:<27} {100 * (sums[k] / sums['ex'] - 1):5.1f} %")
    print(f"Local search with restarts reached the exact optimum in {hits} of {n} instances.")
