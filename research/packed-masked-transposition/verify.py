"""Finite checks for the packed-mask blocking and variance estimates."""

from fractions import Fraction
from itertools import batched, combinations, product


def require(condition, message):
    if not condition:
        raise ValueError(message)


def regular_masks(side, degree):
    choices = tuple(combinations(range(side), degree))
    for rows in product(choices, repeat=side):
        columns = tuple(
            tuple(row for row in range(side) if column in rows[row])
            for column in range(side)
        )
        if all(len(column) == degree for column in columns):
            yield rows, columns


def check_tree(strings, block_width):
    """Evaluate an interval tree in both directions on one packed block."""
    count = len(strings)
    width = len(strings[0])
    root = (0, count)
    queue = [root]
    children = {}
    while queue:
        start, stop = queue.pop()
        if stop - start == 1:
            continue
        middle = (start + stop) // 2
        pair = ((start, middle), (middle, stop))
        children[start, stop] = pair
        queue.extend(pair)

    spans = [root]
    for pair in children.values():
        spans.extend(pair)
    require(len(spans) == len(set(spans)) == 2 * count - 1, "tree vertex count")
    for span in spans:
        # The root connects to a tape block. Other nodes connect to their parent.
        degree = len(children.get(span, ())) + 1
        require(degree <= 3, "tree bundle degree")

    gathered = {(index, index + 1): string for index, string in enumerate(strings)}
    for parent, (left, right) in reversed(tuple(children.items())):
        gathered[parent] = gathered[left] + gathered[right]

    flat = tuple(edge for string in strings for edge in string)
    require(gathered[root] == flat, "tree changed packed order")
    for (start, stop), payload in gathered.items():
        require(len(payload) == (stop - start) * width <= block_width, "tree bundle width")
    split = {root: flat}
    for parent, (left, right) in children.items():
        cut = (left[1] - left[0]) * width
        split[left], split[right] = split[parent][:cut], split[parent][cut:]
    require(tuple(split[i, i + 1] for i in range(count)) == strings, "tree lost a string")


def mean(values):
    values = tuple(values)
    return Fraction(sum(values), len(values))


def check_variances(columns, positions):
    side = len(columns)
    padded = len(positions)
    degree = len(columns[0])
    distances = tuple(
        tuple(abs(first - second) for first in positions) for second in positions
    )
    means = tuple(mean(values) for values in distances)
    center = mean(means)
    first_terms = []
    column_variances = []
    for column, neighbors in enumerate(columns):
        terminal = side + column
        deviations = tuple((value - means[terminal]) ** 2 for value in distances[terminal])
        masked = mean(deviations[row] for row in neighbors)
        uniform = mean(deviations)
        require(masked <= Fraction(padded, degree) * uniform, "conditional row variance")
        first_terms.append(masked)
        column_variances.append(uniform)

    second_terms = tuple((value - center) ** 2 for value in means)
    column_mean = mean(second_terms[side : 2 * side])
    uniform_mean = mean(second_terms)
    require(column_mean <= Fraction(padded, side) * uniform_mean, "column variance")
    return mean(first_terms), max(column_variances)


def check_masks():
    masks = packings = 0
    for side in range(1, 5):
        padded = 1 << (2 * side - 1).bit_length()
        for degree in range(1, side + 1):
            for rows, columns in regular_masks(side, degree):
                masks += 1
                row_strings = tuple(
                    tuple((row, column) for column in neighbors)
                    for row, neighbors in enumerate(rows)
                )
                column_strings = tuple(
                    tuple((row, column) for row in neighbors)
                    for column, neighbors in enumerate(columns)
                )
                packed_rows = tuple(edge for string in row_strings for edge in string)
                packed_columns = tuple(edge for string in column_strings for edge in string)
                require(
                    packed_columns == tuple(sorted(packed_rows, key=lambda edge: edge[::-1])),
                    "column order or lost active cell",
                )
                for group_size in range(1, side + 2):
                    packings += 1
                    for strings in (row_strings, column_strings):
                        for block in batched(strings, group_size):
                            check_tree(block, group_size * degree)
                positions = tuple((index * index + 3 * index) % 11 for index in range(padded))
                check_variances(columns, positions)
    require((masks, packings) == (156, 758), "mask or block cases omitted")
    return masks, packings


def check_head_epochs():
    count = 0
    for block_size in range(1, 5):
        for start in range(block_size):
            for path in product((-1, 0, 1), repeat=block_size):
                count += 1
                position = start
                for step in path:
                    position += step
                    require(-1 <= position // block_size <= 1, "head leaves three blocks")
    require(count == 426, "head paths omitted")
    return count


def main():
    masks, packings = check_masks()
    head_paths = check_head_epochs()
    matching = ((0,), (1,), (2,), (3,))
    masked, uniform = check_variances(matching, (8, 0, 0, 0, 0, 0, 0, 0))
    require((masked, uniform) == (13, 7), "concentration fixture drift")
    require(masked > uniform, "dropping the P/d factor survived")
    print(f"PASS_PACKED_MASKS masks={masks} packings={packings} head_paths={head_paths}")


if __name__ == "__main__":
    main()
