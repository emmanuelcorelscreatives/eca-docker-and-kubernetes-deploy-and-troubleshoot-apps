"""Offline handout contracts. Shell blocks are parsed with sh -n, NEVER run."""
import re
import subprocess
import unittest
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[1]
M04 = ROOT/'handouts/m04l06/catalog-stack-recipe.md'
M06 = ROOT/'handouts/m06l06/catalog-dependency-recipe.md'


def blocks(path):
    return re.findall(r'```sh\n(.*?)```', path.read_text(), re.S)


def compose_contract(text, compose):
    # Exercise commands must address services in this integrated model.
    services = set(compose['services'])
    assert services == {'app', 'postgres'}
    assert compose['volumes'] == {'pgdata': None}
    assert compose['services']['postgres']['volumes'] == ['pgdata:/var/lib/postgresql/data']
    assert 'down --volumes' not in text
    assert 'volume rm' not in text
    assert 'docker compose down' not in text
    assert text.count('docker compose exec -T app ./bin/seed') == 1
    before = text.index('docker compose exec -T app ./bin/verify-seed')
    replace = text.index('docker compose up --no-deps --force-recreate --wait --wait-timeout 120 app')
    after = text.index('docker compose exec -T app ./bin/verify-seed', before+1)
    assert before < replace < after
    assert 'cmp evidence/m04l06-sentinel-before.txt evidence/m04l06-sentinel-after.txt' in text
    assert 'cmp evidence/m04l06-postgres-before.ids evidence/m04l06-postgres-after.ids' in text
    assert 'if cmp -s evidence/m04l06-app-before.ids evidence/m04l06-app-after.ids; then' in text


def deployment_order(text):
    tokens = ['kind load docker-image course-app:local',
              'apply -f manifests/namespace.yaml',
              'create secret generic postgres-auth',
              'apply -f manifests/postgres.yaml',
              'rollout status statefulset/postgres --timeout=180s',
              'get pvc postgres-data',
              'apply -f manifests/app-config.yaml',
              'get configmap supplied-app-config',
              'apply -f manifests/app-deployment.yaml',
              'rollout status deployment/supplied-app --timeout=180s']
    positions = [text.index(token) for token in tokens]
    assert positions == sorted(positions)
    for call in re.findall(r'\bkubectl [^\n]+', '\n'.join(blocks_from_text(text))):
        assert call.startswith(('kubectl --context kind-course-lab ', 'kubectl config current-context')), call
    assert '--from-file=POSTGRES_PASSWORD=.secrets/db-password' in text


def blocks_from_text(text):
    return re.findall(r'```sh\n(.*?)```', text, re.S)


class MilestoneHandoutTests(unittest.TestCase):
    def test_all_handout_shell_blocks_parse_without_execution(self):
        count = 0
        for path in (M04, M06):
            for block in blocks(path):
                with self.subTest(path=path.name, block=count):
                    result = subprocess.run(['sh', '-n'], input=block, text=True,
                                            capture_output=True, timeout=5)
                    self.assertEqual(result.returncode, 0, result.stderr)
                count += 1
        self.assertEqual(count, 8)

    def test_compose_recipe_retains_before_and_after_data(self):
        compose_contract(M04.read_text(), yaml.safe_load((ROOT/'compose.yaml').read_text()))

    def test_rejects_reset_or_false_replacement_recipes(self):
        text = M04.read_text()
        for broken in [text+'\ndocker compose down --volumes\n',
                       text.replace('if cmp -s evidence/m04l06-app-before.ids', 'if true #'),
                       text.replace('docker compose exec -T app ./bin/verify-seed',
                                    'docker compose exec -T app ./bin/seed', 1)]:
            with self.assertRaises((AssertionError, ValueError)):
                compose_contract(broken, yaml.safe_load((ROOT/'compose.yaml').read_text()))

    def test_kubernetes_recipe_has_full_dependency_order(self):
        deployment_order(M06.read_text())
        for file in re.findall(r'(?:apply )?-f (manifests/[\w-]+\.yaml)', M06.read_text()):
            self.assertTrue((ROOT/file).is_file())

    def test_rejects_early_application_and_unpinned_target(self):
        text = M06.read_text()
        for broken in [text.replace('apply -f manifests/namespace.yaml', 'apply -f manifests/app-deployment.yaml',1),
                       text.replace('kubectl --context kind-course-lab apply', 'kubectl apply',1)]:
            with self.assertRaises((AssertionError, ValueError)):
                deployment_order(broken)

    def test_fixture_expectations_are_source_exact(self):
        from app.records import FIXTURES
        for value in FIXTURES.values():
            # Wrapped prose is allowed but the asserted sample/sentinel must be present.
            self.assertIn(value, M04.read_text())
        text = M06.read_text()
        db = list(yaml.safe_load_all((ROOT/'manifests/postgres.yaml').read_text()))
        self.assertIn('StatefulSet', [obj['kind'] for obj in db])
        self.assertIn('StatefulSet', text)
        self.assertIn('not database-container replacement', M04.read_text())
