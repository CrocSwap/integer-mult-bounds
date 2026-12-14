# SPDX-License-Identifier: Apache-2.0
"""Extend the authenticated #7848 native replay to the shared 532/1250/1464 courier.

The joint shared stop and the shear coefficients are from DreamingOfClouds'
#7615 construction. This adapter binds them to the literal original-74 word.
No external helper is needed by the generated application.
"""

PARENT = '5ab1da9cae4ffb118ce79270108f879e50365c8adcb89d02d78158ffb0908d8c'

RUNTIME = """
COURIER_FEE = {1: 1, 3: -3, 4: -1, 6: 2}
COURIER_DELETE = {
    40447: ['MOVE',1250,3,744,False],
    40448: ['ADD',1125,1250,'-1',744],
    41041: ['MOVE',1250,744,746,False],
    41042: ['ADD',452,1250,'2',746],
    41366: ['MOVE',1464,744,916,False],
    41385: ['MOVE',532,3,744,False],
    41386: ['ADD',532,363,'1',744],
    41387: ['MOVE',532,744,746,False],
}
COURIER_INSERT = {
    41296: [
        ['ADD',532,1464,'-2',3],
        ['ADD',1464,1250,'-2',3],
    ],
    41366: [
        ['MOVE',1464,744,746,False],
        ['MOVE',1250,3,746,False],
        ['ADD',1464,1250,'2',746],
        ['ADD',452,1250,'2',746],
        ['MOVE',532,3,746,False],
        ['ADD',532,1464,'2',746],
        ['MOVE',1464,746,916,False],
    ],
}


def courier_splice(parent):
    program = parent['program']
    anchors = {41296:['MOVE',1464,3,744,False], 41297:['ADD',1125,1464,'1/2',744],
               41365:['ADD',1464,363,'1/2',744], 41388:['ADD',532,452,'-2',746]}
    need(len(program) == 76672 and all(program[i] == e for i,e in (COURIER_DELETE | anchors).items()),
         'Literal parent deletion, contact, and first exterior clocks')
    tagged = []
    serial = -100000
    for i,event in enumerate(program):
        for added in COURIER_INSERT.get(i, ()):
            tagged.append((serial,added))
            serial -= 1
        if i not in COURIER_DELETE:
            tagged.append((i,event))
    need(serial == -100009 and len(set(i for i,_ in tagged)) == len(tagged) == 76673,
         'Every retained clock and all nine fresh event tags are unique')
    return tagged


def courier_project(tagged, local):
    origins = [(tagged[i][0] if i >= 0 else i, e) for i,e in local]
    need(len({i for i,e in origins}) == len(origins), 'No origin collides across the composed edits')
    return origins


def courier_charts(parent_routes, new_routes):
    paths = {532:([(3,744),(744,746)],[(3,746)]),
             1250:([(3,744),(744,746)],[(3,746)]),
             1464:([(744,916)],[(744,746),(746,916)])}
    changed = [i for i in parent_routes if parent_routes[i] != new_routes[i]]
    need(changed == sorted(paths), 'Exactly two transit routes and one shared courier change')
    for role,(old,new) in paths.items():
        route = parent_routes[role]
        positions = [i for i in range(len(route)) if route[i:i+len(old)] == old]
        need(len(positions) == 1, 'Unique consecutive parent itinerary')
        i, = positions
        need(new_routes[role] == route[:i]+new+route[i+len(old):], 'Exact candidate itinerary')
    return {pair for role in changed for pair in parent_routes[role]+new_routes[role]}


def courier_physical(v, maps, report):
    ranks = {(3,744):3,(744,746):3,(3,746):6,(744,916):4,(746,916):1}
    for pair,rank in ranks.items():
        rows = [r for r in report if tuple(r['pair']) == pair]
        need(len(rows) == 1 and rows[0]['rank'] == rank and rows[0]['absolute_phase_verified']
             and rows[0]['columns'] == rows[0]['adjoint_columns'] == 512, 'All constituent signed charts')
    records = {}
    for name, left, right in (
        ('two_transit_registers', maps[3,744]+maps[744,746], maps[3,746]),
        ('split_shared_return', maps[744,746]+maps[746,916], maps[744,916]),
        ('encoded_source_to_return', maps[3,744]+maps[744,916], maps[3,746]+maps[746,916]),
    ):
        for a,b in ((left,right), (v.adjoint(left),v.adjoint(right))):
            v.equal(a,b,name+' exact signed action and absolute phase')
            for j in range(512):
                need(v.state(a,j) == v.state(b,j), name+' exact Gaussian column')
        records[name] = dict(columns=512, adjoint_columns=512, absolute_phase_verified=True)
    return records


def courier_operands(parent, word, local, audit):
    # Every event agrees outside this interval. Exact row and chart equality on
    # both sides of the interval certifies every exterior operand by induction.
    def capture(w, tags):
        events, boundaries = {}, {}
        def observer(i,e,rows,frames):
            if i in (40446,41388):
                boundaries[i] = (tuple(tuple(sorted(r.items())) for r in rows), tuple(frames))
            if 40446 <= i <= 41388 or i <= -100000:
                operands = e[1:3] if e[0] in ('ADD','COPY') else e[1:2]
                events[i] = tuple(dict(rows[r]) for r in operands)
        audit.courier_observer = observer
        try:
            replay, grid = audit.replay(w,tags,set())
        finally:
            audit.courier_observer = None
        return events, boundaries, replay
    old, ob, baseline = capture(parent,list(enumerate(parent['program'])))
    new, nb, candidate = capture(word,local)
    need(len(ob)==2 and ob==nb, 'All 1569 field rows and live chart locations match at both interval boundaries')
    need(baseline == candidate and list(baseline[2].items()) == list(candidate[2].items())
         and len(baseline[2])==74, 'Original ordered erasures, returns, lifetimes and COPY guards')
    def plus(a,b,q):
        result = dict(a)
        for k,v in b.items():
            value = Q(result.get(k,0)) + Q(q)*v
            need(value.denominator==1, 'Scaled native grid is integral')
            if value: result[k] = int(value)
            else: result.pop(k,None)
        return result
    t = old[40447][0]
    a = old[41296][0]
    s = old[41385][0]
    d = old[41365][1]
    funded = plus(a,t,-2)
    via = plus(funded,d,Q(1,2))
    returned = plus(a,d,Q(1,2))
    encoded = plus(s,a,-2)
    retained = sorted(set(old)-COURIER_DELETE.keys())
    expected = {41296:(funded,),
                41297:(plus(old[41297][0],t,1),funded),
                41365:(funded,d)}
    need(all(new[i]==expected.get(i,old[i]) for i in retained),
         'Every retained operand in program order, including funded source and target versions')
    expected_new = [(s,a),(a,t),(via,),(t,),(via,t),(old[41042][0],t),(encoded,),
                    (encoded,returned),(returned,)]
    need(all(new[-100000-k] == operands for k,operands in enumerate(expected_new)),
         'All nine new instructions read the required exact source and target versions')
    need(plus(encoded,returned,2)==plus(s,d,1) and plus(via,t,2)==returned,
         'Both shears decode exactly and return the two original payloads')
    need(old[41388] == (plus(s,d,1),plus(old[41042][0],t,2)),
         'First exterior 532/452 operands equal the literal predecessor values')
    return dict(interval=[40446,41388], retained_operand_events=len(retained),
                new_operand_events=len(expected_new), boundary_fields=len(ob[41388][0]),
                ordered_erased_rows=len(baseline[2]), all_returns_equal=True)


def courier_controls(word, local, audit, native, rejects, parent_replay, checked):
    result = {}
    for name,origin in [('missing_532_encode',-100000), ('missing_1250_encode',-100001),
                        ('missing_1250_decode',-100004), ('missing_452_credit',-100005),
                        ('missing_532_decode',-100007), ('reversed_532_decode',-100007),
                        ('wrong_1464_stop',-100002), ('missing_1464_return',-100008)]:
        k, = [k for k,(i,e) in enumerate(local) if i==origin]
        variant = list(local)
        if name == 'reversed_532_decode':
            e = list(variant[k][1])
            e[3]='-2'
            variant[k] = (origin,e)
        elif name == 'wrong_1464_stop':
            variant[k] = (origin,['MOVE',1464,744,916,False])
        else:
            del variant[k]
        bad = dict(word,program=[e for i,e in variant])
        def check():
            if name in ('wrong_1464_stop','missing_1464_return'):
                native(bad)
            else:
                actual,_ = audit.replay(bad,variant,checked)
                need(actual==parent_replay, 'Complete predecessor boundary')
        result['second_courier_'+name] = rejects(check)
    return result

"""


def adapt(text, candidate_sha):
    if len(candidate_sha) != 64 or any(c not in '0123456789abcdef' for c in candidate_sha):
        raise ValueError('Expected a canonical SHA-256 hex digest')

    def change(old, new):
        nonlocal text
        if text.count(old) != 1:
            raise ValueError('Expected exactly one #7848 source anchor '+repr(old))
        text = text.replace(old,new)

    change(f"EXPECTED='{PARENT}'",f"EXPECTED='{candidate_sha}'")
    change('def charts(vendor,word):', RUNTIME+REPEATED_AUDIT+'\ndef charts(vendor,word):')
    change('    prior_routes=routes(prior)',
           """    prior_routes=routes(prior)
    immediate_routes=routes(read(ROOT/'frozen-composition/7848-WORD.json.gz'))
    affected |= courier_charts(immediate_routes,new_routes)""")
    change('prior_routes[role]!=new_routes[role]', 'prior_routes[role]!=immediate_routes[role]')
    change('for role in direct_changed for pair in prior_routes[role]+new_routes[role]',
           'for role in direct_changed for pair in prior_routes[role]+immediate_routes[role]')
    change("return {'contact_compositions':contact_compositions",
           "return {'second_courier_compositions':courier_physical(interpreter,maps,report),'contact_compositions':contact_compositions")
    change("        need(new==dict(prior,program=[e for _,e in local])",
           """        immediate=read(ROOT/'frozen-composition/7848-WORD.json.gz')
        need(sha256(canonical(immediate)).hexdigest()=='"""+PARENT+"""','Authenticated original-74 #7848 parent')
        need(immediate==dict(prior,program=[e for _,e in local])""")
    change("        tagged=[(tagged[i][0],e) for i,e in local]",
           """        tagged=[(tagged[i][0],e) for i,e in local]
        second=courier_splice(immediate)
        need(new==dict(immediate,program=[e for _,e in second]), 'Exactly the literal joint shared-stop transfer')
        tagged=courier_project(tagged,second)
        local=courier_project(local,second)""")
    change("        need(all(N[k]==priorN[k] for k in",
           """        immediateN=I.native(immediate)
        immediate_receipt=read(ROOT/'frozen-composition/7848-NATIVE.json')
        need(normalized(immediateN)==immediate_receipt['native'] and immediate_receipt['word_canonical_sha256']==sha256(canonical(immediate)).hexdigest(),'Fresh #7848 admission and inventory')
        need(all(N[k]==immediateN[k] for k in ('public','helpers','rises','owned_peak','lifetimes','bad_inputs')) and delta(N['paid'],immediateN['paid'])==COURIER_FEE, 'Admitted candidate and measured shared-stop native fee')
        need(all(immediateN[k]==priorN[k] for k in""")
    change("and delta(N['paid'],priorN['paid'])==","and delta(immediateN['paid'],priorN['paid'])==")
    change("len(new['program'])==76672","len(immediate['program'])==76672 and len(new['program'])==76673")
    # The callback observes copies of exact pre-instruction rows. The retained
    # arithmetic, chart tests, and grid accounting execute on their usual path.
    change("('25 - (abs(value) & -abs(value)).bit_length()','26 - (abs(value) & -abs(value)).bit_length()')))",
           """('25 - (abs(value) & -abs(value)).bit_length()','26 - (abs(value) & -abs(value)).bit_length()'),(
            '        op, r = e[:2]\\n        ops[op] += 1',
            '        if globals().get("courier_observer") is not None:\\n            courier_observer(origin,e,rows,frames)\\n        op, r = e[:2]\\n        ops[op] += 1')))""")
    change("        forward_receipt=forward_endpoint(new,forward[0])",
           """        last,last_grid,immediate_forward,immediate_owned=support.inspect_owned_contacts(immediate,new,second,audit)
        need(last[0]==forward[0] and last_grid==grid and len(immediate_owned)==435, 'Same candidate and all protected immediate clocks')
        need(list(last[2].items())==list(immediate_forward[2].items()) and
             list(forward[2].items())==list(base_forward[2].items()) and
             list(fresh[2].items())==list(prior_forward[2].items()), 'Exact ordered original-74 erasures at every comparator')
        second_operands=courier_operands(immediate,new,second,audit)
        forward_receipt=forward_endpoint(new,forward[0])""")
    change("        controls.update(contact.faults(new,local,prior_forward,prior_owned,audit,I.native,rejects))",
           """        controls.update(contact.faults(new,local,prior_forward,prior_owned,audit,I.native,rejects))
        controls.update(courier_controls(new,second,audit,I.native,rejects,immediate_forward,immediate_owned))""")
    change('native=N,courier_operand_versions=', """native=N,second_courier_status='PASS_SHARED_STOP_ON_7848_NATIVE',parent_7848_canonical_sha256='"""+PARENT+"""',second_courier_native_paid_delta=COURIER_FEE,second_courier_operands=second_operands,original_7848_operand_clocks=len(immediate_owned),original_7848_clear_rows=len(immediate_forward[2]),courier_operand_versions=""")
    compile(text,'<shared-stop native application>','exec')
    return text


# Keep the original #7605 comparison. Repeated traces use the same source,
# with a separate adaptation record bound into the sealed grid handoff.
REPEATED_AUDIT = '''
def repeated_audit(archive):
    edits = tuple((e["before"], e["after"]) for e in PATCHES[-1]["edits"])
    # For a nonempty sparse row, d = gcd(abs(x) for x in row.values()).
    # lcm_x(grid/gcd(grid,x)) = grid/gcd(grid,d), and v2(d) = min_x v2(x).
    edits += (
        ("sum(abs(x) for x in row.values())", "sum(map(abs, row.values()))"),
        ("        for value in row.values():",
         "        if row:\\n            value = gcd(*row.values())"),
        ("            product = {}",
         "            num, den = q.numerator, q.denominator\\n            product = {}"),
        ("divmod(value * q.numerator, q.denominator)", "divmod(value * num, den)"),
    )
    engine = module("producer_forward_repeated", archive/"audit_native.py", edits)
    record = PATCHES.pop()
    need(record["source_sha256"] == PATCHES[-1]["source_sha256"], "Same grid source")
    return engine, record

'''


def split_native(text):
    """Run the grid and its dependent fault checks in a separate process."""
    def offset(anchor):
        assert text.count(anchor) == 1, anchor
        return text.index(anchor)

    start = offset('        oldN,peerN,baselineN,N=map(')
    grid = offset('        derived,_=derive(new)')
    repeat = offset('        courier_versions=contact.courier_versions(')
    caller = offset("        caller_path=rank9/'dyadic/CALLER.json'")
    controls = offset('        controls=support.negatives(')
    later = offset('        for name,event in(')
    assert start < grid < repeat < caller < controls < later
    first = (text[:start] + text[grid:repeat] +
             "        audit,repeated_record=repeated_audit(archive)\n" +
             text[repeat:caller] + text[controls:later]) + """
        need(all(controls.values()), 'Grid and route controls')
        return normalized(dict(word=EXPECTED, grid=grid, derived=derived, controls=controls,
            second_operands=second_operands, courier_versions=courier_versions,
            forward=forward_receipt, patches=PATCHES, repeated_record=repeated_record,
            counts=[len(immediate_owned),len(immediate_forward[2]),len(prior_owned),
                    len(prior_forward[2]),len(protected),len(base_forward[2])]))

if __name__=='__main__':
    STARTED=time.time()
    (HERE/'GRID.json').write_text(json.dumps(run(), sort_keys=True))
    print('PASS_SHARED_STOP_GRID_CONTROLS',flush=True)
"""
    join = """
        part=read(HERE/'GRID.json')
        need(part['word']==EXPECTED and part['patches'][:-1]==PATCHES, 'Same word and adapters')
        PATCHES.append(part['patches'][-1])
        need(repeated_audit(archive)[1]==part['repeated_record'], 'Same repeated grid adapter')
        grid,derived,forward_receipt=part['grid'],part['derived'],part['forward']
        second_operands,courier_versions=part['second_operands'],part['courier_versions']
        controls=part['controls']
"""
    tail = text[later:]
    for index, expr in enumerate(('immediate_owned','immediate_forward[2]','prior_owned',
                                  'prior_forward[2]','protected','base_forward[2]')):
        key = 'len(' + expr + ')'
        assert tail.count(key) == 1
        tail = tail.replace(key, "part['counts'][%d]" % index)
    second = text[:grid] + join + text[caller:controls] + tail
    for script in (first, second):
        compile(script, '<split native>', 'exec')
    return first, second
