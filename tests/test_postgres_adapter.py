"""Driver-boundary tests with a fake driver; NOT live PostgreSQL evidence."""
import os
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch
from app.store import Store


class PostgresAdapterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        password = Path(self.tmp.name)/'password'
        password.write_text('synthetic-test-password\n')
        self.env = patch.dict(os.environ, {'DB_BACKEND':'postgres', 'DB_PASSWORD_FILE':str(password),
                                          'DB_HOST':'postgres', 'DB_NAME':'appdb', 'DB_USER':'appuser', 'DB_PORT':'5432'})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.db = MagicMock()
        self.db.__enter__.return_value = self.db
        self.connect = MagicMock(return_value=self.db)
        self.driver = patch.dict('sys.modules', {'psycopg':types.SimpleNamespace(connect=self.connect)})
        self.driver.start()
        self.addCleanup(self.driver.stop)
        self.store = Store()

    def test_connection_is_bounded_and_password_comes_from_file(self):
        self.store.ready()
        kwargs = self.connect.call_args.kwargs
        self.assertEqual(kwargs['host'], 'postgres')
        self.assertEqual(kwargs['password'], 'synthetic-test-password')
        self.assertEqual(kwargs['connect_timeout'], 2)
        self.assertIn('statement_timeout=2000', kwargs['options'])
        self.assertIn('lock_timeout=2000', kwargs['options'])
        self.db.close.assert_called_once()

    def test_concurrent_boots_have_transaction_lock_and_no_reset(self):
        self.store.initialize()
        sql = [call.args[0] for call in self.db.execute.call_args_list]
        self.assertIn('pg_advisory_xact_lock', sql[0])
        self.assertTrue(sql[1].startswith('CREATE TABLE IF NOT EXISTS'))
        self.assertFalse(any('DROP' in command for command in sql))

    def test_values_use_parameters_and_seed_does_not_overwrite(self):
        self.store.put('student', "value'); DROP TABLE records; --")
        sql, params = self.db.execute.call_args.args
        self.assertIn('VALUES (%s, %s)', sql)
        self.assertNotIn('DROP', sql)
        self.assertEqual(params, ('student', "value'); DROP TABLE records; --"))
        self.store.seed_if_missing('release-sentinel', 'release-sentinel-v1')
        self.assertIn('ON CONFLICT(id) DO NOTHING', self.db.execute.call_args.args[0])

    def test_failed_transaction_closes_connection(self):
        self.db.execute.side_effect = RuntimeError('synthetic fault')
        with self.assertRaises(RuntimeError):
            self.store.ready()
        self.db.__exit__.assert_called_once()
        self.db.close.assert_called_once()


if __name__ == '__main__':
    unittest.main()
