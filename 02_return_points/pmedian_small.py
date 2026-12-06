"""
p-median, tiny version: 6 customers on a line, open p = 2 return points.
Expected by hand: open B and E, total distance 4 km.
"""
from ortools.sat.python import cp_model

names = ["A", "B", "C", "D", "E", "F"]
position = [0, 1, 2, 8, 9, 10]          # km from the start of the line
p = 2                                    # how many return points we may open
n = len(names)

# distance[i][j] = km between customer i and place j (whole km, so integers)
distance = [[abs(position[i] - position[j]) for j in range(n)] for i in range(n)]

m = cp_model.CpModel()
y = [m.NewBoolVar(f"y_{j}") for j in range(n)]                       # place j is open
x = {(i, j): m.NewBoolVar(f"x_{i}_{j}") for i in range(n) for j in range(n)}  # customer i -> place j

for i in range(n):                       # Rule 1: each customer goes to exactly one place
    m.AddExactlyOne(x[i, j] for j in range(n))
for i in range(n):                       # Rule 2: only to open places
    for j in range(n):
        m.Add(x[i, j] <= y[j])
m.Add(sum(y) == p)                       # Rule 3: open exactly p places

m.Minimize(sum(distance[i][j] * x[i, j] for i in range(n) for j in range(n)))

solver = cp_model.CpSolver()
status = solver.Solve(m)
print("Status:", solver.StatusName(status))
print("Open places:", [names[j] for j in range(n) if solver.Value(y[j])])
for i in range(n):
    j = next(j for j in range(n) if solver.Value(x[i, j]))
    print(f"  customer {names[i]} -> {names[j]}  ({distance[i][j]} km)")
print("Total distance:", int(solver.ObjectiveValue()), "km")
