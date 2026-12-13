"""Resolve all local Markdown links without making network requests."""
import re
import unittest
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]


class DocumentationTests(unittest.TestCase):
    def test_local_markdown_links_exist(self):
        checked = 0
        for page in ROOT.rglob('*.md'):
            for target in re.findall(r'\]\(([^\s)]+)\)', page.read_text()):
                if target.startswith(('http:', 'https:', 'mailto:', '#')):
                    continue
                path, _, anchor = unquote(target).partition('#')
                dest = (page.parent/path).resolve()
                with self.subTest(page=str(page.relative_to(ROOT)), target=target):
                    self.assertTrue(dest.is_relative_to(ROOT))
                    self.assertTrue(dest.is_file())
                    if anchor and dest.suffix == '.md':
                        headings = re.findall(r'^#+\s+(.+)$', dest.read_text(), re.M)
                        ids = [re.sub(r'[^\w\s-]', '', h.lower()).replace(' ', '-') for h in headings]
                        self.assertIn(anchor, ids)
                checked += 1
        self.assertGreater(checked, 200)
