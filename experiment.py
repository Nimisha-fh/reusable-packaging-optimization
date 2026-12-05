"""
Experiment: do the model changes really help?

Version A: original model       (number of trucks in the model = number of parcels)
Version B: upper bound          (number of trucks in the model = FFD result)
Version C: upper bound + "no gaps" rule  y[j] >= y[j+1]

Every version solves the same instances (seeds) with the same time limit.

Run:  .venv\\Scripts\\python.exe experiment.py
"""
import csv
import math
import sys

from ortools.sat.python import cp_model

from packing import first_fit_decreasing, make_instance

N_ITEMS = 40
CAPACITY = 100
SEEDS = range(1, 11)      # 10 instances
TIME_LIMIT = 20           # seconds for each run
OUTPUT = "results_experiment.csv"

VERSIONS = {
    "A_original":    dict(use_upper_bound=False, no_gaps=False),
    "B_upper_bound": dict(use_upper_bound=True, no_gaps=False),
    "C_ub_no_gaps":  dict(use_upper_bound=True, no_gaps=True),
}


def solve(sizes, capacity, use_upper_bound, no_gaps, time_limit):
    n = len(sizes)
    max_trucks = len(first_fit_decreasing(sizes, capacity)) if use_upper_bound else n

    m = cp_model.CpModel()
    x = {(i, j): m.NewBoolVar(f"x_{i}_{j}") for i in range(n) for j in range(max_trucks)}
    y = [m.NewBoolVar(f"y_{j}") for j in range(max_trucks)]

    for i in range(n):                      # Rule 1: each parcel in exactly one truck
        m.AddExactlyOne(x[i, j] for j in range(max_trucks))
    for j in range(max_trucks):             # Rule 2: capacity
        m.Add(sum(sizes[i] * x[i, j] for i in range(n)) <= capacity * y[j])
    if no_gaps:                             # extra rule: use trucks in order
        for j in range(max_trucks - 1):
            m.Add(y[j] >= y[j + 1])

    m.Minimize(sum(y))

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit
    status = solver.Solve(m)
    found = status in (cp_model.OPTIMAL, cp_model.FEASIBLE)
    trucks = int(solver.ObjectiveValue()) if found else None
    return trucks, solver.StatusName(status), solver.WallTime()


def main(seeds, time_limit, output):
    rows = []
    with open(output, "w", newline="") as f:
        writer = csv.DictWriter(
            f, fieldnames=["seed", "version", "lower_bound", "ffd", "trucks", "status", "seconds"])
        writer.writeheader()
        for seed in seeds:
            sizes, capacity = make_instance(N_ITEMS, CAPACITY, seed)
            lower = math.ceil(sum(sizes) / capacity)
            ffd = len(first_fit_decreasing(sizes, capacity))
            for name, options in VERSIONS.items():
                trucks, status, seconds = solve(sizes, capacity, time_limit=time_limit, **options)
                row = dict(seed=seed, version=name, lower_bound=lower, ffd=ffd,
                           trucks=trucks, status=status, seconds=round(seconds, 2))
                rows.append(row)
                writer.writerow(row)
                f.flush()                   # keep results even if you stop early
                print(f"seed {seed:>2}  {name:<14} trucks={trucks}  {status:<8} {seconds:6.2f}s", flush=True)

    print("\nSUMMARY")
    print(f"{'version':<14} {'proved optimal':>15} {'average time':>13} {'total trucks':>13}")
    for name in VERSIONS:
        group = [r for r in rows if r["version"] == name]
        optimal = sum(r["status"] == "OPTIMAL" for r in group)
        average = sum(r["seconds"] for r in group) / len(group)
        total = sum(r["trucks"] for r in group if r["trucks"] is not None)
        missing = sum(r["trucks"] is None for r in group)
        note = f"  ({missing} without solution)" if missing else ""
        print(f"{name:<14} {optimal:>9} of {len(group):<2} {average:>12.2f}s {total:>13}{note}")
    print(f"\nSaved {output}")


if __name__ == "__main__":
    # optional quick test:  experiment.py <number_of_seeds> <time_limit> <output_file>
    if len(sys.argv) == 4:
        main(range(1, int(sys.argv[1]) + 1), float(sys.argv[2]), sys.argv[3])
    else:
        main(SEEDS, TIME_LIMIT, OUTPUT)
