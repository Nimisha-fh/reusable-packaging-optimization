# Packing model for reusable packages (1D bin packing)

A learning project: pack parcels into as few trucks as possible, using synthetic random data.

- `packing.py`: First-Fit Decreasing heuristic and an exact CP-SAT model (OR-Tools)
- `exercises.py`: heuristic vs exact, solving time vs size, fixed-size vs adaptable-size packages
- `LESSON_1_MILP_basics.md`: study notes

## Run (Windows)

    python -m venv .venv
    .venv\Scripts\python.exe -m pip install -r requirements.txt
    .venv\Scripts\python.exe packing.py
    .venv\Scripts\python.exe exercises.py

## Note

Built in December 2026 with AI assistance while learning optimisation modelling.
