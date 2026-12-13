"""Static worksheet contract, not password/authentication simulation."""
import re
import unittest
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]


class RotationWorksheetTests(unittest.TestCase):
    def setUp(self):
        original, = (ROOT/'modules/05/lessons').glob('05-*/resources/01-*.txt')
        self.original = original.read_text()
        self.sheet = (ROOT/'handouts/m05l05/rotation-evidence-worksheet.md').read_text()

    def test_saved_fixture_identity_and_real_prerequisite_gap(self):
        raw = self.original.split('compose.yaml:\n', 1)[1].split('Create .env', 1)[0]
        cfg = yaml.safe_load(raw)
        db, app = cfg['services']['db'], cfg['services']['app']
        self.assertEqual(db['image'], 'postgres:17-alpine')
        self.assertEqual(app['image'], db['image'])
        self.assertEqual(db['environment']['POSTGRES_USER'], 'app_user')
        self.assertEqual(db['environment']['POSTGRES_DB'], 'appdb')
        self.assertEqual(app['depends_on'], ['db'])
        self.assertNotIn('healthcheck', db)
        self.assertEqual(db['volumes'], ['db_data:/var/lib/postgresql/data'])
        self.assertIn('sleep 10', app['command'][2])
        self.assertIn('$$DB_PASSWORD', app['command'][2])
        self.assertIn('Create .env beside compose.yaml', self.original)
        self.assertIn('not a health-aware readiness wait', self.sheet)
        self.assertIn('literally named `local.env`', self.sheet)

    def test_state_table_is_explicit_hypothesis_not_runtime_result(self):
        rows = [x.strip('| ').split(' | ') for x in self.sheet.splitlines() if x.startswith('| ')]
        self.assertEqual([row[1:] for row in rows[2:]], [
            ['A','A','succeeds'], ['B','A','fails'], ['B','A','fails'],
            ['B','A','fails'], ['B','B','succeeds']])
        self.assertIn('reasoning assumptions', self.sheet)
        self.assertIn('not example passwords', self.sheet)
        self.assertIn('NOT RUN', self.sheet)
        self.assertNotIn('```sh', self.sheet)
        self.assertIn('password authentication rejection', self.sheet)
        self.assertIn('DNS error', self.sheet)

    def test_catalog_mapping_and_local_links(self):
        cfg = yaml.safe_load((ROOT/'compose.yaml').read_text())
        self.assertEqual(cfg['services']['app']['environment']['DB_PASSWORD_FILE'], '/run/secrets/db_password')
        self.assertNotIn('DB_PASSWORD', cfg['services']['app']['environment'])
        self.assertEqual(cfg['services']['postgres']['environment']['POSTGRES_USER'], 'appuser')
        self.assertEqual(cfg['services']['postgres']['volumes'], ['pgdata:/var/lib/postgresql/data'])
        self.assertIn('reads the mounted file for every fresh', self.sheet)
        for target in re.findall(r'\]\(([^)]+)\)', self.sheet):
            path = (ROOT/'handouts/m05l05'/target).resolve()
            self.assertTrue(path.is_relative_to(ROOT))
            self.assertTrue(path.is_file(), target)
