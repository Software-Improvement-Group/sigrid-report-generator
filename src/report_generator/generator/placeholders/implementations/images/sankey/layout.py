#  Copyright Software Improvement Group
#
#  Licensed under the Apache License, Version 2.0 (the "License");
#  you may not use this file except in compliance with the License.
#  You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
#  Unless required by applicable law or agreed to in writing, software
#  distributed under the License is distributed on an "AS IS" BASIS,
#  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#  See the License for the specific language governing permissions and
#  limitations under the License.

"""Pure geometry of a two-column Sankey diagram, in a 1 x 1 area with y growing downwards."""

from dataclasses import dataclass

NODE_GAP = 0.04
# Thinner ribbons could not hold their count.
MIN_RIBBON_SHARE = 0.045


@dataclass(frozen=True)
class Node:
    key: object
    count: int
    top: float
    height: float


@dataclass(frozen=True)
class Ribbon:
    source: object
    target: object
    count: int
    source_top: float
    target_top: float
    height: float


@dataclass(frozen=True)
class Layout:
    sources: list[Node]
    targets: list[Node]
    ribbons: list[Ribbon]


def _stack(column, heights):
    """Place the nodes of one column and, within each node, its ribbons."""
    nodes, ribbon_tops, top = [], {}, 0.0
    for key, own in column.items():
        if not own:
            continue
        offset = top
        for pair in own:
            ribbon_tops[pair] = offset
            offset += heights[pair]
        nodes.append(Node(key, sum(own.values()), top, offset - top))
        top = offset + NODE_GAP
    return nodes, ribbon_tops


def _flows_per_node(order, flows):
    """For the source and for the target column, the flows of each node."""
    return [
        {
            key: {pair: count for pair, count in flows.items() if pair[side] == key}
            for key in order
        }
        for side in (0, 1)
    ]


def _in_order(counts, order):
    """The non-empty flows, sorted so that ribbons within a node cross as little as possible."""
    return {
        (source, target): counts[source, target]
        for source in order
        for target in order
        if counts.get((source, target))
    }


def _ribbon_heights(flows):
    """Heights proportional to the counts, such that the fullest column is 1 high."""
    total = sum(flows.values())
    weights = {
        pair: max(count, total * MIN_RIBBON_SHARE) for pair, count in flows.items()
    }
    most_nodes = max(len({pair[side] for pair in flows}) for side in (0, 1))
    scale = (1 - NODE_GAP * (most_nodes - 1)) / sum(weights.values())
    return {pair: weight * scale for pair, weight in weights.items()}


def compute_layout(counts: dict[tuple, int], order: list) -> Layout:
    """Lay out `counts` per (source, target); `order` is the top to bottom node order."""
    flows = _in_order(counts, order)
    heights = _ribbon_heights(flows)
    source_column, target_column = _flows_per_node(order, flows)
    sources, source_tops = _stack(source_column, heights)
    targets, target_tops = _stack(target_column, heights)
    ribbons = [
        Ribbon(*pair, count, source_tops[pair], target_tops[pair], heights[pair])
        for pair, count in flows.items()
    ]
    return Layout(sources, targets, ribbons)
