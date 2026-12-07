"""
Joint model: return points (Project 2) + reward (Project 3) + replacement of lost packages (circulation idea).

For one round with one package per customer, the company chooses
  p  = number of return points (opened by the p-median model, customers go to the nearest open point)
  R  = reward per returned package
A customer's effort = EFFORT_PER_KM * distance to the nearest open return point.
A customer returns the package if R > effort.
Company cost = OPENING_COST * p + R * (returned packages) + PACKAGE_PRICE * (not returned packages)
All numbers are assumptions; data is synthetic.
Run: python system_model.py
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "02_return_points"))
from pmedian_map import make_city, solve            # p-median model of Project 2

EFFORT_PER_KM = 0.5     # euro per km walked
PACKAGE_PRICE = 3.0     # euro to replace a package that is not returned
OPENING_COST = 5.0      # euro per open return point per round
MAX_P = 8


def cost(efforts, reward, p):
    returned = sum(1 for e in efforts if reward > e)
    return OPENING_COST * p + reward * returned + PACKAGE_PRICE * (len(efforts) - returned), returned


def best_for_city(seed):
    customers, sites = make_city(seed)
    result = []
    for p in range(1, MAX_P + 1):
        _, _, opened, assign = solve(customers, sites, p)
        efforts = [EFFORT_PER_KM * math.dist(customers[i], sites[assign[i]]) for i in range(len(customers))]
        best = min(((cost(efforts, r / 100, p), r / 100) for r in range(0, 301, 5)), key=lambda t: t[0][0])
        (c, returned), reward = best
        result.append((p, reward, returned, c))
    return result, len(customers)


if __name__ == "__main__":
    rows, n = best_for_city(1)
    no_return = PACKAGE_PRICE * n
    print(f"City seed 1: {n} customers. Cost without any returns (reward 0, no points) = {no_return:.1f} euro\n")
    print(f"{'p':>2} {'best reward':>12} {'returned':>9} {'total cost':>11}")
    for p, reward, returned, c in rows:
        print(f"{p:>2} {reward:>12.2f} {returned:>6}/{n} {c:>11.1f}")
    print("\nBest p for each of 10 random cities:")
    best_ps = []
    for seed in range(1, 11):
        r, _ = best_for_city(seed)
        p, reward, returned, c = min(r, key=lambda t: t[3])
        best_ps.append(p)
        print(f"  seed {seed:>2}: p = {p}, reward = {reward:.2f}, returned {returned}/{n}, cost {c:.1f}")
    print(f"Average best p = {sum(best_ps) / len(best_ps):.1f}")
