"""Exercise the same CLI that the Codex skill invokes after extracting the ZIP."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class StartTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for file in ('pek.py', 'template.html'):
            shutil.copy(ROOT / file, self.root / file)

    def cli(self, mode, success=True):
        result = subprocess.run([sys.executable, 'pek.py', mode], cwd=self.root,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return result.stdout + result.stderr

    def demo(self):
        shutil.copytree(ROOT / 'team', self.root / 'team')
        shutil.copy(ROOT / 'dashboard.html', self.root / 'dashboard.html')

    def test_zip_creates_separate_workspace_and_preserves_demo(self):
        self.demo()
        before = {p: p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        self.assertIn('Real-Time', self.cli('status'))
        self.assertFalse((self.root / 'workspace').exists())
        self.cli('init')
        work = self.root / 'workspace'
        self.assertFalse(json.loads((work / 'team/initiative.json').read_text())['demo'])
        (work / 'team/inbox/new.md').write_text('Synthetic')
        self.assertIn('new.md', self.cli('status'))
        self.assertNotIn('Real-Time', self.cli('status'))
        self.cli('sync')
        self.assertTrue((work / 'dashboard.html').exists())
        for path, content in before.items():
            self.assertEqual(content, path.read_bytes())

    def test_init_never_resets_existing_project(self):
        self.cli('init')
        path = self.root / 'team/initiative.json'
        data = json.loads(path.read_text())
        data['title'] = 'Existing goal'
        path.write_text(json.dumps(data))
        self.cli('init')
        self.assertIn('Existing goal', self.cli('status'))
        self.assertEqual(json.loads(path.read_text()), data)
        self.assertFalse((self.root / 'workspace').exists())

    def test_incomplete_workspace_never_falls_back_to_demo(self):
        self.demo()
        self.cli('init')
        (self.root / 'workspace/team/initiative.json').unlink()
        for mode in ('init', 'status', 'sync'):
            result = self.cli(mode, success=False)
            self.assertNotIn('Real-Time', result)
            self.assertNotIn('Traceback', result)

    def test_inbox_only_survives_first_init(self):
        inbox = self.root / 'team/inbox'
        inbox.mkdir(parents=True)
        (inbox / 'note.txt').write_text('Synthetic')
        self.cli('init')
        self.assertIn('note.txt', self.cli('status'))
