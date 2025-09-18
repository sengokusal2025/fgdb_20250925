# f1 Function Block

Applies a linear transform y = -5*x + 1 to the CSV column `data` as defined in specification.md. The CLI reads `data.csv` from an input folder and writes the transformed `data.csv` and `func.txt` to an output folder.

## Quick Start
- Run pipeline: `python func.py -i test_input -o test_output`
- Run tests: `python main.py`
- Help: `python func.py -h`

## File Layout
- `func.py` — CLI pipeline
- `lib.py` — CSV I/O, transformation, helpers
- `main.py` — unit and integration tests
- `specification.md` — requirements/spec

## Refactoring Summary (2025-09-18)
- Introduced `SLOPE` and `INTERCEPT` constants in `lib.py` and updated `apply_function` to use them. This centralizes tunables and prevents drift from the spec.
- Updated `func.py` to print the active transform using these constants.
- No behavioral changes expected; existing tests continue to pass.

Example
- Before: hardcoded `-5*x + 1`
- After: `SLOPE * x + INTERCEPT` (with `SLOPE=-5`, `INTERCEPT=1`)

