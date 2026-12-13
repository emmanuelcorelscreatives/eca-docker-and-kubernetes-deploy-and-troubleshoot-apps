"""Passive finite document/source contracts; no scanner or runtime calls."""
from pathlib import Path
import re
import unittest
import yaml

ROOT = Path(__file__).resolve().parents[1]


class SecretSeparationWorksheetTests(unittest.TestCase):
    def setUp(self):
        self.page = ROOT/'handouts/m05l06/secret-separation-worksheet.md'
        self.text = self.page.read_text()

    def test_catalog_classification_matches_existing_inputs(self):
        cfg = yaml.safe_load((ROOT/'compose.yaml').read_text())
        env = cfg['services']['app']['environment']
        self.assertEqual(set(env), {'DB_HOST','DB_NAME','DB_USER','DB_PASSWORD_FILE'})
        self.assertNotIn('APP_TOKEN', env)
        self.assertEqual(cfg['secrets']['db_password']['file'], './.secrets/db-password')
        for path in ['app/store.py','requirements.txt','Dockerfile']:
            self.assertTrue((ROOT/path).is_file())
        for path in ['.gitignore','.dockerignore']:
            lines = (ROOT/path).read_text().splitlines()
            self.assertIn('.env', lines)
            self.assertTrue(any(x.rstrip('/') == '.secrets' for x in lines))

    def test_cards_distinguish_missing_evidence(self):
        rows = [line for line in self.text.splitlines() if line.startswith('| ')][2:10]
        self.assertEqual(len(rows), 8)
        for phrase in ['Presence only','history remains a separate scope',
                       'number is not a leak count','NOT RUN','not authentication']:
            self.assertIn(phrase, self.text)
        self.assertNotIn('```sh', self.text)

    def test_local_links_and_passive_scope(self):
        for target in re.findall(r'\]\(([^)]+)\)', self.text):
            dest = (self.page.parent/target).resolve()
            self.assertTrue(dest.is_relative_to(ROOT))
            self.assertTrue(dest.is_file(), target)
        for term in ['not a secret-discovery tool','not the original milestone',
                     'old image contents','Path is not password contents']:
            self.assertIn(term, self.text)

    def test_adjacent_narrated_demo_contract(self):
        original, = (ROOT/'modules/05/lessons').glob('02-*/resources/01-*.txt')
        raw = original.read_text()
        self.assertIn('APP_MODE=development\nAPP_TOKEN=\n', raw)
        cfg = yaml.safe_load(raw.split('Create compose.env-demo.yaml:\n',1)[1].split('Copy and fill local values:',1)[0])
        app = cfg['services']['app']
        self.assertEqual(app['environment'], {key: '${'+key+':?Set '+key+' in .env}' for key in ('APP_MODE','APP_TOKEN')})
        self.assertIn("assert os.environ['APP_MODE'] == 'development'", app['command'][2])
        self.assertIn("assert os.environ['APP_TOKEN']", app['command'][2])
        self.assertIn('can pass interpolation but fail the demo', self.text)
