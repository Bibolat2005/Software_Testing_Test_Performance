"""Locally hosted example service for SIS 4. Never expose to public networks."""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

WORKERS = 5
FAST_SECONDS = 0.05
SLOW_SECONDS = 0.10
_gate = threading.BoundedSemaphore(WORKERS)


class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def do_GET(self):
        if self.path == '/items':
            latency = FAST_SECONDS
        elif self.path == '/items/42':
            latency = SLOW_SECONDS
        else:
            self.send_error(404, 'Unknown route')
            return
        with _gate:
            time.sleep(latency)
            body = json.dumps({'ok': True, 'path': self.path}).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

    def log_message(self, *args):
        return


if __name__ == '__main__':
    print('Local-only server: http://127.0.0.1:8000', flush=True)
    print(f'workers={WORKERS}; /items={FAST_SECONDS}s; /items/42={SLOW_SECONDS}s', flush=True)
    ThreadingHTTPServer(('127.0.0.1', 8000), Handler).serve_forever()
