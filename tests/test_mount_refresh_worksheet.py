"""Focused local checks only; no cluster or runtime refresh assertions."""
import ast
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT/'handouts/m05l04'


class MountRefreshWorksheetTests(unittest.TestCase):
    def test_input_matches_original_practice(self):
        original, = (ROOT/'modules/05/lessons').glob('04-*/resources/01-*.txt')
        text = original.read_text()
        config = yaml.safe_load(text.split('FILE: app-settings.yaml\n')[1].split('FILE:')[0])
        pod = yaml.safe_load(text.split('FILE: config-reader-pod.yaml\n')[1].split('COMMANDS')[0])
        inputs = json.loads((LAB/'refresh-states.json').read_text())
        container = pod['spec']['containers'][0]
        self.assertEqual(config['metadata']['name'], inputs['source'])
        self.assertEqual(config['data'], inputs['initial'])
        self.assertEqual(container['name'], inputs['container'])
        self.assertEqual(container['env'][0], {'name': inputs['env_key'], 'valueFrom':
            {'configMapKeyRef': {'name': inputs['source'], 'key': inputs['env_key']}}})
        item = pod['spec']['volumes'][0]['configMap']['items'][0]
        self.assertEqual(item, {'key': inputs['file_key'], 'path': inputs['file_key']})
        mount = container['volumeMounts'][0]
        self.assertEqual(mount['mountPath'], inputs['directory'])
        self.assertTrue(mount['readOnly'])
        self.assertNotIn('subPath', mount)
        self.assertIn('sleep 10', container['args'][0])

    def test_local_model_and_documented_expected_rows(self):
        worksheet = (LAB/'mount-vs-env-worksheet.md').read_text()
        block, = re.findall(r'```sh\n(.*?)```', worksheet, re.S)
        self.assertEqual(block.strip(), 'python3 -B handouts/m05l04/read-states.py')
        subprocess.run(['sh','-n'], input=block, text=True, check=True, timeout=5)
        result = subprocess.run([sys.executable, '-B', str(LAB/'read-states.py')],
                                capture_output=True, text=True, check=True, timeout=5)
        rows = result.stdout.splitlines()
        expected = [('start','standard','blue','blue','blue'),
                    ('source-edited-before-projection','standard','blue','blue','blue'),
                    ('projected-before-reload','standard','green','blue','blue'),
                    ('reader-reloaded','standard','green','green','blue'),
                    ('fresh-creation-from-new-source','revised','green','green','green')]
        self.assertEqual(rows, ['event | env | next directory read | cached reader | separate subPath']
                         + [' | '.join(row) for row in expected])
        table = [line.strip('| ').split(' | ')[1:] for line in worksheet.splitlines() if line.startswith('| ')]
        self.assertEqual(table[2:], [list(row[1:]) for row in expected])

    def test_catalog_source_agrees_with_decision_sheet(self):
        read = lambda path: (ROOT/path).read_text()
        cfg = yaml.safe_load(read('manifests/app-config.yaml'))
        pod = yaml.safe_load(read('manifests/app-deployment.yaml'))['spec']['template']['spec']
        c = pod['containers'][0]
        self.assertEqual(c['envFrom'][0]['configMapRef']['name'], cfg['metadata']['name'])
        mount, = c['volumeMounts']
        self.assertEqual(mount, {'name':'db-password','mountPath':'/run/secrets/db','readOnly':True})
        self.assertEqual(cfg['data']['DB_PASSWORD_FILE'], mount['mountPath']+'/POSTGRES_PASSWORD')
        self.assertEqual(pod['volumes'][0]['secret'], {'secretName':'postgres-auth','defaultMode':0o440})
        self.assertEqual(pod['securityContext']['fsGroup'], 10001)
        tree = ast.parse(read('app/store.py'))
        connection, = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name=='connection']
        code = ast.get_source_segment(read('app/store.py'), connection)
        self.assertIn('Path(os.environ["DB_PASSWORD_FILE"]).read_text().strip()', code)
        self.assertIn('psycopg.connect', code)
        self.assertIn('db.close()', code)
        worksheet = read('handouts/m05l04/delivery-decision-sheet.md')
        self.assertIn('does not rotate the database role', worksheet)
        self.assertIn('NOT RUN', worksheet)
