# Repository Guidelines

This repository implements Function Block f1 per specification.md. Keep changes focused, traceable, and covered by tests.

## Project Structure & Modules
- `func.py`: CLI pipeline (parse args → load → transform → save → report).
- `lib.py`: CSV I/O, transformation, small utilities.
- `main.py`: `unittest` suites (unit + integration).
- `specification.md|.pdf`: Source of truth for behavior and I/O.
- `test_input/`, `test_output/`: Sample folders for local runs.

## Build, Test, Run
- `python main.py`: Run all tests (fast, no network).
- `python func.py -i test_input -o test_output`: Execute pipeline on `-i/data.csv` writing to `-o/data.csv` and `func.txt`.
- `python func.py -h`: CLI help and examples.

## Coding Style & Naming
- Python 3.8+; 4‑space indentation; imports per line; no wildcard imports.
- Functions/variables: `lower_snake_case`; constants: `UPPER_SNAKE_CASE`.
- Keep `lib.py` pure (no prints except display helpers); use `stderr` for fatal errors.
- Prefer type hints (`typing.List`, `typing.Union`) and docstrings.

## Testing Guidelines
- Framework: `unittest` in `main.py`; name tests `test_*`.
- Cover: valid CSV, missing file, invalid row(s), directory creation, and end‑to‑end run.
- Add tests when changing behavior; keep tests deterministic and filesystem‑scoped under a temp dir.

## Commit & PR Guidelines
- Commit messages: `feat:`, `fix:`, `refactor:`, `test:`, `docs:` + short imperative summary.
- PRs include: purpose, linked issues, user‑visible impact, CLI examples, and test evidence.
- Avoid incidental reformatting; keep diffs minimal and focused.

## Security & Configuration
- Validate input paths and CSV schema (`data` header required).
- Handle permissions and disk‑space errors; never execute untrusted content.
- Keep sample data small; do not commit large artifacts.

## Agent Tips
- Follow the spec; prefer constants for tunables (`SLOPE`, `INTERCEPT`).
- Isolate I/O in `func.py`; keep pure computation in `lib.py`.
- When in doubt, add a test first and document the change.

