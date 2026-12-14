# SPDX-License-Identifier: Apache-2.0
"""Transfer DreamingOfClouds' #7615 shared courier stop onto the exact #7848 word."""
import argparse
from collections import Counter
from fractions import Fraction
import gzip
import hashlib
import json
from pathlib import Path
import runpy

PARENT = '5ab1da9cae4ffb118ce79270108f879e50365c8adcb89d02d78158ffb0908d8c'
ORIGINAL = 'e20f3f9240ac3f5fa4bbd7ab9b5550d660886901bb209f335409c329ac45d9cd'
CHECKER = 'b657117ba89a85b0cf2459236e0f117cff1c4c46b208449b2484c415e3136a3d'
GATE = 'f651f5e3fc15979d1ec5df13f4b04ec8eee693e2ea3fe193a71a1454299b7fc6'
FINAL = '81891fbbd18a6832207d84e737b3e73d5c9f5b0cb47f0dd4f73110da0867291b'
CALLER = '255d89f38cd45e38e5770f559bc43dc217e989032359768cdc7e8cdfd64b47bc'
MOVE_FEE = {1:1, 3:-3, 4:-1, 6:2}


def mv(role, source, end):
    return ['MOVE', role, source, end, False]


def add(target, source, coefficient, chart):
    return ['ADD', target, source, coefficient, chart]


DROP = {
    40447:mv(1250,3,744), 40448:add(1125,1250,'-1',744),
    41041:mv(1250,744,746), 41042:add(452,1250,'2',746),
    41366:mv(1464,744,916), 41385:mv(532,3,744),
    41386:add(532,363,'1',744), 41387:mv(532,744,746),
}
INSERT = {
    41296:[add(532,1464,'-2',3), add(1464,1250,'-2',3)],
    41366:[mv(1464,744,746), mv(1250,3,746), add(1464,1250,'2',746),
           add(452,1250,'2',746), mv(532,3,746), add(532,1464,'2',746), mv(1464,746,916)],
}
ANCHORS = {
    41078:mv(134,3,373), 41079:add(134,329,'-1/2',373), 41170:mv(329,373,733),
    42115:mv(134,373,913), 41462:mv(990,260,719), 41465:mv(226,260,719),
    41466:add(473,226,'1',719), 41467:add(990,226,'-1',719),
    45735:mv(990,907,127), 45736:mv(226,719,127), 47994:mv(46,513,127),
    41296:mv(1464,3,744), 41297:add(1125,1464,'1/2',744),
    41365:add(1464,363,'1/2',744), 41368:add(1464,935,'-1',916),
    41388:add(532,452,'-2',746), 42121:mv(1125,744,1070),
    42123:add(1125,1109,'-1',1070), 44794:mv(1250,746,207), 44796:add(1250,969,'1/2',207),
}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':')).encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pinned(path, expected):
    raw = path.read_bytes()
    if path.suffix == '.gz':
        raw = gzip.decompress(raw)
    require(digest(raw) == expected, f'source mismatch at {path}')
    return raw


def operands(event):
    return event[1:3] if event[0] in ('ADD','COPY') else event[1:2]


def splice(parent):
    tape = parent['program']
    require(len(tape) == 76672 and all(tape[i] == e for i,e in (DROP|ANCHORS).items()), 'parent clocks or anchors')
    out, kept, inserted = [], {}, {}
    for i, event in enumerate(tape):
        for k, new in enumerate(INSERT.get(i, [])):
            inserted[i,k] = len(out)
            out.append(new)
        if i not in DROP:
            kept[i] = len(out)
            out.append(event)
    return dict(parent, program=out), kept, inserted


def private_clocks(word):
    return [i for i,e in enumerate(word['program']) if e[0] == 'COPY' or max(operands(e)) >= word['public']]


def first_reads(parent, candidate, kept, inserted, old, new):
    returns = {1464:(inserted[41366,6], 41368), 532:(inserted[41366,5], 41388),
               452:(inserted[41366,3], 41388), 1250:(inserted[41366,3], 44796),
               1125:(kept[41297], 42123)}
    details = {}
    for role,(exit_index, clock) in returns.items():
        tape = candidate['program']
        first = next(i for i in range(exit_index+1,len(tape)) if tape[i][0] in ('ADD','COPY','SCALE') and role in operands(tape[i]))
        require(first == kept[clock], f'first post-return scalar read of {role}')
        a, b = old['readings'][clock], new['readings'][first]
        require(a == b, f'exterior operand versions at {clock}')
        slot = operands(tape[first]).index(role)
        details[role] = dict(exit_candidate_clock=exit_index, first_scalar_parent_clock=clock,
                             first_scalar_candidate_clock=first, first_scalar=tape[first],
                             nonzero_columns=len(b[slot]), row_sha256=digest(canonical(b[slot])))
    # The recipient stops at 746 with original+363; compare the operands of the
    # original and encoded ADDs, rather than only comparing an endpoint.
    row = lambda replay, i, j: Counter(dict(replay['readings'][i][j]))
    x, y = (row(new,inserted[41296,0],j) for j in (0,1))
    u = row(new,inserted[41296,1],1)
    def linear(*terms):
        out = Counter()
        for scalar, vector in terms:
            out.update({key:scalar*value for key,value in vector.items()})
        return {k:v for k,v in out.items() if v}
    d = row(old,41365,1)
    require(x == row(old,41385,0) and y == row(old,41296,0) and u == row(old,40447,0), 'encode original operands')
    require(all((x,y,u,d)), 'zero test row')
    require(row(new,inserted[41366,5],0) == linear((1,x),(-2,y)), 'first encode survives route')
    require(row(new,inserted[41366,2],0) == linear((1,y),(-2,u),(Fraction(1,2),d)), 'coded 1464 before inverse on 746')
    require(row(new,inserted[41366,5],1) == linear((1,y),(Fraction(1,2),d)), 'decoded 1464 before inverse on 532')
    require(row(new,kept[41388],0) == linear((1,x),(1,d)), '532 return before its exterior read')
    return details


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--parent-package', type=Path, required=True)
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    p = args.parent_package
    closure = p/'sources/7647/closure/pr7644'
    parent = json.loads(pinned(p/'inputs/candidate.json.gz', PARENT))
    original = json.loads(pinned(closure/'retained/pr7605/data/word.json.gz', ORIGINAL))
    parent_gate = json.loads(pinned(p/'receipts/GATE.json', GATE))
    parent_final = json.loads(pinned(p/'receipts/FINAL.json', FINAL))
    caller = json.loads(pinned(p/'inputs/caller.json', CALLER))
    source = closure/'independent.py'
    pinned(source,CHECKER)
    engine = runpy.run_path(str(source))
    candidate, kept, inserted = splice(parent)
    raw = canonical(candidate)
    watch = set(ANCHORS) | set(DROP)
    priv_orig, priv_parent, priv_candidate = map(private_clocks,(original,parent,candidate))
    old = engine['replay'](parent, watch | set(priv_parent))
    new = engine['replay'](candidate, set(priv_candidate) | set(inserted.values()) | {kept[i] for i in watch if i in kept})
    orig = engine['replay'](original, set(priv_orig))
    for field in ('rows','erased','lifetime','owned_events','copies','targets','peak','rises','bad_helpers'):
        require(old[field] == new[field] == orig[field], f'original-74 replay {field}')
    require(len(new['erased']) == 74 and len(new['rows']) == 1569 and not new['bad_helpers'], 'endpoint counts')
    require(len(priv_parent) == len(priv_candidate) == len(priv_orig) == 630, 'private/COPY count')
    for i,j,k in zip(priv_orig,priv_parent,priv_candidate,strict=True):
        require(k == kept[j] and orig['readings'][i] == old['readings'][j] == new['readings'][k], 'private input versions')
    external = first_reads(parent,candidate,kept,inserted,old,new)
    delta = engine['signed_delta']
    fee = delta(old['paid'],new['paid'])
    require(fee == MOVE_FEE and delta(old['ops'],new['ops']) == {'ADD':2,'MOVE':-1}, 'measured native charge')
    require([e[1] for e in caller['events'] if e[0]=='J'] == list(range(1,18)) and caller['stages']==17, 'signed calls')
    paid = Counter({int(k):v for k,v in parent_gate['paid'].items()})
    targets = {int(k):v for k,v in parent_gate['targets'].items()}
    require(parent_gate['candidate'] == parent_final['candidate_canonical_sha256'] == PARENT, 'parent invoice binding')
    full_fee = {k:17*v for k,v in fee.items()}
    paid.update(full_fee)
    surplus = sum(k*n for k,n in targets.items()) - sum(k*n for k,n in paid.items())
    require(surplus == parent_gate['surplus'] == 1424 and parent_gate['empty_root_credits']==0, 'signed surplus')
    require(sum(paid.values()) == 110247 and sum(targets.values()) == 22461, 'signed totals')
    root = engine['crossing']({k:targets.get(k,0)-paid[k] for k in targets.keys()|paid.keys()})
    require(root[0] > Fraction(parent_final['raw_crossing'][1]), 'no gain over #7848')
    receipt = dict(status='PASS_ORIGINAL74_SHARED_STOP_LITERAL_AND_FIXED_CALLER_INVOICE', parent=PARENT,
                   original=ORIGINAL,candidate=digest(raw), signed_caller_sha256=CALLER, source_checker_sha256=CHECKER,
                   parent_invoice_gate_sha256=GATE, parent_final_sha256=FINAL,
                   parent_events=len(parent['program']), candidate_events=len(candidate['program']),
                   original_public_endpoints=candidate['public'], returned_owned=candidate['owned_fields'],
                   private_copy_versions=630, ordered_erased_rows_and_owners=74,
                   erased_sha256=digest(canonical(new['erased'])), ordered_lifetimes_sha256=digest(canonical(new['lifetime'])),
                   erase44={'field':new['erased'][44][0],'chart':new['erased'][44][1],
                            'unit902':str(Fraction(dict(new['erased'][44][2]).get(902,0),engine['GRID']))},
                   delete=DROP, insert_before=INSERT, exterior=external, native_fee=fee, native_op_delta={'ADD':2,'MOVE':-1},
                   paid=paid, targets=targets, paid_delta=full_fee, productive_delta={}, surplus=surplus, empty_root_credits=0,
                   projected_directed_crossing=list(map(str,root)), parent_upper=parent_final['raw_crossing'][1],
                   remaining=['physical columns, compositions and absolute phase','native precision, fixed tape, caller and outer application','independent replay'])
    require(receipt['erase44'] == {'field':1557,'chart':595,'unit902':'-3/2'}, 'original CLEAR 44 discriminator')
    args.out.mkdir(exist_ok=True,parents=True)
    (args.out/'candidate.json.gz').write_bytes(gzip.compress(raw,compresslevel=9,mtime=0))
    (args.out/'GATE.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
    print(receipt['status'],receipt['candidate'],receipt['projected_directed_crossing'],flush=True)


if __name__ == '__main__':
    main()
