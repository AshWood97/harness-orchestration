"""Install or check the personal orchestration entrypoint and resolve its Ultra route."""
from __future__ import annotations

import argparse
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import tempfile

START = '<!-- codex-native-orchestrator:activation:start -->'
END = '<!-- codex-native-orchestrator:activation:end -->'


def render_block(skill_dir: Path, web_game_dir: Path) -> str:
    if not (skill_dir / 'SKILL.md').is_file():
        raise ValueError('Install codex-native-orchestrator for manual Native and Native Ultra before adding the entrypoint')
    template = (skill_dir / 'references/activation.md').read_text(encoding='utf-8')
    paths = {
        '{{SKILL_PATH}}': skill_dir / 'SKILL.md',
        '{{WEB_GAME_PATH}}': web_game_dir / 'SKILL.md',
        '{{ROUTE_HELPER}}': skill_dir / 'scripts/install_activation.py',
    }
    if any(template.count(marker) != 1 for marker in (START, END, *paths)):
        raise ValueError('Activation template markers or path placeholder are invalid')
    if template.index(START) > template.index(END):
        raise ValueError('Activation template markers are out of order')
    for marker, path in paths.items():
        template = template.replace(marker, path.as_posix())
    return template.strip()


def current_route(codex_home: Path, thread_id: str | None) -> str:
    """Read only this chat's selected preset. The host checks the live delegation policy."""
    if not thread_id:
        return 'unknown'
    database = codex_home.expanduser().resolve() / 'state_5.sqlite'
    try:
        with closing(sqlite3.connect(database.as_uri() + '?mode=ro', uri=True, timeout=2)) as db:
            selection = db.execute(
                'SELECT model, reasoning_effort FROM threads WHERE id = ?', (thread_id,)
            ).fetchone()
    except sqlite3.Error:
        return 'unknown'
    if not selection or not all(selection):
        return 'unknown'
    model, effort = selection
    if effort != 'ultra':
        return 'manual-only'
    if model == 'gpt-6.2-astra':
        return 'web-game-orchestrator'
    return 'codex-native-orchestrator'


def merge_block(original: bytes, block: str) -> bytes:
    text = original.decode('utf-8-sig')
    if text.count(START) != text.count(END) or text.count(START) > 1:
        raise ValueError('Existing activation markers are incomplete or duplicated; preserve the file for review')
    if START in text:
        start, end = text.index(START), text.index(END) + len(END)
        if start > text.index(END):
            raise ValueError('Existing activation markers are out of order')
        text = text[:start] + block + text[end:]
    else:
        separator = ('\n' if text.endswith('\n') else '\n\n') if text else ''
        text = text + separator + block + '\n'
    prefix = b'\xef\xbb\xbf' if original.startswith(b'\xef\xbb\xbf') else b''
    return prefix + text.encode('utf-8')


def configure(codex_home: Path, apply: bool = False, *, skill_dir: Path | None = None,
              web_game_dir: Path | None = None) -> dict:
    codex_home = codex_home.expanduser().resolve()
    skill_dir = (skill_dir or codex_home / 'skills/codex-native-orchestrator').expanduser().resolve()
    web_game_dir = (web_game_dir or codex_home / 'skills/web-game-orchestrator').expanduser().resolve()
    block = render_block(skill_dir, web_game_dir)
    target = codex_home / 'AGENTS.md'
    if target.is_symlink():
        raise ValueError('Refusing to replace a symlink AGENTS.md')
    original = target.read_bytes() if target.exists() else b''
    desired = merge_block(original, block)
    changed = original != desired
    if apply and changed:
        fd, temporary = tempfile.mkstemp(prefix='.AGENTS.', dir=codex_home)
        try:
            with os.fdopen(fd, 'wb') as handle:
                handle.write(desired)
                handle.flush()
                os.fsync(handle.fileno())
            if (target.read_bytes() if target.exists() else b'') != original:
                raise ValueError('AGENTS.md changed concurrently; no update applied')
            os.replace(temporary, target)
        finally:
            if os.path.exists(temporary):
                os.unlink(temporary)
    installed = not changed or apply
    web_game_path = web_game_dir / 'SKILL.md'
    astra_ready = installed and web_game_path.is_file()
    return {
        'ok': installed, 'changed': changed, 'path': str(target),
        'skill_path': str(skill_dir / 'SKILL.md'),
        'ultra_ready': astra_ready,  # Both model routes are installed.
        'sol_ultra_ready': installed, 'sol_ultra_skill_path': str(skill_dir / 'SKILL.md'),
        'astra_ultra_ready': astra_ready, 'astra_ultra_skill_path': str(web_game_path),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--codex-home', type=Path, default=Path(os.environ.get('CODEX_HOME', Path.home() / '.codex')))
    parser.add_argument('--skill-dir', type=Path, help='Path to the installed Native skill when outside CODEX_HOME/skills')
    parser.add_argument('--web-game-skill-dir', type=Path, help='Path to the installed Web Game skill when outside CODEX_HOME/skills')
    action = parser.add_mutually_exclusive_group()
    action.add_argument('--apply', action='store_true', help='Merge only the marked activation block; default checks without writing')
    action.add_argument('--current-route', action='store_true', help='Print the route for CODEX_THREAD_ID without changing any settings')
    args = parser.parse_args(argv)
    if args.current_route:
        print(current_route(args.codex_home, os.environ.get('CODEX_THREAD_ID')))
        return 0
    try:
        result = configure(args.codex_home, apply=args.apply, skill_dir=args.skill_dir,
                           web_game_dir=args.web_game_skill_dir)
    except (OSError, ValueError, UnicodeError) as exc:
        print(json.dumps({'ok': False, 'error': str(exc)}))
        return 1
    print(json.dumps(result, indent=2))
    return 0 if result['ok'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
