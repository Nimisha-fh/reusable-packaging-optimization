# Lesson 1 - MILP basics (read this first, ~45 min)

## 1. The three ingredients of every optimisation model
1. **Decision variables** - what we choose.   (packing: which parcel goes into which truck)
2. **Objective** - what we minimise or maximise. (packing: number of trucks)
3. **Constraints** - rules that must hold.      (packing: truck capacity, every parcel in exactly one truck)

Write any problem in this order.
variables = shift assignments, objective = coverage / preferences / fairness, constraints = working-time rules.

## 2. Tiny example by hand (knapsack)
A van can carry 10 kg. Items: A (6 kg, value 5), B (5 kg, value 4), C (4 kg, value 3). Maximise value.

- Variables: x_A, x_B, x_C in {0,1} (1 = take the item). Binary variables make it *integer*.
- Objective: max 5 x_A + 4 x_B + 3 x_C
- Constraint: 6 x_A + 5 x_B + 4 x_C <= 10

Try all 8 combinations by hand. Best is B + C (9 kg, value 7) or A + C (10 kg, value 8)? Check it.
**Exercise:** write down the answer before running any code.

## 3. LP vs MILP
- **LP**: all variables continuous (e.g. 2.5 trucks) - solved very fast.
- **MILP**: some variables must be integers/binary - much harder (NP-hard in general).
Bin packing is MILP because a parcel is either in a truck or not.

## 4. What packing.py does, line by line
- `x[i,j]`  = 1 if parcel i is in truck j   (binary)
- `y[j]`    = 1 if truck j is used           (binary)
- Every parcel in exactly one truck:  `AddExactlyOne(x[i,j] for j)`
- Capacity: `sum(size_i * x[i,j]) <= capacity * y[j]`  (if truck is unused, nothing fits)
- Objective: `Minimize(sum(y))`

## 5. Questions to answer in your own words (put them in the README)
1. Why is `total volume / capacity` (rounded up) a **lower bound** on the number of trucks?
2. Why can FFD be worse than the exact model? Find one seed where it is and trace by hand why.
3. In exercises.py (Ex2), for n >= 80 the solver says FEASIBLE, not OPTIMAL. What does that mean?
4. **Improvement challenge:** the model creates n possible trucks, which is wasteful and symmetric
   (truck 1 and truck 2 are interchangeable). Try (a) using only as many trucks as FFD found
   (a valid upper bound) and (b) forcing y[j] >= y[j+1]. Does the solver now prove OPTIMAL for n = 100?
   This idea - *a better formulation matters more than a faster computer* - is a real research topic.
5. In Ex3, adaptable-size packages need fewer trucks on average. Why? What assumptions did we make
   (box sizes 20/40/60, random parcel sizes)? Which would you change for a real e-commerce case?
