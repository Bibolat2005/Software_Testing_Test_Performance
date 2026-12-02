# SIS 4 — local performance test

## Safety
**Run only against the bundled `target.py` on `127.0.0.1`.** Do not point Locust at public websites or systems without written authorization.

## What is included
- `target.py`: local HTTP service with 5 workers, a fast list endpoint (50 ms) and a slow detail endpoint (100 ms).
- `locustfile.py`: 70% browsing / 30% detail views, with a 0.5–1.5 s think time.
- `run_tests.py`: runs **20, 80, 150 and 200 users** for 30 seconds each and saves Locust CSV/logs.
- `build_report.py`: fills `REPORT.md` with actual aggregate results from CSV (never averages percentiles).
- `REPORT.md`: assignment report with theoretical prediction, setup, measurement status and AI disclosure.
- `results/`: gets automatically filled by the load tests. Empty when no test has yet run.

## Requirements
Python 3.10+ (recommended 3.11 or 3.12), `pip`, internet once to install Locust, localhost port 8000 free. Supported on Windows/macOS/Linux.

## Run with three commands
Open a terminal in this folder:

```bash
python -m pip install -r requirements.txt
python run_tests.py
```

The test starts **and stops the server automatically**; no second terminal is needed. Allow time for all four stages to finish. Afterward inspect `REPORT.md`, `results/level_20_stats.csv`, `results/level_80_stats.csv`, `results/level_150_stats.csv`, and `results/level_200_stats.csv`. The output and elapsed time will depend on your machine.

If on Windows you have `py` instead of `python`, use `py -m pip install -r requirements.txt` and `py run_tests.py`.
