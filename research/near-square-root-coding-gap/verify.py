"""Replay the epoch and unit-capacity reductions on small linear tape traces."""

from collections import defaultdict
from dataclasses import dataclass
from itertools import product

FIELD = 3
IDENTITY = ((1, 0), (0, 1))
ADD_TWICE = ((1, 0), (2, 1))


@dataclass(frozen=True)
class Step:
    heads: tuple[int, int]
    matrix: tuple[tuple[int, int], tuple[int, int]] = IDENTITY


@dataclass(frozen=True)
class Gate:
    owner: int
    terms: tuple[tuple[int, int], ...] = ()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def transpose_trace(side):
    """Slow fixture. Each destination gets two copies of 2x, yielding x."""
    heads = (0, 0)
    trace = []
    for row, column in product(range(side), repeat=2):
        target = (row * side + column, column * side + row)
        for _ in range(max(abs(a - b) for a, b in zip(heads, target))):
            trace.append(Step(heads))
            heads = tuple(a + (a < b) - (a > b) for a, b in zip(heads, target))
        trace.extend((Step(heads, ADD_TWICE), Step(heads, ADD_TWICE)))
    return trace


def check_head_moves(trace):
    previous = (0, 0)
    for step in trace:
        require(
            all(abs(a - b) <= 1 for a, b in zip(previous, step.heads)),
            "nonlocal head move",
        )
        previous = step.heads


def epoch_blocks(trace, side):
    return [
        [(tape, head // side + offset)
         for tape, head in enumerate(trace[start].heads)
         for offset in (-1, 0, 1)]
        for start in range(0, len(trace), side)
    ]


def coarse_graph(blocks, side):
    vertices = len(blocks) + 2 * side
    last_use = {}
    edges = set()
    for epoch, touched in enumerate(blocks):
        if epoch:
            edges.add((epoch - 1, epoch))
        for tape, block in touched:
            key = (tape, block)
            if key in last_use:
                edges.add((last_use[key], epoch))
            elif tape == 0 and 0 <= block < side:
                edges.add((epoch, len(blocks) + block))
            last_use[key] = epoch
    for column in range(side):
        edges.add((last_use[1, column], len(blocks) + side + column))
    adjacency = [set() for _ in range(vertices)]
    for tail, head in edges:
        adjacency[tail].add(head)
        adjacency[head].add(tail)
    return adjacency


def append_gate(gates, owner, terms=()):
    index = len(gates)
    gates.append(Gate(owner, terms))
    return index


def execute_step(gates, memory, step, epoch):
    locations = tuple(enumerate(step.heads))
    if step.matrix == IDENTITY:
        return
    inputs = tuple(memory[location] for location in locations)
    for location, row in zip(locations, step.matrix):
        terms = tuple((parent, scalar) for parent, scalar in zip(inputs, row) if scalar)
        memory[location] = append_gate(gates, epoch, terms)


def extract_gates(trace, blocks, side):
    """Use a lane at every block appearance, including an untouched lane."""
    gates = [Gate(len(blocks) + j // side) for j in range(side**2)]
    memory = {(0, j): j for j in range(side**2)}
    for epoch, touched in enumerate(blocks):
        for tape, block in touched:
            for cell in range(block * side, (block + 1) * side):
                location = (tape, cell)
                terms = ((memory[location], 1),) if location in memory else ()
                memory[location] = append_gate(gates, epoch, terms)
        for step in trace[epoch * side:(epoch + 1) * side]:
            execute_step(gates, memory, step, epoch)
    for j in range(side**2):
        append_gate(gates, len(blocks) + side + j // side, ((memory[1, j], 1),))
    return gates


def split_fanout(gates):
    """Insert copy chains so a two-input gate has at most one outgoing wire."""
    uses = defaultdict(list)
    for consumer, gate in enumerate(gates):
        for slot, (driver, _) in enumerate(gate.terms):
            uses[driver].append((consumer, slot))

    refined = []
    indices = []
    driver_for = {}
    for old_index, gate in enumerate(gates):
        terms = tuple((driver_for[old_index, slot], scalar)
                      for slot, (_, scalar) in enumerate(gate.terms))
        driver = append_gate(refined, gate.owner, terms)
        indices.append(driver)
        # Each new copy drives its consumer and at most one more copy.
        for use in uses[old_index]:
            driver = append_gate(refined, gate.owner, ((driver, 1),))
            driver_for[use] = driver
    return refined, indices


def check_projection(gates, coarse):
    for gate in gates:
        for parent, _ in gate.terms:
            owner = gates[parent].owner
            require(owner == gate.owner or owner in coarse[gate.owner],
                    "wire crosses a missing epoch edge")


def check_unit_graph(gates):
    degree = [0] * len(gates)
    for i, gate in enumerate(gates):
        parents = [parent for parent, _ in gate.terms]
        require(all(0 <= parent < i for parent in parents), "causality")
        require(len(parents) == len(set(parents)), "parallel wires")
        degree[i] += len(parents)
        for parent in parents:
            degree[parent] += 1
    require(max(degree) <= 3, "degree exceeds three")
    return degree


def check_transform(gates, sources, sinks, side):
    """Propagate linear forms over F_3, covering all field inputs at once."""
    input_columns = {gate: j for j, gate in enumerate(sources)}
    forms = []
    for i, gate in enumerate(gates):
        if i in input_columns:
            forms.append({input_columns[i]: 1})
            continue
        form = defaultdict(int)
        for driver, scalar in gate.terms:
            for j, coefficient in forms[driver].items():
                form[j] = (form[j] + scalar * coefficient) % FIELD
        forms.append({j: value for j, value in form.items() if value})
    for j, sink in enumerate(sinks):
        row, column = divmod(j, side)
        require(forms[sink] == {column * side + row: 1}, "wrong transpose")


def distance_sum(coarse, side):
    start = len(coarse) - 2 * side
    stop = start + side
    total = 0
    for row in range(start, stop):
        frontier = {row}
        distances = {row: 0}
        for distance in range(1, len(coarse)):
            frontier = set.union(set(), *(coarse[node] for node in frontier))
            frontier.difference_update(distances)
            for node in frontier:
                distances[node] = distance
            if not frontier:
                break
        total += sum(distances[col] for col in range(stop, stop + side))
    return total


def check_omitted_lane(gates, coarse):
    for i, gate in enumerate(gates):
        if len(gate.terms) != 1:
            continue
        parent, scalar = gate.terms[0]
        previous = gates[parent]
        if len(previous.terms) != 1:
            continue
        grandparent, previous_scalar = previous.terms[0]
        owner = gates[grandparent].owner
        if owner == gate.owner or owner in coarse[gate.owner]:
            continue
        broken = gates.copy()
        broken[i] = Gate(gate.owner, ((grandparent, scalar * previous_scalar),))
        try:
            check_projection(broken, coarse)
        except ValueError:
            return
    raise ValueError("missing omitted-lane negative control")


def verify(side):
    trace = transpose_trace(side)
    check_head_moves(trace)
    blocks = epoch_blocks(trace, side)
    coarse = coarse_graph(blocks, side)
    gates = extract_gates(trace, blocks, side)
    fine, indices = split_fanout(gates)
    sources, sinks = indices[:side**2], indices[-side**2:]
    degree = check_unit_graph(fine)
    require(len(set(sources + sinks)) == 2 * side**2, "distinct terminals")
    require(all(degree[i] == 1 for i in sources + sinks), "terminal is not a leaf")
    check_projection(fine, coarse)
    check_transform(fine, sources, sinks, side)
    check_omitted_lane(gates, coarse)

    # At most six blocks on two tapes and one earlier/later state wire.
    maximum_degree = max(map(len, coarse))
    require(maximum_degree <= 14, "coarse degree exceeds fourteen")
    radius, ball_bound = 0, 1
    for _ in range(side.bit_length()):
        if ball_bound * (maximum_degree + 1) > side // 2:
            break
        radius += 1
        ball_bound *= maximum_degree + 1
    price = distance_sum(coarse, side)
    require(2 * price >= side**2 * (radius + 1), "distance lower bound")
    require(len(fine) <= 40 * (len(trace) + side**2), "unit circuit size")
    return len(trace), len(coarse), len(fine), sum(degree) // 2, price


def main():
    try:
        check_head_moves((Step((2, 0)),))
    except ValueError:
        pass
    else:
        raise ValueError("accepted a nonlocal move")

    for side in (2, 4, 8, 16):
        steps, coarse, vertices, edges, price = verify(side)
        print(f"side={side} steps={steps} epochs_and_ports={coarse} "
              f"vertices={vertices} edges={edges} coarse_distance_sum={price}")
    print("PASS_NEAR_SQUARE_ROOT_CODING_GAP_CONTROLS")


if __name__ == "__main__":
    main()
