"""Start our local target, run repeatable Locust levels, and build a report.

Usage: python run_tests.py
Requires: pip install -r requirements.txt
"""
import json
import os
import platform
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / 'results'
LEVELS = (20, 80, 150, 200)
DURATION = '30s'
SPAWN_RATE = 25


def wait_until_ready(process, seconds=8):
    for _ in range(int(seconds * 10)):
        if process.poll() is not None:
            raise RuntimeError('target.py exited. Is port 8000 already used?')
        try:
            with socket.create_connection(('127.0.0.1', 8000), timeout=0.2):
                return
        except OSError:
            time.sleep(0.1)
    raise RuntimeError('Local server never became ready')


def main():
    RESULTS.mkdir(exist_ok=True)
    try:
        import locust  # noqa: F401
    except ImportError:
        sys.exit('Locust missing. Run: python -m pip install -r requirements.txt')
    if any(RESULTS.glob('level_*_stats.csv')):
        sys.exit('Old CSV files exist. Move/delete results/level_* files before a new run.')
    conditions = {
        'system': platform.platform(),
        'processor': platform.processor() or 'not reported',
        'python': platform.python_version(),
        'cpu_count': os.cpu_count(),
        'locust_version': subprocess.check_output([sys.executable, '-m', 'locust', '--version'], text=True).strip(),
        'host': '127.0.0.1 (target and load generator on same machine)',
        'workers': 5,
        'operations': {'GET /items': '70%, 50 ms simulated work', 'GET /items/[id]': '30%, 100 ms simulated work'},
        'data_volume': 'Two fixed endpoints, no database, JSON response < 100 bytes',
        'think_time': 'uniform 0.5–1.5 s between tasks',
        'load_levels': list(LEVELS),
        'duration_each': DURATION,
        'spawn_rate_users_per_second': SPAWN_RATE,
        'test_date_local': time.strftime('%Y-%m-%d %H:%M:%S %Z'),
    }
    (RESULTS / 'environment.json').write_text(json.dumps(conditions, indent=2), encoding='utf-8')
    with (RESULTS / 'target.log').open('w', encoding='utf-8') as logfile:
        server = subprocess.Popen([sys.executable, str(ROOT / 'target.py')], stdout=logfile, stderr=subprocess.STDOUT, cwd=ROOT)
        try:
            wait_until_ready(server)
            for users in LEVELS:
                print(f'\nRunning {users} virtual users for {DURATION} ...', flush=True)
                prefix = RESULTS / f'level_{users}'
                cmd = [sys.executable, '-m', 'locust', '-f', str(ROOT / 'locustfile.py'),
                       '--host', 'http://127.0.0.1:8000', '--headless',
                       '--users', str(users), '--spawn-rate', str(SPAWN_RATE),
                       '--run-time', DURATION, '--csv', str(prefix),
                       '--csv-full-history', '--only-summary']
                with (RESULTS / f'level_{users}.log').open('w', encoding='utf-8') as output:
                    completed = subprocess.run(cmd, cwd=ROOT, stdout=output, stderr=subprocess.STDOUT)
                if completed.returncode != 0:
                    print(f'Warning: level {users} returned code {completed.returncode}; inspect its log.')
        finally:
            server.terminate()
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()
                server.wait()
    subprocess.run([sys.executable, str(ROOT / 'build_report.py')], cwd=ROOT, check=True)
    print('Done: REPORT.md and results/*.csv')


if __name__ == '__main__':
    main()
