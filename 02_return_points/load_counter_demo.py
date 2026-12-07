"""
Dry run of the load counter u (teaching demo, no solver).
For every arrow i -> j used by the van the model requires:   u[j] >= u[i] + packages[j]
and for every point:                                          u[i] <= CAPACITY
"""
PACKAGES = 3
CAPACITY = 10


def check(title, arrows, u):
    print(title)
    print(f"  chosen values: {u}")
    print(f"  {'arrow':<8}{'u[i]':>5}{'u[j]':>6}{'u[i]+3':>8}   condition u[j] >= u[i]+{PACKAGES}")
    all_ok = True
    for i, j in arrows:
        if i == "D":                       # start at the depot: counter 0
            ui = 0
        else:
            ui = u[i]
        if j == "D":                       # back at the depot: nothing to check
            print(f"  {i+'->'+j:<8}{ui:>5}{'-':>6}{'-':>8}   (return to depot, not checked)")
            continue
        need = ui + PACKAGES
        ok = u[j] >= need and u[j] <= CAPACITY
        all_ok &= ok
        print(f"  {i+'->'+j:<8}{ui:>5}{u[j]:>6}{need:>8}   {u[j]} >= {need} ?  {'TRUE' if ok else 'FALSE'}")
    print("  => " + ("ALL conditions true: values are possible\n" if all_ok else "a condition is FALSE: these values do not work\n"))


print("=== GOOD ROUTE  D -> A -> B -> C -> D ===\n")
route = [("D", "A"), ("A", "B"), ("B", "C"), ("C", "D")]
check("Try 1: smallest possible values", route, {"A": 3, "B": 6, "C": 9})
check("Try 2: bigger values also work (as long as they stay at most 10)", route, {"A": 4, "B": 7, "C": 10})
check("Try 3: too small (B should be bigger than A)", route, {"A": 3, "B": 3, "C": 9})

print("=== BAD LOOP  B -> C -> E -> B (no depot) ===\n")
loop = [("B", "C"), ("C", "E"), ("E", "B")]
check("Try 1: B=3, C=6, E=9", loop, {"B": 3, "C": 6, "E": 9})
check("Try 2: B=10, C=10, E=10", loop, {"B": 10, "C": 10, "E": 10})
check("Try 3: B=4, C=7, E=10", loop, {"B": 4, "C": 7, "E": 10})
print("No matter which values we try, one arrow of the loop is always FALSE.")
