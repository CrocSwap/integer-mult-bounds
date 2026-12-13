# SPDX-License-Identifier: Apache-2.0
"""Replay a new word with the source-bound #7848 supplier application."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile

PACKAGE = Path(__file__).resolve().parent
PARENT = PACKAGE.parent / 'original74-deep46-chart373'
RECEIPTS = PACKAGE / 'receipts'
WORD = 'a04d6dc58743270628fb88f08cb922d0d38dd8f9a6374f127fd2a4864893a1a3'


def read(path):
    return json.loads(path.read_bytes())


def execute(script, *args, capture=False):
    return subprocess.run([sys.executable, '-I', '-B', str(PACKAGE / script), *map(str, args)],
                          check=True, stdout=subprocess.PIPE if capture else None).stdout


def gate():
    with tempfile.TemporaryDirectory(prefix='croc-746-gate-') as name:
        work = Path(name)
        execute('shared_stop.py', '--parent-package', PARENT, '--out', work)
        assert read(work/'GATE.json') == read(RECEIPTS/'GATE.json')
        raw = gzip.decompress((work/'candidate.json.gz').read_bytes())
        assert hashlib.sha256(raw).hexdigest() == WORD
        assert raw == gzip.decompress((PACKAGE/'candidate.json.gz').read_bytes())
    print('PASS_SHARED_STOP_REGISTERED_GATE', flush=True)


def independent():
    with tempfile.TemporaryDirectory(prefix='croc-746-blind-') as name:
        invoice = Path(name) / 'signed-invoice.json'
        old = read(PARENT/'receipts/signed-science.json')['price']['after']
        invoice.write_bytes((json.dumps(old, indent=2, sort_keys=True) + '\n').encode())
        files = {'input.json.gz': PARENT/'inputs/candidate.json.gz',
                 'candidate.json.gz': PACKAGE/'candidate.json.gz',
                 'caller.json': PARENT/'inputs/caller.json', 'signed-invoice.json': invoice}
        freeze = read(RECEIPTS/'FREEZE.json')
        assert freeze['candidate'] == WORD
        assert {k: hashlib.sha256(v.read_bytes()).hexdigest() for k, v in files.items()} == freeze['inputs']
        args = ('--base', files['input.json.gz'], '--candidate', files['candidate.json.gz'],
                '--caller', files['caller.json'], '--invoice', invoice)
        evidence = json.loads(execute('independent.py', *args, capture=True))
        assert evidence['result'] == 'PASS'
        assert evidence == json.loads(gzip.decompress((RECEIPTS/'independent.json.gz').read_bytes()))
        full = json.loads(execute('multiply.py', *args, capture=True))
        assert full['result'] == 'PASS' and full == read(RECEIPTS/'multiply.json')
        new = read(RECEIPTS/'signed-science.json')['price']['after']
        for key in ('P', 'T', 'S', 'empty_root_credits'):
            assert full['before'][key] == old[key] and full['after'][key] == new[key], key
        gate = read(RECEIPTS/'GATE.json')
        assert new['P'] == gate['paid'] and new['T'] == gate['targets']
        one = evidence['rank_accounting']['independent_one_word_delta']
        assert full['invocations'] == evidence['targets']['joints'] == 17
        assert {rank: count * full['invocations'] for rank, count in one['P'].items()} == gate['paid_delta']
        assert one['T'] == {} and one['S'] == 0
    print('PASS_SHARED_STOP_REGISTERED_INDEPENDENT', flush=True)


def application(stage):
    # Both commands are children of the same registered package driver.
    cookie = hashlib.sha256(f'{os.getuid()}/{os.getppid()}/{PACKAGE}'.encode()).hexdigest()
    scratch = Path(tempfile.gettempdir()).resolve() / ('croc-746-' + cookie)
    marker = scratch / 'owner.json'
    identity = {'candidate': WORD, 'package': str(PACKAGE)}
    if stage == 'grid':
        scratch.mkdir(mode=0o700)
        with marker.open('x') as stream:
            json.dump(identity, stream)
    else:
        info = scratch.lstat()
        assert stat.S_ISDIR(info.st_mode) and info.st_uid == os.getuid()
        assert stat.S_IMODE(info.st_mode) == 0o700
        assert marker.is_file() and not marker.is_symlink() and read(marker) == identity
    work = scratch / 'work'
    execute('application.py', stage, work)
    if stage == 'grid':
        print('PASS_SHARED_STOP_REGISTERED_GRID', flush=True)
        return
    expected = [stage + '-science.json']
    if stage == 'signed':
        expected += ['DIRECTED-PRICE.json', 'FINAL.json']
    for name in expected:
        assert read(work/name) == read(RECEIPTS/name), name
    if stage == 'signed':
        print(json.dumps(read(work/'FINAL.json'), sort_keys=True), flush=True)
        shutil.rmtree(scratch)
    print('PASS_SHARED_STOP_REGISTERED_' + stage.upper(), flush=True)


if __name__ == '__main__':
    if not __debug__ or sys.version_info[:2] != (3, 12):
        raise RuntimeError('CPython 3.12 with assertions required')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('gate', 'independent', 'grid', 'native', 'signed'))
    stage = parser.parse_args().stage
    if stage == 'gate':
        gate()
    elif stage == 'independent':
        independent()
    else:
        application(stage)
