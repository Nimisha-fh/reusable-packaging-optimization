"""
Shows everything in the CVRP example, step by step.
Run: python show_cvrp.py
"""
import math

from cvrp import CAPACITY, greedy, make_instance, route_length, solve_ortools

depot, points, packages = make_instance()
coords = [depot] + points
demand = [0] + packages

print("=" * 60)
print("1. THE DATA (made-up, random)")
print("=" * 60)
print(f"Depot at {depot}.  Van capacity = {CAPACITY} packages.\n")
print(f"{'point':>5} {'x':>6} {'y':>6} {'packages':>9} {'km from depot':>14}")
for i in range(1, len(coords)):
    print(f"{i:>5} {coords[i][0]:>6.1f} {coords[i][1]:>6.1f} {demand[i]:>9} {math.dist(depot, coords[i]):>14.1f}")
print(f"\nTotal packages = {sum(demand)}.  {sum(demand)} / {CAPACITY} = {sum(demand) / CAPACITY:.2f}"
      f"  -> at least {math.ceil(sum(demand) / CAPACITY)} trips")

print("\n" + "=" * 60)
print("2. GREEDY, DECISION BY DECISION")
print("=" * 60)
todo = set(range(1, len(coords)))
trip_no = 0
while todo:
    trip_no += 1
    load, here = 0, 0
    print(f"\n--- Trip {trip_no}: van leaves the depot, load = 0 ---")
    while True:
        fits = [i for i in todo if load + demand[i] <= CAPACITY]
        if not fits:
            reason = "nothing fits any more" if todo else "all points done"
            print(f"  Stop: {reason}. Back to depot with load {load}.")
            break
        nxt = min(fits, key=lambda i: math.dist(coords[here], coords[i]))
        d = math.dist(coords[here], coords[nxt])
        name = "depot" if here == 0 else f"point {here}"
        print(f"  From {name:<8} -> point {nxt:<2} ({d:4.1f} km, adds {demand[nxt]} packages, "
              f"load {load} -> {load + demand[nxt]}, {len(fits)} point(s) could fit)")
        load += demand[nxt]
        todo.remove(nxt)
        here = nxt

print("\n" + "=" * 60)
print("3. FINAL PLANS")
print("=" * 60)
for name, trips in [("GREEDY", greedy(coords, demand)), ("OR-TOOLS", solve_ortools(coords, demand))]:
    print(f"\n{name}")
    total = 0
    for k, t in enumerate(trips, 1):
        length = route_length(t, coords)
        total += length
        path = "depot -> " + " -> ".join(map(str, t)) + " -> depot"
        loads = " + ".join(str(demand[i]) for i in t)
        print(f"  Trip {k}: {path}")
        print(f"          load = {loads} = {sum(demand[i] for i in t)} (max {CAPACITY}),  distance = {length:.1f} km")
    print(f"  TOTAL: {len(trips)} trips, {total:.1f} km")
print("\nPictures: routes_greedy.png and routes_ortools.png (run cvrp.py to create them)")
