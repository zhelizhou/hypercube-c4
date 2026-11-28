#!/usr/bin/env python3
"""Replay the high-score catalogue, charges, and exact asymptotic bound."""

import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parent
TOOLS = ROOT / 'tools'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['flags', 'tail', 'seven', 'delta', 'all'])
    parser.add_argument('--out', type=Path, required=True, help='new directory for replay files')
    parser.add_argument('--certificate', type=Path,
                        default=Path('.artifacts/asymptotic-certificate.zip'))
    args = parser.parse_args()
    certificate = args.certificate.resolve()
    if not certificate.is_file():
        parser.error(f'download {certificate.name} first. See asymptotic/README.md.')
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1', 'PYTHONUNBUFFERED': '1'}
    if args.mode != 'delta':
        prior = out / 'catalogue'
        with ZipFile(certificate) as package:
            package.extractall(prior)
        verifier = prior / 'verify_deeper_transfer.py'
        assert verifier.read_bytes() == (TOOLS / verifier.name).read_bytes()
        subprocess.run([sys.executable, verifier, args.mode], cwd=prior, env=env, check=True)
    if args.mode in ('all', 'delta'):
        refinement = out / 'refinement'
        shutil.copytree(TOOLS, refinement, ignore=shutil.ignore_patterns('__pycache__'))
        shutil.copyfile(certificate, refinement / 'previous.zip')
        shutil.copyfile(ROOT / 'delta.json', refinement / 'delta.json')
        verifier = refinement / 'verify_exact_exterior_delta.py'
        subprocess.run([sys.executable, verifier], cwd=refinement, env=env, check=True)
        bound = json.loads((ROOT / 'delta.json').read_text())['bound']
        print(f'PASS: asymptotic upper bound {bound}.', flush=True)


if __name__ == '__main__':
    main()
