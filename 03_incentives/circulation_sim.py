"""
Package circulation simulation (synthetic).
The company owns a stock of reusable packages. Every day ORDERS orders are shipped, each with one package.
A shipped package comes back with probability RETURN_RATE after DELAY days; otherwise it is lost.
If the warehouse stock is empty, orders cannot be shipped (shortage).
Question: how many packages must the company own for a given return rate?
Run: python circulation_sim.py
"""
import random

ORDERS_PER_DAY = 10
DELAY = 2            # days until a returned package is back in the warehouse
DAYS = 60
SEEDS = range(1, 21)  # 20 repetitions, because the returns are random


def simulate(start_stock, return_rate, seed):
    rng = random.Random(seed)
    stock = start_stock
    arriving = [0] * (DAYS + DELAY + 1)         # arriving[d] = packages that come back on day d
    unfilled = 0
    for day in range(DAYS):
        stock += arriving[day]
        shipped = min(stock, ORDERS_PER_DAY)
        stock -= shipped
        unfilled += ORDERS_PER_DAY - shipped
        for _ in range(shipped):                # each shipped package returns with some probability
            if rng.random() < return_rate:
                arriving[day + DELAY] += 1
    return unfilled / (ORDERS_PER_DAY * DAYS)    # share of orders that could not be shipped


def mean_unfilled(start_stock, return_rate):
    return sum(simulate(start_stock, return_rate, s) for s in SEEDS) / len(SEEDS)


def fleet_needed(return_rate, target=0.01):
    """Smallest start stock (in steps of 5) with at most `target` unshipped orders on average."""
    stock = 0
    while mean_unfilled(stock, return_rate) > target:
        stock += 5
    return stock


if __name__ == "__main__":
    print(f"{ORDERS_PER_DAY} orders per day, return delay {DELAY} days, {DAYS} days, {len(SEEDS)} repetitions\n")
    print("Check with the hand example (start stock 30, return rate 50%):")
    print(f"  share of orders not shipped = {mean_unfilled(30, 0.5):.0%}\n")
    print(f"{'return rate':>12} {'packages needed at start':>26} {'packages bought per day (about)':>33}")
    for rate in [0.3, 0.5, 0.7, 0.9, 1.0]:
        print(f"{rate:>12.0%} {fleet_needed(rate):>26} {ORDERS_PER_DAY * (1 - rate):>33.1f}")
