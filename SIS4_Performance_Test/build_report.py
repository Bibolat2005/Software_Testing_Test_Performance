"""Read Locust aggregate stats without incorrectly averaging percentiles."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / 'results'
LEVELS = (20, 80, 150, 200)


def fetch_level(level):
    source = RESULTS / f'level_{level}_stats.csv'
    if not source.exists():
        return None
    with source.open(newline='', encoding='utf-8-sig') as stream:
        records = list(csv.DictReader(stream))
    rows = [row for row in records if row.get('Name', '').strip().lower() in ('aggregated', 'total')]
    if not rows:
        raise ValueError(f'Could not find Aggregated row in {source}')
    row = rows[-1]
    def value(name, default='N/A'):
        raw = row.get(name, '').strip()
        return raw if raw else default
    requests = int(float(value('Request Count', '0')))
    fails = int(float(value('Failure Count', '0')))
    errors = f'{100 * fails / requests:.2f}%' if requests else 'N/A'
    return {'throughput': value('Requests/s'), 'p50': value('50%'),
            'p95': value('95%'), 'p99': value('99%'), 'error': errors,
            'count': requests, 'failures': fails}


def main():
    envfile = RESULTS / 'environment.json'
    env = json.loads(envfile.read_text(encoding='utf-8')) if envfile.exists() else {}
    measurements = {n: fetch_level(n) for n in LEVELS}
    completed = all(v is not None for v in measurements.values())
    table = '\n'.join(f"| {n} | {v['throughput']} | {v['p50']} | {v['p95']} | {v['p99']} | {v['error']} |" if v else f'| {n} | NOT RUN | — | — | — | — |' for n, v in measurements.items())
    envtext = '\n'.join(f'- **{key}:** {value}' for key, value in env.items()) or '- Environment: not yet measured.'
    note = ('All table values come from the `Aggregated` row of each Locust CSV. Percentiles were **not averaged** across endpoints or runs.'
            if completed else '**PENDING:** Locust has not been run here. The table must not be submitted as measured results until CSV files exist.')
    lines = f'''# SIS 4 — Simple Performance Test

## Objective and target
Test a local Python HTTP server (`target.py`). Compared with the Week 12 practice target, this version adds a **deliberately slower `/items/42` endpoint** (100 ms simulated work instead of 50 ms) while keeping five concurrent workers. It listens exclusively on `127.0.0.1`.

## Workload model
The Locust test performs `GET /items` with weight **7 (70%)** and `GET /items/42` with weight **3 (30%)**. Virtual users wait uniformly between **0.5 and 1.5 seconds** between requests (average one second). The ratio is an **assumption**, because no production analytics are available.

## Performance requirement
With **20 concurrent users**, for the combined workload of `GET /items` and `GET /items/42`, **p95 < 250 ms**, **p99 < 400 ms**, and **error rate < 1%**, sustained for **30 seconds**, on the **local test machine running both Locust and the HTTP target**, with **two fixed paths and no database**. This is a deliberately chosen test requirement, not a customer SLA.

## Prediction (theoretical, defined before measurement)
- Simulated worker capacity: 5 concurrent requests.
- Weighted service time: 0.7 × 0.05 + 0.3 × 0.10 = **0.065 s/request**.
- Predicted maximum throughput: 5 / 0.065 = **76.9 requests/second** (upper bound, ignoring overhead).
- Predicted low-load user throughput: 1 / (1.0 + 0.065) = **0.939 requests/second/user**.
- Predicted saturation (knee): 76.9 / 0.939 ≈ **82 concurrent users**.
- At greater load, throughput should flatten while latency percentiles increase.

## Execution and conditions
Run `python run_tests.py` after installing requirements. Each level lasts 30 seconds, with a ramp of 25 users/second. Each level is a separate test and saves its own raw Locust CSV files. Target and client use the same machine.

{envtext}

## Results

| Concurrent users | Throughput (req/s) | p50 (ms) | p95 (ms) | p99 (ms) | Error rate |
|---:|---:|---:|---:|---:|---:|
{table}

{note}

## Comparison with prediction
**Predicted knee: approximately 82 virtual users.** The *measured* knee must be judged from the CSV throughput curve and latency percentiles; it cannot responsibly be asserted before the runs. The 80-user level tests the predicted knee, while 150 and 200 users test overload.

A likely gap between theoretical and measured capacity comes from HTTP parsing/writes, Python thread scheduling and context switching, client overhead on the same machine, ramp-up, sampling variation and unequal service times. These are **hypotheses** until verified against measurements.

## Conclusion and next investigation
**Expected outcome (not yet a finding):** throughput should approach a plateau near the calculated upper bound and high-percentile latency should deteriorate beyond saturation. When data is available, identify the first load level with flattening throughput and rising p95/p99; state whether the 20-user requirement passed. If this were a real system, profile worker occupancy and queue wait times, then repeat with the load generator on a separate host.

## AI-use appendix (Level 1 disclosure)
**AI involvement:** ChatGPT generated the example server modification, Locust workload, execution script, report builder, README, and report draft. The user requested: “короче есть такая домашка. Сделай и скинь мне. И обьясни в целом что нужно сделать”. Source: KBTU Week 12 Performance testing handout and SIS 4 brief.

**Review / changes:** Modified the handout's original equal-latency server so the detail endpoint takes twice as long; introduced repeated, non-overlapping load levels and a script reading raw CSV percentiles directly. All performance predictions are analytical estimates, not observed measurements. After running locally, add personal verification notes and the complete AI conversation/output transcript to the submission if required by the instructor's raw-output policy.
'''
    (ROOT / 'REPORT.md').write_text(lines, encoding='utf-8')
    print('Wrote REPORT.md')


if __name__ == '__main__':
    main()
