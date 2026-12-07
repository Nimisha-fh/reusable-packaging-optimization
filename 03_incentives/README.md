# Project 3: return rewards, package circulation and return points

Small simulations around one question: **how can a company get reusable packages back, and what does it cost?**

Everything uses **synthetic data** and **assumed numbers**. Nothing is measured on real customers.

| Part | File | Question |
|---|---|---|
| 1 | `reward_game.py` | How high should the reward for a returned package be? |
| 2 | `circulation_sim.py` | How many packages must the company own? |
| 3 | `system_model.py` | How do the number of return points and the reward work together? |

## Part 1: reward game (Stackelberg game)
The company moves first and chooses a reward `R` per returned package. Then each customer decides.
- A customer returns the package if `R > effort` (best response).
- Each returned package saves the company `SAVING = 3` euro but costs `R`.
- Company profit = (number of returns) x (`SAVING` - `R`).

Setting: 1000 customers with efforts drawn uniformly between 0 and 3 euro (seed 1); the company tries rewards from 0.00 to 3.00 in steps of 0.01.

| Reward R | Returns | Return rate | Company profit |
|---|---|---|---|
| 0.50 | 153 | 15% | 382.5 |
| 1.00 | 316 | 32% | 632.0 |
| 1.50 | 473 | 47% | 709.5 |
| 2.00 | 646 | 65% | 646.0 |
| 2.50 | 814 | 81% | 407.0 |
| 3.00 | 1000 | 100% | 0.0 |

Best reward found: **1.65** (540 returns, profit 729.0). For efforts spread evenly between 0 and 3, the maths gives exactly 1.50 (profit about 750 for 1000 customers). The search finds 1.65 because 1000 random customers are not perfectly even and the profit curve is very flat near its top (1.50 gives 709.5, 1.65 gives 729.0).

![profit curve](profit_curve.png)

**Main message:** a higher reward brings more returns but leaves less profit per return. The best reward is neither the lowest nor the highest.

## Part 2: package circulation simulation
Packages move warehouse -> customer -> warehouse. Each day 10 orders are shipped with one package each. A shipped package comes back after 2 days with a given return rate; otherwise it is lost. If the warehouse is empty, orders cannot be shipped. 60 days, 20 random repetitions.

Smallest start stock (in steps of 5) so that at most 1% of orders are not shipped on average:

| Return rate | Packages needed at the start |
|---|---|
| 30% | 425 |
| 50% | 310 |
| 70% | 195 |
| 90% | 85 |
| 100% | 20 |

Checks: with a return rate of 100%, the 20 packages equal 10 orders per day x 2 days in transit. A hand-calculated example (start stock 30, 50% return rate) gives the expected shortage of about 90% of orders over 60 days.

A higher return rate means a much smaller fleet, so a reward can replace buying new packages.

## Part 3: return points and reward together
For p = 1 to 8 return points:
1. The p-median model of Project 2 (`../02_return_points/pmedian_map.py`) places the points and assigns each customer to the nearest open one.
2. A customer's effort is 0.50 euro per km to the nearest open return point.
3. For rewards from 0 to 3 euro (step 0.05), a customer returns the package if the reward is bigger than the effort.
4. Company cost = 5 euro per open point + rewards paid + 3 euro for each package that is not returned (replacement).

City with seed 1 (30 customers, 10 possible sites; without any returns the cost is 90 euro):

| p | Best reward | Returned | Total cost |
|---|---|---|---|
| 1 | 2.10 | 19 / 30 | 77.9 |
| 2 | 1.50 | 18 / 30 | **73.0** |
| 3 | 1.80 | 26 / 30 | 73.8 |
| 4 | 1.40 | 21 / 30 | 76.4 |
| 8 | 1.40 | 25 / 30 | 90.0 |

Over 10 random cities the cheapest plan used 3 return points in seven cities, 4 in two cities and 2 in one city (average 3.1), with rewards between 1.20 and 1.80 euro. More return points shorten the walks but each one costs money, so the best answer is a balance.

## Limitations
- Efforts, the replacement price (3 euro), the opening cost (5 euro per point), the effort per km (0.50 euro) and the circulation parameters are **assumptions**, not measured values.
- All customers follow the same simple rule (return if the reward exceeds the effort). There is no habit, no environmental motivation and no uncertainty.
- Part 3 handles one package per customer and one round. Demand over time and the circulation simulation are not merged into one run.
- Return points are chosen by minimising total distance (p-median), not by minimising the company cost directly, so the true joint optimum could differ slightly.
- Part 1 and Part 3 search a grid of rewards; no solver is used there. Results come from 1 random customer set (Part 1), 10 random cities (Part 3) and 20 repetitions (Part 2).
- Collection routes (Project 2B) are not part of this cost.

## Run (Windows)
From the repository root, with the environment from the main README:

    cd 03_incentives
    ..\.venv\Scripts\python.exe reward_game.py
    ..\.venv\Scripts\python.exe circulation_sim.py
    ..\.venv\Scripts\python.exe system_model.py
