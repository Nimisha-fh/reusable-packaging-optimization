# Project 3: reward for returning reusable packages (Stackelberg game)

A small simulation of the question: **how high should a return reward be?**

The company moves first and chooses a reward `R` per returned package. Then every customer decides whether to return the package. All data is **synthetic** and the behaviour is **assumed**, not measured.

## Model
- Each customer has a personal effort `e` (the "cost" of bringing the package back).
- A customer returns the package if `R > e`.
- Each returned package saves the company `SAVING = 3` euro, but costs the reward `R`.
- Company profit = (number of returns) x (`SAVING` - `R`).
- The company knows how customers react and picks the reward with the highest profit (leader-follower logic of a Stackelberg game).

Setting: 1000 customers with efforts drawn uniformly between 0 and 3 euro (seed 1). The company tries rewards from 0.00 to 3.00 in steps of 0.01.

## Result

| Reward R | Returns | Return rate | Company profit |
|---|---|---|---|
| 0.50 | 153 | 15% | 382.5 |
| 1.00 | 316 | 32% | 632.0 |
| 1.50 | 473 | 47% | 709.5 |
| 2.00 | 646 | 65% | 646.0 |
| 2.50 | 814 | 81% | 407.0 |
| 3.00 | 1000 | 100% | 0.0 |

Best reward found by the search: **1.65** (540 returns, profit 729.0).

For efforts spread evenly between 0 and 3, the maths gives a best reward of exactly 1.50 (profit about 750 for 1000 customers). The search finds 1.65 because the 1000 random customers are not perfectly even, and the profit curve is very flat near its top (1.50 gives 709.5, 1.65 gives 729.0). Many rewards between about 1.3 and 1.9 are almost equally good.

![profit curve](profit_curve.png)

**Main message:** a higher reward brings more returns, but leaves less profit per return. The best reward is neither the lowest nor the highest.

## Limitations
- Efforts and the saving of 3 euro are assumptions. Nothing was measured on real customers.
- All customers follow the same simple rule (return if the reward exceeds the effort). There is no habit, no environmental motivation and no uncertainty.
- Efforts are not linked to the distance to a return point (Project 2) yet.
- The company's profit counts only the saving and the reward. Costs of opening return points and of collection routes (Project 2) are not included.
- One seed. A fair statement would need many random draws and their spread.
- The reward is found by trying all values on a grid; no MILP or solver is used here.

## Run (Windows)
From the repository root, with the environment from the main README:

    cd 03_incentives
    ..\.venv\Scripts\python.exe reward_game.py
