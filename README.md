# Optimisation models for reusable packaging in e-commerce logistics

Learning projects with **synthetic data** (OR-Tools, Python):

| Project | Folder | Topic |
|---|---|---|
| 1 | this folder (root) | 1D bin packing: how many trucks do the parcels need? |
| 2 | [`02_return_points/`](02_return_points/) | Where to open return points (p-median) and how a van collects the packages (CVRP) |
| 3 | [`03_incentives/`](03_incentives/) | Return rewards (leader-follower game), package circulation simulation, and a joint model of return points and rewards |

# Project 1: packing model for reusable packages (1D bin packing)

A learning project: pack parcels into as few trucks as possible. All data is **synthetic** (random parcel sizes 10 to 60, truck capacity 100).

## Model
- `x[i,j] = 1` if parcel `i` is in truck `j`; `y[j] = 1` if truck `j` is used
- Minimise the number of used trucks
- Each parcel is in exactly one truck; the load of a truck cannot exceed its capacity

Solved with OR-Tools CP-SAT and compared with the First-Fit Decreasing (FFD) heuristic.

## Files
| File | Content |
|---|---|
| `packing.py` | FFD and the exact model (number of trucks bounded by the FFD solution) |
| `exercises.py` | FFD vs exact, scaling, fixed vs adaptable package sizes |
| `experiment.py` | Comparison of three model versions |
| `LESSON_1_MILP_basics.md` | Study notes |

## Results

### FFD vs exact model (40 parcels, 20 instances)
FFD matched the exact model in 13 of 20 instances and used more trucks in 7.

### Scaling
With the FFD bound, 20 to 60 parcels were proven optimal in under 1 s. For 80, 100 and 150 parcels the solver returned a feasible solution but did not prove optimality within 20 s. See `scaling.png`.

### Fixed vs adaptable package sizes
Compared with fixed boxes of size 20, 40 and 60, adaptable sizes needed on average **18.2% fewer trucks** (20 instances, 60 parcels, both packed with FFD).

### Model improvement experiment
10 instances (seeds 1 to 10), 40 parcels, 20 s limit, repeated in 3 runs.

| Version | Proved optimal | Seed 2 (hard instance) | Mean time on the other 9 seeds, runs 1 / 2 / 3 |
|---|---|---|---|
| A: one truck per parcel | 27 / 30 | 0 / 3 | 0.22 / 0.78 / 0.22 s |
| B: trucks bounded by FFD | 29 / 30 | 2 / 3 | 0.11 / 0.35 / 0.08 s |
| C: B + `y[j] >= y[j+1]` | 29 / 30 | 2 / 3 | 0.11 / 0.36 / 0.09 s |

**Conclusion.** Bounding the number of trucks by the FFD solution at least halved the mean solving time on the nine easier instances in all three runs and helped on the hard one. The additional symmetry-breaking rule showed no clear further benefit.

`results_experiment.csv` contains the latest run only.

## Limitations
- Synthetic data, one dimension (volume only), no shape or weight
- Adaptable packages are assumed to fit their content perfectly
- Few repetitions on a single laptop; solving times vary between runs

## Run (Windows)

    python -m venv .venv
    .venv\Scripts\python.exe -m pip install -r requirements.txt
    .venv\Scripts\python.exe packing.py
    .venv\Scripts\python.exe exercises.py
    .venv\Scripts\python.exe experiment.py

## Notes on the development of this project
I wrote and ran the experiments and I can explain every model and result. I used an AI assistant (Claude) as a tutor while learning and for code suggestions and debugging; I reviewed, tested and adapted the code myself. All data is synthetic.
