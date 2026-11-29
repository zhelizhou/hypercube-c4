#!/usr/bin/env python3
"""Check the Q8 witness, local refutations, and exact price certificate."""

import argparse
import gzip
from itertools import combinations
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parent
TOOLS = ROOT / 'tools'
INSTANCES = ROOT / 'instances'
CERTIFICATE = ROOT / 'certificate'
MARGIN = '782808475930428709/4209067950080000000000'


def verify_witness():
    rows = (ROOT / 'witness-682.edges').read_text().splitlines()
    edges = {tuple(sorted(map(int, row.split()))) for row in rows}
    assert len(rows) == len(edges) == 682
    assert all(0 <= u < v < 256 and (u ^ v).bit_count() == 1 for u, v in edges)
    checked = 0
    for a, b in combinations((1 << i for i in range(8)), 2):
        for v in range(256):
            if v & (a | b):
                continue
            u, w, x = v | a, v | b, v | a | b
            assert len({(v, u), (v, w), (u, x), (w, x)} & edges) in (1, 3)
            checked += 1
    assert checked == 1792
    print(f'PASS: 682-edge witness, {checked:,} squares checked.', flush=True)


def run(command, out, name, *, cwd=None):
    log = out / f'{name}.log'
    with log.open('w', encoding='utf-8') as stream:
        result = subprocess.run(command, cwd=cwd, stdout=stream, stderr=subprocess.STDOUT,
                                env={**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'})
    if result.returncode:
        raise SystemExit(f'{name} failed. See {log}')


def verify_criterion(out, certificate, transcript):
    checker = TOOLS / 'finite8_degree_augmentation/check_B684_certificate.py'
    run([sys.executable, checker, certificate, transcript], out, 'criterion')
    result = json.loads((certificate / 'FINAL_CRITERION_CHECK.json').read_text())
    assert result['exact_safe_margin'] == MARGIN
    print(f'PASS: exact separation margin {MARGIN}.', flush=True)


def verify_q6(out, archive_path):
    work = out / 'q6'
    shutil.copytree(TOOLS / 'q6', work)
    instances = work / 'q6_sources/q8_upper_independent/results'
    shutil.copytree(INSTANCES / 'results', instances)
    expected = {path.with_suffix('.drat').name for path in instances.glob('*.cnf')}
    assert len(expected) == 23
    with tarfile.open(archive_path) as archive:
        archive.extractall(instances, [archive.getmember(name) for name in sorted(expected)],
                           filter='data')
    new_inputs = sorted((INSTANCES / 'gate').glob('q6_gate_*.cnf'))
    assert len(new_inputs) == 4
    for cnf in new_inputs:
        shutil.copyfile(cnf, instances / cnf.name)
        with gzip.open(cnf.with_suffix('.drat.gz'), 'rb') as source, \
             (instances / cnf.with_suffix('.drat').name).open('wb') as dest:
            shutil.copyfileobj(source, dest)
    run(['bash', work / 'reproduce.sh'], out, 'q6-replay', cwd=work)
    result = json.loads((work / 'FRESH_REPLAYS.json').read_text())
    assert result['case_count'] == 27 and result['verified_additions'] == 4578141
    print('PASS: 27 Q6 inputs reconstructed, 4,578,141 RUP additions checked.', flush=True)


def verify_q4(out):
    out.mkdir(exist_ok=True)
    data = out / 'certificate'
    shutil.copytree(CERTIFICATE, data)
    exe = out / 'independent_q4'
    source = TOOLS / 'finite8_full_oracle_independent/independent_q4.cpp'
    run(['g++', '-std=c++17', '-O2', source, '-o', exe], out, 'q4-build')
    run([exe, data / 'oracle_matrices.txt', '--linear', data / 'oracle_linear.txt'], out, 'q4')
    verify_criterion(out, data, out / 'q4.log')
    print('PASS: complete Q4 maximization.', flush=True)


def verify_prices(out, archive_path):
    scope = out / 'pricing-inputs'
    shutil.copytree(INSTANCES / 'pricing', scope)
    with tarfile.open(archive_path) as archive:
        archive.extractall(scope, filter='data')
    rebuilt = out / 'pricing-rebuilt'
    builder = TOOLS / 'finite8_root_checks/reconstruct_exact_dual.py'
    run([sys.executable, builder, scope, rebuilt], out, 'reconstruct')
    for name in ('oracle_matrices.txt', 'oracle_linear.txt'):
        assert (rebuilt / name).read_bytes() == (CERTIFICATE / name).read_bytes(), name
    verify_criterion(out, rebuilt, CERTIFICATE / 'complete_oracle.stdout.txt')
    print('PASS: exact reconstruction matches both Q4 query files.', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', nargs='?', default='quick',
                        choices=['quick', 'q6', 'q4', 'reconstruct', 'all'])
    parser.add_argument('--out', type=Path, help='new directory for replay logs and outputs')
    parser.add_argument('--artifacts', type=Path, default=Path('.artifacts'))
    args = parser.parse_args()
    if args.mode != 'quick' and args.out is None:
        parser.error('--out is required for this mode')
    artifacts = args.artifacts.resolve()
    if args.mode in ('quick', 'all'):
        verify_witness()
        subprocess.run([sys.executable, TOOLS / 'check_geometry.py', INSTANCES / 'pricing'], check=True)
    if args.mode == 'quick':
        with TemporaryDirectory() as tmp:
            out = Path(tmp)
            data = out / 'certificate'
            shutil.copytree(CERTIFICATE, data)
            verify_criterion(out, data, data / 'complete_oracle.stdout.txt')
        return
    for mode, name in [('q6', 'q8-traces.tar.gz'), ('reconstruct', 'q8-pricing-inputs.tar.gz')]:
        if args.mode in (mode, 'all') and not (artifacts / name).is_file():
            parser.error(f'{name} is required in {artifacts}. See q8/README.md.')
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    if args.mode in ('q4', 'all'):
        verify_q4(out / 'q4-results' if args.mode == 'all' else out)
    if args.mode in ('reconstruct', 'all'):
        results = out / 'price-results' if args.mode == 'all' else out
        results.mkdir(exist_ok=True)
        verify_prices(results, artifacts / 'q8-pricing-inputs.tar.gz')
    if args.mode in ('q6', 'all'):
        verify_q6(out, artifacts / 'q8-traces.tar.gz')


if __name__ == '__main__':
    main()
