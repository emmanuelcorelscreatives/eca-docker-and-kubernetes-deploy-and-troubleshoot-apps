"""Local input and output contracts, not controller/API conformance tests."""
import re
import shlex
import subprocess
import sys
import unittest
from pathlib import Path
from copy import deepcopy
import yaml

ROOT = Path(__file__).resolve().parents[1]
HANDOUTS = ROOT/'handouts'


def load(name):
    return yaml.safe_load((HANDOUTS/name).read_text())


def fits(selector, template):
    return all(template.get(k) == v for k, v in selector.items())


class ConfigurationFixtureTests(unittest.TestCase):
    def test_exact_narrated_config_and_secret_shape(self):
        fixture = load('m05l03/app-config.yaml')
        self.assertEqual(fixture, {'apiVersion':'v1', 'kind':'ConfigMap',
                                   'metadata':{'name':'app-config'},
                                   'data':{'APP_MODE':'development', 'LOG_LEVEL':'info'}})
        text = (HANDOUTS/'m05l03/secret-shape.md').read_text()
        (example,) = re.findall(r'```yaml\n(.*?)```', text, re.S)
        self.assertEqual(yaml.safe_load(example), {'apiVersion':'v1', 'kind':'Secret',
                        'metadata':{'name':'app-credentials'}, 'type':'Opaque',
                        'stringData':{'DATABASE_PASSWORD':'REPLACE_LOCALLY_DO_NOT_APPLY'}})
        self.assertEqual(sorted(p.name for p in (HANDOUTS/'m05l03').glob('*.yaml')), ['app-config.yaml'])

    def test_catalog_config_and_credential_path_are_not_fixture_names(self):
        config = yaml.safe_load((ROOT/'manifests/app-config.yaml').read_text())
        deploy = yaml.safe_load((ROOT/'manifests/app-deployment.yaml').read_text())
        db = next(x for x in yaml.safe_load_all((ROOT/'manifests/postgres.yaml').read_text()) if x['kind']=='StatefulSet')
        app_pod = deploy['spec']['template']['spec']
        db_pod = db['spec']['template']['spec']
        self.assertEqual(config['metadata']['namespace'], 'app-lab')
        self.assertEqual(config['data'], {'DB_HOST':'postgres', 'DB_NAME':'appdb', 'DB_USER':'appuser',
                                          'DB_PASSWORD_FILE':'/run/secrets/db/POSTGRES_PASSWORD'})
        self.assertEqual(app_pod['containers'][0]['envFrom'][0]['configMapRef']['name'], 'supplied-app-config')
        for pod in (app_pod, db_pod):
            secret = next(v for v in pod['volumes'] if v['name']=='db-password')['secret']
            self.assertEqual(secret['secretName'], 'postgres-auth')
            mount = next(v for v in pod['containers'][0]['volumeMounts'] if v['name']=='db-password')
            self.assertTrue(mount['readOnly'])
            self.assertEqual(mount['mountPath']+'/POSTGRES_PASSWORD', config['data']['DB_PASSWORD_FILE'])
        self.assertEqual({e['name']:e['value'] for e in db_pod['containers'][0]['env']}['POSTGRES_PASSWORD_FILE'],
                         config['data']['DB_PASSWORD_FILE'])
        self.assertIn('.secrets/', (ROOT/'.gitignore').read_text().splitlines())

    def test_exact_narrated_replica_fixture(self):
        x = load('m06l03/web-deployment.yaml')
        self.assertEqual(x['metadata'], {'name':'replica-lab','namespace':'default'})
        s = x['spec']
        self.assertEqual(s['replicas'], 2)
        self.assertEqual(s['selector']['matchLabels'], {'app':'replica-lab'})
        self.assertEqual(s['template']['metadata']['labels'], s['selector']['matchLabels'])
        self.assertEqual(s['template']['spec']['containers'], [{'name':'web','image':'nginx:1.30.6-alpine',
                                                             'ports':[{'containerPort':80}]}])
        changed = deepcopy(s['template'])
        changed['spec']['containers'][0]['image'] = 'nginx:1.31.8-alpine'
        self.assertNotEqual(changed, s['template'])
        self.assertEqual(changed['metadata']['labels'], s['template']['metadata']['labels'])

    def test_static_selector_cases_do_not_imply_server_acceptance(self):
        x = load('m06l04/selector-lab.yaml')
        self.assertEqual(x['metadata'], {'name':'selector-lab','labels':{'app':'selector-lab'}})
        s = x['spec']
        self.assertEqual(s['replicas'], 1)
        self.assertEqual(s['template']['spec']['containers'], [{'name':'placeholder','image':'registry.k8s.io/pause:3.10'}])
        selector = s['selector']['matchLabels']
        labels = s['template']['metadata']['labels']
        self.assertEqual(selector, {'app':'selector-lab','component':'web'})
        self.assertEqual(labels, dict(selector, track='stable'))
        self.assertTrue(fits(selector, labels))
        self.assertFalse(fits(selector, dict(labels, component='worker')))
        self.assertTrue(fits(selector, dict(labels, track='canary')))
        candidate = dict(selector, track='stable')
        self.assertTrue(fits(candidate, labels))
        self.assertNotEqual(candidate, selector)

    def test_three_local_readouts_syntax_and_exact_output(self):
        for path, expected in (
            ('m05l03/config-and-secret-lab.md', "ConfigMap app-config ['APP_MODE', 'LOG_LEVEL']"),
            ('m06l03/replicaset-observation.md', 'replica-lab 2 True'),
            ('m06l04/selector-exercise.md', 'True'),
        ):
            with self.subTest(path=path):
                (block,) = re.findall(r'```sh\n(.*?)```', (HANDOUTS/path).read_text(), re.S)
                subprocess.run(['sh','-n'], input=block, text=True, check=True, timeout=5)
                # Explicitly run only the single local YAML readout, never a shell or kubectl.
                exe, flags, mode, code = shlex.split(block)
                self.assertEqual((exe, flags, mode), ('python3','-B','-c'))
                self.assertRegex(code, r'^import yaml; from pathlib import Path; ')
                result = subprocess.run([sys.executable,'-B','-c',code], cwd=ROOT, text=True,
                                        capture_output=True, check=True, timeout=5)
                self.assertEqual(result.stdout.strip(), expected)
