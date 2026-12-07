# Project 2: return points and collection routes

Two small optimisation models for a reverse-logistics setting in which customers return reusable packages:

1. **Where should return points be opened?** (p-median problem, solved exactly as a MILP with OR-Tools CP-SAT)
2. **In which trips should a van collect the returned packages?** (capacitated vehicle routing problem, CVRP, solved with the OR-Tools routing solver and compared with a greedy heuristic)

All data is **synthetic** (random points on a 10 x 10 km map). Nothing here comes from a real company or real customers.

## Files
| File | Content |
|---|---|
| `pmedian_small.py` | 6 customers on a line, open p = 2 points; the optimum (B and E, 4 km) can be checked by hand |
| `pmedian_map.py` | 30 customers and 10 possible sites on a 2D map; solves p = 1..8, draws `map_p3.png` and `distance_vs_p.png` |
| `cvrp.py` | 12 return points, van capacity 20; greedy plan versus OR-Tools routing; draws `routes_greedy.png` and `routes_ortools.png` |
| `show_cvrp.py` | prints the data, every greedy decision and the final trips step by step |

## Model 1: p-median
Binary variables: `y[j] = 1` if site `j` is open, `x[i,j] = 1` if customer `i` is assigned to site `j`.

Minimise the total distance `sum d[i][j] * x[i,j]` subject to
1. each customer is assigned to exactly one site,
2. a customer can only use an open site (`x[i,j] <= y[j]`),
3. exactly `p` sites are open.

Distances are multiplied by 100 and rounded, because CP-SAT needs integers.

**Result (seed 1, all runs proved optimal):**

| p | total distance (km) |
|---|---|
| 1 | 118.8 |
| 2 | 91.2 |
| 3 | 77.0 |
| 4 | 71.9 |
| 5 | 67.2 |
| 6 | 64.6 |
| 7 | 62.2 |
| 8 | 60.7 |

The first extra return points save a lot of distance (p = 1 to 2: 27.6 km), later ones very little (p = 3 to 4: 5.1 km).

![map with 3 return points](map_p3.png)

## Model 2: collection routes (CVRP)
The van starts at a depot, visits every return point exactly once in some trip and must not carry more than 20 packages per trip. Two planners are compared:
- **Greedy:** always drive to the nearest point that still fits, start a new trip when nothing fits.
- **OR-Tools routing:** first solution `PATH_CHEAPEST_ARC`, then guided local search for 5 seconds.

**Result (one random instance, 69 packages, lower bound ceil(69/20) = 4 trips):**

| Planner | Trips | Total distance |
|---|---|---|
| Greedy | 4 | 63.2 km |
| OR-Tools routing | 4 | 54.6 km |

![OR-Tools routes](routes_ortools.png)

### Own MILP model for the routes (`cvrp_milp.py`)
To check the library result, I wrote my own model with OR-Tools CP-SAT:
- **Arc variables** `x[i,j]` = 1 if the van drives directly from point i to point j (depot = 0).
- **Rule 1:** every return point has exactly one arrow in and one arrow out.
- **Load counter** `u[j]` with `u[j] >= u[i] + packages[j]` whenever arrow i -> j is used, and `u <= 20`. One rule removes loops that do not pass the depot and enforces the capacity.
- Objective: minimise total distance (distances rounded to 0.01 km for integer arithmetic).

`load_counter_demo.py` is a small step-by-step dry run of the counter for a good route and a loop.

**Result (same generator, different numbers of points):**

| Points | Greedy | OR-Tools routing | Own MILP | MILP status | MILP time |
|---|---|---|---|---|---|
| 6 | 32.1 | 32.1 | 32.0 | OPTIMAL | 0.0 s |
| 8 | 41.7 | 37.7 | 37.7 | OPTIMAL | 0.0 s |
| 10 | 56.5 | 47.2 | 47.2 | OPTIMAL | 0.2 s |
| 12 | 63.2 | 54.6 | 54.6 | OPTIMAL | 1.0 s |

For the 12-point instance the model proves that 54.6 km is the shortest possible plan (for distances rounded to 0.01 km). The 6-point difference (32.1 vs 32.0) is below 0.1 km; I did not investigate it further (the MILP objective uses distances rounded to 0.01 km, the routing table uses the exact route length).

### Local search written by hand (`local_search.py`)
To see what the routing library does inside, I wrote a simple local search. Starting from the greedy plan, it tries small changes (move a point to another place or trip, swap two points, reverse a part of a trip) and keeps the best change as long as the total distance gets shorter and no trip exceeds 20 packages. It stops at a local optimum. A second version restarts from 30 random plans and keeps the best.

On the 12-point instance of this README it improved the greedy plan from 63.2 km to 54.6 km in 5 kept changes. Over 10 random synthetic instances with 12 points each (the exact optimum from `cvrp_milp.py` is known for all of them):

| Method | Average km | Above exact optimum |
|---|---|---|
| Greedy | 58.4 | +21.7 % |
| Local search from the greedy plan | 49.9 | +4.1 % |
| Local search, 30 random restarts | 48.0 | +0.0 % |
| OR-Tools routing (3 s) | 48.0 | +0.0 % |
| Own MILP (proven optimum) | 48.0 | |

With restarts, the local search reached the optimal plan in 10 of 10 instances (one instance differs by 0.02 km only because the MILP rounds distances to 0.01 km). Limits: 12 points only, synthetic data, one fixed set of moves; results for large instances are not tested.

## Limitations
- Synthetic, small instances. The results show how the methods work, not how a real network behaves.
- The CVRP comparison uses **one** instance and one run. Conclusions about "better than greedy" would need many instances.
- The OR-Tools routing solver is a heuristic with a time limit and gives no proof. The proof for 54.6 km comes from my own MILP (`cvrp_milp.py`), and only for these instances of up to 12 points. Exact models like this get slow quickly when the number of points grows, so larger problems need heuristics.
- Customers are assigned to their nearest open site by the model; no customer behaviour (will they actually return the package?) is modelled yet.

## Run (Windows)
From the repository root, with the environment from the main README:

    cd 02_return_points
    ..\.venv\Scripts\python.exe pmedian_small.py
    ..\.venv\Scripts\python.exe pmedian_map.py
    ..\.venv\Scripts\python.exe cvrp.py
    ..\.venv\Scripts\python.exe show_cvrp.py
    ..\.venv\Scripts\python.exe cvrp_milp.py
    ..\.venv\Scripts\python.exe load_counter_demo.py
    ..\.venv\Scripts\python.exe local_search.py
