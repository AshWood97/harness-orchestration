import importlib.util
from pathlib import Path
import sqlite3
import tempfile
import unittest

SKILL = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('native_activation', SKILL / 'scripts/install_activation.py')
activation = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(activation)


class ActivationTests(unittest.TestCase):
    def make_home(self, root):
        home = root / 'custom codex home'
        skill = home / 'skills/codex-native-orchestrator'
        (skill / 'references').mkdir(parents=True)
        (skill / 'SKILL.md').write_text('Installed fixture', encoding='utf-8')
        (skill / 'references/activation.md').write_bytes((SKILL / 'references/activation.md').read_bytes())
        (skill / 'scripts').mkdir()
        (skill / 'scripts/install_activation.py').write_bytes((SKILL / 'scripts/install_activation.py').read_bytes())
        game = home / 'skills/web-game-orchestrator'
        game.mkdir()
        (game / 'SKILL.md').write_text('Web Game fixture', encoding='utf-8')
        return home

    def test_check_does_not_write_and_apply_is_idempotent(self):
        with tempfile.TemporaryDirectory() as temp:
            home = self.make_home(Path(temp))
            before = b'Personal guidance\r\nKeep this exact prefix.\r\n'
            (home / 'AGENTS.md').write_bytes(before)
            report = activation.configure(home)
            self.assertFalse(report['ultra_ready'])
            self.assertEqual((home / 'AGENTS.md').read_bytes(), before)
            report = activation.configure(home, apply=True)
            self.assertTrue(report['ok'])
            self.assertTrue(report['ultra_ready'])
            self.assertTrue(report['astra_ultra_ready'])
            self.assertTrue(report['sol_ultra_ready'])
            self.assertEqual(report['sol_ultra_skill_path'], report['skill_path'])
            self.assertEqual(report['astra_ultra_skill_path'], str((home / 'skills/web-game-orchestrator/SKILL.md').resolve()))
            installed = (home / 'AGENTS.md').read_bytes()
            self.assertIn(str((home / 'skills/codex-native-orchestrator/SKILL.md').resolve()).replace('\\', '/').encode(), installed)
            self.assertIn((home / 'skills/web-game-orchestrator/SKILL.md').resolve().as_posix().encode(), installed)
            self.assertEqual(installed.count(activation.START.encode()), 1)
            self.assertFalse(activation.configure(home, apply=True)['changed'])
            self.assertEqual((home / 'AGENTS.md').read_bytes(), installed)

    def test_existing_skill_installation_outside_codex_home(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            home = self.make_home(root)
            skill_dir = root / 'personal skills' / 'codex-native-orchestrator'
            skill_dir.parent.mkdir()
            (home / 'skills/codex-native-orchestrator').rename(skill_dir)
            web_game_dir = skill_dir.parent / 'web-game-orchestrator'
            (home / 'skills/web-game-orchestrator').rename(web_game_dir)
            report = activation.configure(home, apply=True, skill_dir=skill_dir, web_game_dir=web_game_dir)
            self.assertTrue(report['ultra_ready'])
            self.assertEqual(report['skill_path'], str((skill_dir / 'SKILL.md').resolve()))
            self.assertIn((skill_dir / 'SKILL.md').resolve().as_posix(), (home / 'AGENTS.md').read_text())
            self.assertIn((web_game_dir / 'SKILL.md').resolve().as_posix(), (home / 'AGENTS.md').read_text())

    def test_native_only_installation_keeps_sol_available(self):
        with tempfile.TemporaryDirectory() as temp:
            home = self.make_home(Path(temp))
            (home / 'skills/web-game-orchestrator/SKILL.md').unlink()
            report = activation.configure(home, apply=True)
            self.assertTrue(report['ok'])
            self.assertTrue(report['sol_ultra_ready'])
            self.assertFalse(report['astra_ultra_ready'])
            self.assertFalse(report['ultra_ready'])

    def test_marked_upgrade_preserves_unrelated_prefix_suffix_and_bom(self):
        prefix, suffix = b'\xef\xbb\xbfPersonal rule\r\n', b'\r\nKeep trailing guidance\r\n'
        old = prefix + activation.START.encode() + b'\nold entry\n' + activation.END.encode() + suffix
        block = activation.START + '\nnew entry\n' + activation.END
        updated = activation.merge_block(old, block)
        self.assertTrue(updated.startswith(prefix))
        self.assertTrue(updated.endswith(suffix))
        self.assertNotIn(b'old entry', updated)

    def test_malformed_or_duplicate_markers_stop_without_writing(self):
        for text in [activation.START, activation.END, activation.END + activation.START,
                     activation.START + activation.END + activation.START + activation.END]:
            with self.subTest(text=text), self.assertRaises(ValueError):
                activation.merge_block(text.encode(), 'replacement')

    def test_missing_skill_cannot_install_a_dead_entrypoint(self):
        with tempfile.TemporaryDirectory() as temp, self.assertRaises(ValueError):
            activation.configure(Path(temp), apply=True)

    def test_ultra_route_tracks_the_selected_chat_and_preset(self):
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp)
            state = home / 'state_5.sqlite'
            self.assertEqual(activation.current_route(home, 'active'), 'unknown')
            self.assertFalse(state.exists())
            db = sqlite3.connect(state)
            try:
                db.execute('CREATE TABLE threads (id TEXT PRIMARY KEY, model TEXT, reasoning_effort TEXT)')
                db.execute("INSERT INTO threads VALUES ('other', 'gpt-6.2-astra', 'ultra')")
                db.commit()
                self.assertEqual(activation.current_route(home, 'active'), 'unknown')
                for model, effort, expected in [
                    ('gpt-6.2-sol', 'ultra', 'codex-native-orchestrator'),
                    ('gpt-6.2-astra', 'ultra', 'web-game-orchestrator'),
                    ('gpt-6.2-astra', 'max', 'manual-only'),
                    ('gpt-6.2-sol', 'medium', 'manual-only'),
                    ('gpt-6-astra', 'ultra', 'codex-native-orchestrator'),
                    (None, 'ultra', 'unknown'),
                ]:
                    with self.subTest(model=model, effort=effort):
                        db.execute("INSERT OR REPLACE INTO threads VALUES ('active', ?, ?)", (model, effort))
                        db.commit()
                        self.assertEqual(activation.current_route(home, 'active'), expected)
            finally:
                db.close()


if __name__ == '__main__':
    unittest.main()
