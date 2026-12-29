"""Entry point for all agent versions.

Usage:  python agent.py [--version vX] <command> [args...]
        python agent.py --list-versions

Each version lives in its own folder (v2/, v2_1/, v3_1/ ...) with a main.py exposing main().
Shared code (Ollama client, ai_config.json) lives in common/ and must not depend on any version.

Upgrade: add the new version folder (e.g. v4/main.py) and change CURRENT_VERSION below.
Cleanup: older version folders can be deleted by hand once you no longer need them.
"""
import importlib.util
import re
import sys
from pathlib import Path

CURRENT_VERSION = 'v3_1'

AGENTS = Path(__file__).resolve().parent
VERSION_RE = re.compile(r'^v\d+(_\d+)*$')

def installed():
    return sorted(p.name for p in AGENTS.iterdir() if p.is_dir() and VERSION_RE.fullmatch(p.name) and (p / 'main.py').is_file())

def load(version):
    if not VERSION_RE.fullmatch(version):
        raise SystemExit(f'Invalid version name: {version}')
    path = AGENTS / version / 'main.py'
    if not path.is_file():
        raise SystemExit(f'Version {version} is not installed. Installed: {", ".join(installed()) or "none"}. '
                         f'(CURRENT_VERSION = {CURRENT_VERSION} in agent.py)')
    spec = importlib.util.spec_from_file_location(f'agents_{version}', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def main():
    args = sys.argv[1:]
    version = CURRENT_VERSION
    if args[:1] == ['--list-versions']:
        for v in installed():
            print(v + (' (current)' if v == CURRENT_VERSION else ''))
        return
    if args[:1] == ['--version']:
        if len(args) < 2:
            raise SystemExit('--version needs a value, e.g. --version v2_1')
        version, args = args[1], args[2:]
    sys.argv = [f'agent.py[{version}]'] + args
    load(version).main()

if __name__ == '__main__':
    main()
