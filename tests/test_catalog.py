"""Bounded offline tests: no socket binds, Docker engine or database server."""
import io
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from app.server import State, handler
from app.store import Store


class Wire:
    def __init__(self, data):
        self.input = io.BytesIO(data)
        self.output = io.BytesIO()

    def settimeout(self, timeout):
        pass

    def makefile(self, mode, buffering=None):
        return self.input if mode == 'rb' else self.output

    def sendall(self, data):
        self.output.write(data)


def request(state, method='GET', path='/', body=b'', headers=None):
    fields = {'Host': 'localhost', 'Connection': 'close'}
    if method == 'PUT':
        fields.update({'Content-Type': 'text/plain', 'Content-Length': str(len(body))})
    fields.update(headers or {})
    raw = f'{method} {path} HTTP/1.1\r\n'.encode()
    raw += ''.join(f'{k}: {v}\r\n' for k, v in fields.items()).encode() + b'\r\n' + body
    wire = Wire(raw)
    handler(state)(wire, ('127.0.0.1', 12345), object())
    raw = wire.output.getvalue()
    head, body = raw.split(b'\r\n\r\n', 1)
    status = int(head.split()[1])
    return status, body


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.env = patch.dict(os.environ, {'DB_BACKEND': 'sqlite', 'SQLITE_PATH': self.tmp.name+'/test.sqlite'})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.store = Store()
        self.state = State(self.store)

    def start(self):
        self.state.prepare()

    def test_startup_ready_live_contract(self):
        self.assertEqual(request(self.state, path='/health/startup')[0], 503)
        self.assertEqual(request(self.state, path='/health/ready')[0], 503)
        self.assertEqual(request(self.state, path='/health/live')[0], 200)
        self.start()
        for path in ['/health/startup', '/health/ready', '/health/live', '/health']:
            self.assertEqual(request(self.state, path=path)[0], 200)
        with patch.object(self.store, 'ready', side_effect=RuntimeError('PRIVATE_CREDENTIAL')):
            self.assertEqual(request(self.state, path='/health'), (503, b'datastore unavailable'))
            self.assertEqual(request(self.state, path='/health/live')[0], 200)
            self.assertEqual(request(self.state, path='/health/startup')[0], 200)
        self.assertEqual(request(self.state, path='/health/ready')[0], 200)

    def test_startup_retries_without_destroying_data(self):
        initialize = self.store.initialize
        with patch.object(self.store, 'initialize', side_effect=[RuntimeError('secret'), None]) as init, \
             patch('app.server.time.sleep') as sleep, patch('builtins.print') as output:
            self.start()
            self.assertEqual(init.call_count, 2)
            sleep.assert_called_once_with(1)
            self.assertNotIn('secret', str(output.call_args_list))
        initialize()
        self.store.put('keep', 'untouched')
        self.store.initialize()
        self.assertEqual(self.store.get('keep'), 'untouched')

    def test_draining_rejects_work_not_liveness(self):
        self.start()
        self.state.draining = True
        self.assertEqual(request(self.state)[0], 503)
        self.assertEqual(request(self.state, 'PUT', '/records/demo', b'data')[0], 503)
        self.assertEqual(request(self.state, path='/health/live')[0], 200)

    def test_user_roundtrip_persists_across_store_instances(self):
        self.start()
        self.assertEqual(request(self.state, path='/records/demo')[0], 404)
        value = 'student café'.encode()
        self.assertEqual(request(self.state, 'PUT', '/records/demo', value)[0], 200)
        self.assertEqual(request(ready_state(Store()), path='/records/demo'), (200, value))
        self.assertEqual(request(self.state, 'PUT', '/records/demo', b'updated')[0], 200)
        self.assertEqual(request(self.state, path='/records/demo'), (200, b'updated'))
        self.assertIn(b'Catalog', request(self.state)[1])

    def test_defensive_input_boundaries(self):
        self.start()
        cases = [('/records/bad%20key', b'a', {}, 400),
                 ('/records/'+('x'*65), b'a', {}, 400),
                 ('/records/test', b'', {}, 413),
                 ('/records/test', b'x'*4097, {}, 413),
                 ('/records/test', b'a', {'Content-Length': '-1'}, 400),
                 ('/records/test', b'a', {'Transfer-Encoding': 'chunked'}, 400),
                 ('/records/test', b'a', {'Content-Type': 'application/json'}, 415),
                 ('/records/test', b'\xff', {}, 400),
                 ('/records/test', b'a\x00b', {}, 400),
                 ('/records/test', b'a', {'Content-Length': '2'}, 400),
                 ('/unknown', b'a', {}, 404)]
        for path, body, headers, expected in cases:
            with self.subTest(path=path, expected=expected):
                self.assertEqual(request(self.state, 'PUT', path, body, headers)[0], expected)
        self.assertEqual(request(self.state, 'PUT', '/records/max', b'x'*4096)[0], 200)
        self.assertEqual(request(self.state, path='/records/max')[1], b'x'*4096)

    def test_database_failure_does_not_leak_details(self):
        self.start()
        for method in ('get', 'put'):
            with patch.object(self.store, method, side_effect=RuntimeError('PRIVATE_CREDENTIAL')):
                code, body = request(self.state, 'GET' if method == 'get' else 'PUT', '/records/test', b'v')
                self.assertEqual((code, body), (503, b'datastore unavailable'))

    def test_concurrent_writes(self):
        self.start()
        errors = []
        def write(i):
            try:
                self.store.put(f'row-{i}', str(i))
            except Exception as exc:
                errors.append(exc)
        threads = [threading.Thread(target=write, args=(i,)) for i in range(8)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(timeout=5)
            self.assertFalse(thread.is_alive())
        self.assertEqual(errors, [])
        for i in range(8):
            self.assertEqual(self.store.get(f'row-{i}'), str(i))

    def command(self, action):
        return subprocess.run([sys.executable, '-B', '-m', 'app.records', action],
                              capture_output=True, text=True, timeout=10)

    def test_seed_verification_is_honest_and_idempotent(self):
        self.start()
        self.assertNotEqual(self.command('verify-seed').returncode, 0)
        for action in ('seed', 'seed', 'verify-seed'):
            result = self.command(action)
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(b'Milestone 2 sample', request(self.state)[1])
        self.store.put('release-sentinel', 'prior-record')
        self.assertNotEqual(self.command('seed').returncode, 0)
        self.assertEqual(self.store.get('release-sentinel'), 'prior-record')
        self.assertNotEqual(self.command('invalid').returncode, 0)


def ready_state(store):
    state = State(store)
    state.started = True
    return state


if __name__ == '__main__':
    unittest.main()
