"""
Return reward game (Stackelberg): the company chooses a reward R first,
then every customer decides whether to return the package.

 - customer returns   if  R > effort
 - company profit  =  (number of returns) * (SAVING - R)

Synthetic data: efforts are random numbers between 0 and 3 euro.
Run: python reward_game.py
"""
import random

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N_CUSTOMERS = 1000
SAVING = 3.0          # euro the company saves per returned package
MAX_EFFORT = 3.0      # efforts are uniform between 0 and 3
SEED = 1


def make_efforts(n=N_CUSTOMERS, seed=SEED):
    rng = random.Random(seed)
    return [rng.uniform(0, MAX_EFFORT) for _ in range(n)]


def outcome(reward, efforts):
    """What happens for a given reward: (number of returns, company profit)."""
    returns = sum(1 for e in efforts if reward > e)      # customers react
    return returns, returns * (SAVING - reward)


def best_reward(efforts, step=0.01):
    """The company tries rewards 0.00, 0.01, ... up to SAVING and keeps the best."""
    best = (0.0, 0, 0.0)
    for k in range(int(SAVING / step) + 1):
        reward = round(k * step, 2)
        returns, profit = outcome(reward, efforts)
        if profit > best[2]:
            best = (reward, returns, profit)
    return best


if __name__ == "__main__":
    efforts = make_efforts()
    print(f"{N_CUSTOMERS} customers, saving per return = {SAVING} euro\n")
    print(f"{'reward R':>9} {'returns':>8} {'return rate':>12} {'profit':>9}")
    for reward in [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]:
        returns, profit = outcome(reward, efforts)
        print(f"{reward:>9.2f} {returns:>8} {returns / N_CUSTOMERS:>11.0%} {profit:>9.1f}")

    reward, returns, profit = best_reward(efforts)
    print(f"\nBest reward found: {reward:.2f} euro -> {returns} returns "
          f"({returns / N_CUSTOMERS:.0%}), profit {profit:.1f} euro")

    # check with maths: efforts uniform on [0, 3] -> share returning = R/3
    # profit per customer = (R/3) * (3 - R), largest at R = 1.5 -> 0.75 per customer
    print(f"Maths check: best R = {SAVING / 2:.2f}, profit about {0.75 * N_CUSTOMERS:.0f} euro")

    rewards = [k / 100 for k in range(0, int(SAVING * 100) + 1)]
    profits = [outcome(r, efforts)[1] for r in rewards]
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(rewards, profits)
    ax.axvline(reward, color="tab:red", linestyle="--", label=f"best reward {reward:.2f}")
    ax.set_xlabel("reward R (euro per returned package)")
    ax.set_ylabel("company profit (euro)")
    ax.set_title("Too low: few returns. Too high: no profit left.")
    ax.legend()
    fig.savefig("profit_curve.png", dpi=130, bbox_inches="tight")
    print("Saved profit_curve.png")
