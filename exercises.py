"""
Project 1 - Exercises (run after packing.py works)

Exercise 1: 20 random instances -> how often does First-Fit Decreasing (FFD)
            match the exact model?
Exercise 2: Scaling -> how does the exact model's solving time grow with size?
Exercise 3: Fixed-size boxes vs adaptable-size packages (the RELABEL idea):
            how many trucks do we save if parcels can adapt to their content?

Run:  .venv\\Scripts\\python.exe exercises.py
Outputs: results_ex1.csv, results_ex2.csv, results_ex3.csv, scaling.png
"""
import csv
import math
import time

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from packing import first_fit_decreasing, make_instance, solve_exact

CAPACITY = 100


def exercise_1(n_items=40, n_instances=20, time_limit=10):
    rows = []
    for seed in range(1, n_instances + 1):
        sizes, cap = make_instance(n_items, CAPACITY, seed)
        lb = math.ceil(sum(sizes) / cap)
        ffd = len(first_fit_decreasing(sizes, cap))
        plan, status, solver = solve_exact(sizes, cap, time_limit)
        exact = len(plan) if plan else None
        rows.append(dict(seed=seed, lower_bound=lb, ffd=ffd, exact=exact,
                         status=solver.StatusName(status)))
    with open("results_ex1.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    worse = sum(1 for r in rows if r["exact"] is not None and r["ffd"] > r["exact"])
    print(f"[Ex1] {n_instances} instances with {n_items} parcels:")
    print(f"      FFD matched the exact model in {n_instances - worse}/{n_instances} cases; "
          f"FFD used more trucks in {worse} case(s).")
    return rows


def exercise_2(sizes_list=(20, 40, 60, 80, 100, 150), time_limit=20):
    rows = []
    for n in sizes_list:
        items, cap = make_instance(n, CAPACITY, seed=1)
        t0 = time.time()
        ffd = len(first_fit_decreasing(items, cap))
        t_ffd = time.time() - t0
        t0 = time.time()
        plan, status, solver = solve_exact(items, cap, time_limit)
        t_exact = time.time() - t0
        rows.append(dict(n_items=n, ffd_trucks=ffd,
                         exact_trucks=len(plan) if plan else None,
                         ffd_seconds=round(t_ffd, 4), exact_seconds=round(t_exact, 2),
                         status=solver.StatusName(status)))
        print(f"[Ex2] n={n:>3}  FFD={ffd:>3} trucks ({t_ffd:.3f}s)   "
              f"exact={len(plan) if plan else '-':>3} trucks ({t_exact:.1f}s, {solver.StatusName(status)})")
    with open("results_ex2.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    plt.figure(figsize=(6, 4))
    plt.plot([r["n_items"] for r in rows], [r["exact_seconds"] for r in rows], "o-", label="Exact model")
    plt.plot([r["n_items"] for r in rows], [r["ffd_seconds"] for r in rows], "s-", label="First-Fit Decreasing")
    plt.xlabel("Number of parcels")
    plt.ylabel("Solving time (s)")
    plt.title("Solving time vs. instance size")
    plt.legend()
    plt.tight_layout()
    plt.savefig("scaling.png", dpi=150)
    print("      Saved scaling.png")
    return rows


def round_up_to_box(size, box_sizes=(20, 40, 60)):
    """Fixed-size boxes: a parcel must use the smallest box that fits it."""
    for b in box_sizes:
        if size <= b:
            return b
    return box_sizes[-1]


def exercise_3(n_items=60, n_instances=20):
    rows = []
    for seed in range(1, n_instances + 1):
        sizes, cap = make_instance(n_items, CAPACITY, seed)
        fixed = [round_up_to_box(s) for s in sizes]
        flex_trucks = len(first_fit_decreasing(sizes, cap))
        fixed_trucks = len(first_fit_decreasing(fixed, cap))
        rows.append(dict(seed=seed, flexible=flex_trucks, fixed=fixed_trucks,
                         saved=fixed_trucks - flex_trucks,
                         saved_pct=round(100 * (fixed_trucks - flex_trucks) / fixed_trucks, 1)))
    with open("results_ex3.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    avg = sum(r["saved_pct"] for r in rows) / len(rows)
    print(f"[Ex3] Fixed-size boxes (20/40/60) vs adaptable size, {n_items} parcels, {n_instances} instances:")
    print(f"      Adaptable-size packages needed on average {avg:.1f}% fewer trucks.")
    return rows


if __name__ == "__main__":
    exercise_1()
    print()
    exercise_2()
    print()
    exercise_3()
