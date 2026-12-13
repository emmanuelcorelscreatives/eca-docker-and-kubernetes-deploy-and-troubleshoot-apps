"""Focused offline cross-file contracts, NOT Kubernetes schema/admission validation."""
import copy
import unittest
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]


def validate(compose, objects):
    app = objects[('Deployment', 'supplied-app')]
    service = objects[('Service', 'supplied-app')]
    db = objects[('StatefulSet', 'postgres')]
    config = objects[('ConfigMap', 'supplied-app-config')]
    pod = app['spec']['template']
    container = pod['spec']['containers'][0]
    assert app['spec']['selector']['matchLabels'] == service['spec']['selector']
    for key, value in service['spec']['selector'].items():
        assert pod['metadata']['labels'][key] == value
    ports = {p['name']: p['containerPort'] for p in container['ports']}
    assert ports[service['spec']['ports'][0]['targetPort']] == 8080
    assert service['spec']['ports'][0]['port'] == 80
    for probe, path in [('startupProbe', '/health/startup'), ('readinessProbe', '/health/ready'), ('livenessProbe', '/health/live')]:
        assert container[probe]['httpGet'] == {'path': path, 'port': 'http'}
    assert container['image'] == compose['services']['app']['image']
    assert container['envFrom'][0]['configMapRef']['name'] == config['metadata']['name']
    assert config['data']['DB_HOST'] == 'postgres'
    assert objects[('Service', 'postgres')]['spec']['selector'] == db['spec']['selector']['matchLabels']
    assert objects[('Service', db['spec']['serviceName'])]['spec']['clusterIP'] == 'None'
    assert container['securityContext']['readOnlyRootFilesystem'] is True
    assert container['securityContext']['allowPrivilegeEscalation'] is False
    assert pod['spec']['automountServiceAccountToken'] is False
    assert pod['spec']['securityContext']['runAsNonRoot'] is True
    assert pod['spec']['volumes'][0]['secret']['secretName'] == 'postgres-auth'
    assert config['data']['DB_PASSWORD_FILE'] == '/run/secrets/db/POSTGRES_PASSWORD'
    assert container['volumeMounts'][0]['mountPath'] == '/run/secrets/db'
    assert db['spec']['template']['spec']['volumes'][0]['persistentVolumeClaim']['claimName'] == 'postgres-data'
    assert objects[('PersistentVolumeClaim', 'postgres-data')]['spec']['accessModes'] == ['ReadWriteOnce']
    assert compose['services']['app']['environment']['DB_HOST'] == 'postgres'
    assert compose['services']['app']['depends_on']['postgres']['condition'] == 'service_healthy'
    assert compose['services']['app']['ports'] == ['127.0.0.1:${HOST_PORT:-8080}:8080']
    assert compose['services']['postgres']['volumes'] == ['pgdata:/var/lib/postgresql/data']
    assert 'ports' not in compose['services']['postgres']
    assert compose['secrets']['db_password']['file'] == './.secrets/db-password'
    for obj in objects.values():
        assert obj['kind'] != 'Secret', 'credentials must be created out-of-band'
        if obj['kind'] != 'Namespace':
            assert obj['metadata']['namespace'] == 'app-lab'


class ManifestTests(unittest.TestCase):
    def setUp(self):
        self.compose = yaml.safe_load((ROOT/'compose.yaml').read_text())
        self.objects = {}
        for path in sorted((ROOT/'manifests').glob('*.yaml')):
            for obj in yaml.safe_load_all(path.read_text()):
                key = (obj['kind'], obj['metadata']['name'])
                self.assertNotIn(key, self.objects)
                self.objects[key] = obj

    def test_real_contract(self):
        validate(self.compose, self.objects)

    def test_rejects_seeded_regressions(self):
        mutations = [
            (('Service', 'supplied-app'), lambda o: o['spec']['selector'].update({'app.kubernetes.io/name':'wrong'})),
            (('Service', 'supplied-app'), lambda o: o['spec']['ports'][0].update(targetPort='missing')),
            (('Deployment', 'supplied-app'), lambda o: o['spec']['template']['spec']['containers'][0]['livenessProbe']['httpGet'].update(path='/health/ready')),
            (('Deployment', 'supplied-app'), lambda o: o['spec']['template']['spec'].update(automountServiceAccountToken=True)),
            (('ConfigMap', 'supplied-app-config'), lambda o: o['data'].update(DB_HOST='wrong')),
            (('PersistentVolumeClaim', 'postgres-data'), lambda o: o['spec'].update(accessModes=['ReadWriteMany'])),
            (('Service', 'postgres-headless'), lambda o: o['spec'].update(clusterIP='10.1.1.1')),
        ]
        for key, mutate in mutations:
            with self.subTest(key=key):
                objects = copy.deepcopy(self.objects)
                mutate(objects[key])
                with self.assertRaises((AssertionError, KeyError)):
                    validate(self.compose, objects)

    def test_build_context_excludes_private_data(self):
        ignored = (ROOT/'.dockerignore').read_text().splitlines()
        for entry in ['.secrets', '.env', '.git', 'evidence']:
            self.assertIn(entry, ignored)
        dockerfile = (ROOT/'Dockerfile').read_text()
        self.assertIn('USER 10001:10001', dockerfile)
        self.assertNotIn('COPY . .', dockerfile)
        for path in (ROOT/'bin').iterdir():
            self.assertTrue(path.stat().st_mode & 0o111)


if __name__ == '__main__':
    unittest.main()
