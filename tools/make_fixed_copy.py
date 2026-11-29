"""Activate the commented fixes in a separate local demonstration copy."""
import re, shutil
from pathlib import Path
root = Path(__file__).resolve().parents[1]
target = root / 'fixed-demo'
if target.exists():
    raise SystemExit('fixed-demo already exists. Rename/remove it deliberately before repeating.')
shutil.copytree(root, target, ignore=shutil.ignore_patterns('fixed-demo','.venv','__pycache__','*.sqlite3','*.log','.local-secret','.git'))
for name in ('notes/views.py','config/settings.py'):
    path = target / name
    result = []; mode = None
    for line in path.read_text().splitlines():
        if re.match(r'\s*# VULNERABLE \d+ START',line): mode='skip'; continue
        if re.match(r'\s*# VULNERABLE \d+ END',line): mode=None; continue
        if re.match(r'\s*# FIX \d+ START',line): mode='fix'; continue
        if re.match(r'\s*# FIX \d+ END',line): mode=None; continue
        if mode=='skip': continue
        if mode=='fix': line=re.sub(r'^(\s*)# ?',r'\1',line)
        result.append(line)
    path.write_text('\n'.join(result)+'\n')
print('Created fixed-demo. Original commented fixes remain intact.')
