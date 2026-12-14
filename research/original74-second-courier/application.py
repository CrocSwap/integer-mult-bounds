# SPDX-License-Identifier: Apache-2.0
"""Apply the shared stop to a freshly prepared #7848 verification tree."""
import argparse
from fractions import Fraction
import gzip
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import runpy
import shutil
import sys
import subprocess
import os

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent / 'original74-deep46-chart373'
WORD = 'a04d6dc58743270628fb88f08cb922d0d38dd8f9a6374f127fd2a4864893a1a3'
BASE = '5ab1da9cae4ffb118ce79270108f879e50365c8adcb89d02d78158ffb0908d8c'
CLAIM = '0.0036537086433'
OLD = '0.0036527403111'
FEE = {1: 17, 3: -51, 4: -17, 6: 34}


def read(path):
    raw = path.read_bytes()
    return json.loads(gzip.decompress(raw) if path.suffix == '.gz' else raw)


def save(path, data):
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + '\n')


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def parent_engine():
    spec = importlib.util.spec_from_file_location('original74', PARENT/'application/check.py')
    engine = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(engine)
    assert engine.CANDIDATE == BASE and engine.A.CLAIM == OLD
    return engine


def substitute(source, edits):
    for anchor, replacement, count in edits:
        if source.count(anchor) != count:
            raise ValueError('Unexpected #7848 source multiplicity: ' + anchor)
        source = source.replace(anchor, replacement)
    compile(source, '<shared-stop>', 'exec')
    return source


def signed(source):
    # Rebuild #7848 inside the signed caller and compare registered positions.
    previous = "  assert diff(after['P'],bill45['P'])=={1: -34, 2: 34, 3: -17, 4: -17, 5: 17}"
    bridge = f"""  parent=read(FROZEN/'7848-WORD.json.gz')
  assert sha256(canonical(parent)).hexdigest()=='{BASE}'
  inventory=ind.native(parent)
  assert normal(inventory)==read(FROZEN/'7848-NATIVE.json')['native'] and not inventory['bad_inputs']
  original=ind.invoices(parent,C,inventory)
  assert normal(original)==read(FROZEN/'7848-SIGNED.json')['price']['after']
  assert diff(original['P'],bill45['P'])=={{1:-34,2:34,3:-17,4:-17,5:17}}
  assert original['T']==after['T'] and original['S']==1424 and not original['empty_root_credits']
  assert sum(original['P'].values())==110264 and diff(after['P'],original['P'])=={FEE!r}"""
    return substitute(source, [
        (BASE, WORD, 1), (OLD, CLAIM, 1),
        ("sum(after['P'].values())==110264", "sum(after['P'].values())==110247", 1),
        ("for label in ('7645','7657'):", "for label in ('7645','7657','7848'):", 1),
        (previous, bridge, 1),
    ])


def final(source):
    validation = """    parent=read(root/'frozen-composition/7848-FINAL.json')
    assert native['second_courier_status']=='PASS_SHARED_STOP_ON_7848_NATIVE'
    assert native['parent_7848_canonical_sha256']==parent['candidate_canonical_sha256']
    assert native['original_7848_operand_clocks']==435 and native['original_7848_clear_rows']==74
    paths=native['charts']['second_courier_compositions']
    assert len(paths)==3 and all(x['columns']==x['adjoint_columns']==512 and x['absolute_phase_verified'] for x in paths.values())
    assert Q(price['public_claim_gate']['claim'])>Q(parent['raw_crossing'][1])
    assert ordinary==read(root/'DERIVATION.json')['ordinary']
"""
    return substitute(source, [
        (OLD, CLAIM, 3), ('110264', '110247', 2),
        ("    assert ordinary==read(root/'DERIVATION.json')['ordinary']\n", validation, 1),
        ("complete_paid_delta_over_7657={1: -34, 2: 34, 3: -17, 4: -17, 5: 17}",
         "complete_paid_delta_over_7657={1:-17,2:34,3:-68,4:-34,5:17,6:34}", 1),
        ("status='PASS_CONTACT_ON_7657_FINAL',", """status='PASS_SHARED_STOP_ON_7848_FINAL',
                predecessor_7848=parent['candidate_canonical_sha256'],
                original_7848_raw=parent['raw_crossing'],
                complete_paid_delta_over_7848={1:17,3:-51,4:-17,6:34},
                ordinary_change_over_7848=ordinary-parent['ordinary_bound'],
                tape_change_over_7848={k:tape[k]-parent['tape'][k] for k in fields},""", 1),
    ])


def prepare(work):
    engine = parent_engine()
    engine.prepare(PARENT, work)
    app = work / 'application'
    frozen = app / 'frozen-composition'
    parent = read(frozen/'CANDIDATE-WORD.json.gz')
    child = read(HERE/'candidate.json.gz')
    assert engine.digest(engine.canonical(parent)) == BASE
    assert engine.digest(engine.canonical(child)) == WORD
    for name, target in [('native-science','NATIVE'), ('signed-science','SIGNED'), ('FINAL','FINAL')]:
        shutil.copyfile(PARENT/'receipts'/(name+'.json'), frozen/('7848-'+target+'.json'))
    for ext in ['WORD.json.gz', 'INVOICE.json']:
        shutil.copyfile(frozen/('CANDIDATE-'+ext), frozen/('7848-'+ext))
    tally = runpy.run_path(str(PARENT/'sources/7647/application/source/recount.py'))
    caller = read(PARENT/'inputs/caller.json')
    old, new = [tally['invoice'](word, caller) for word in (parent, child)]
    for key in ('calls','life','peak','targets','native_targets','owned_rise','caller_paid','caller_targets'):
        assert old[key] == new[key], key
    diff = tally['difference']
    assert diff(new['paid'], old['paid']) == FEE
    assert diff(new['events'], old['events']) == {'MOVE':-1,'ADD':2}
    assert new['calls']==17 and new['life']==74 and new['peak']==50
    scalar = new['scalar_upper'] - old['scalar_upper']
    assert scalar == 48
    ordinary = read(frozen/'7848-FINAL.json')['ordinary_bound'] + 17*(scalar-1000)
    save(app/'DERIVATION.json', dict(ordinary=ordinary, scalar_delta=scalar, native_move_delta=-1,
         prior_events=len(parent['program']),candidate_events=len(child['program'])))
    invoice = read(frozen/'7848-INVOICE.json')
    assert {int(k):v for k,v in invoice['paid'].items()} == old['paid']
    invoice['paid'] = {str(k):v for k,v in new['paid'].items()}
    assert invoice['paid'] == read(HERE/'receipts/GATE.json')['paid']
    save(frozen/'CANDIDATE-INVOICE.json',invoice)
    for dest in [frozen/'CANDIDATE-WORD.json.gz',app/'producer54/reroute/WORD.json.gz']:
        shutil.copyfile(HERE/'candidate.json.gz',dest)
    native = runpy.run_path(str(HERE/'native.py'))['adapt']
    for path, adapt in [(app/'producer54/validation_native/run.py', lambda text: native(text,WORD)),
                         (app/'producer54/validation_signed/run.py', signed), (app/'final_application.py',final)]:
        path.write_text(adapt(path.read_text()))
    driver = app/'producer54/validation_native/run.py'
    first, second = runpy.run_path(str(HERE/'native.py'))['split_native'](driver.read_text())
    driver.with_name('grid.py').write_text(first)
    driver.write_text(second)
    pins = {str(p.relative_to(app)):digest(p) for p in sorted(app.rglob('*')) if p.is_file()}
    save(work/'CUSTODY.json',dict(candidate=WORD,prepared=pins))
    print('PASS_PREPARED_SHARED_STOP', WORD, ordinary, flush=True)


def verify(stage, work):
    if stage == 'grid':
        prepare(work)
        app = work/'application'
        driver = app/'producer54/validation_native/grid.py'
        isolated = app/'isolated'
        subprocess.run([sys.executable, '-I', '-B', '-X', 'pycache_prefix=' + str(isolated/'pycache'),
                        str(driver)], cwd=app, env=dict(os.environ, TMPDIR=str(isolated)), check=True)
        receipt = driver.with_name('GRID.json')
        custody = read(work/'CUSTODY.json')
        custody['prepared'][str(receipt.relative_to(app))] = digest(receipt)
        save(work/'CUSTODY.json', custody)
        return
    engine = parent_engine()
    engine.CANDIDATE = WORD
    engine.A.CLAIM = CLAIM
    engine.stage(stage, PARENT, work)
    if stage == 'signed':
        result = read(work/'FINAL.json')
        assert result['status'] == 'PASS_SHARED_STOP_ON_7848_FINAL'
        assert Fraction(result['claim']) == Fraction(CLAIM) < Fraction(result['framework_claim'])
    print('PASS_SHARED_STOP_' + stage.upper(), flush=True)


if __name__ == '__main__':
    assert __debug__ and sys.version_info[:2] == (3,12) and sys.dont_write_bytecode
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('prepare','grid','native','signed'))
    parser.add_argument('work',type=Path)
    args = parser.parse_args()
    if args.stage == 'prepare':
        prepare(args.work.resolve())
    else:
        verify(args.stage, args.work.resolve())
