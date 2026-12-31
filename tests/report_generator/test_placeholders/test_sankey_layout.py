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

from itertools import pairwise

import pytest

from report_generator.generator.placeholders.implementations.images.sankey.layout import (
    NODE_GAP,
    compute_layout,
)

ORDER = ["met", "not_met", "new"]


def test_nodes_follow_the_given_order_and_sum_their_ribbons():
    layout = compute_layout(
        {("new", "met"): 2, ("met", "met"): 5, ("met", "not_met"): 1}, ORDER
    )

    assert [(n.key, n.count) for n in layout.sources] == [("met", 6), ("new", 2)]
    assert [(n.key, n.count) for n in layout.targets] == [("met", 7), ("not_met", 1)]


def test_tiny_ribbon_keeps_a_readable_thickness():
    layout = compute_layout({("met", "met"): 100, ("met", "not_met"): 1}, ORDER)

    tiny = next(r for r in layout.ribbons if r.count == 1)
    assert tiny.height > 0.03


def test_columns_fit_in_the_unit_height():
    layout = compute_layout(
        {("met", "met"): 3, ("not_met", "met"): 1, ("new", "not_met"): 2}, ORDER
    )

    for nodes in (layout.sources, layout.targets):
        assert max(n.top + n.height for n in nodes) <= 1 + 1e-9


def test_empty_flows_are_not_drawn():
    layout = compute_layout({("met", "met"): 3, ("new", "not_met"): 0}, ORDER)

    assert [n.key for n in layout.sources] == ["met"]
    assert [n.key for n in layout.targets] == ["met"]
    assert len(layout.ribbons) == 1


def test_ribbons_fill_their_nodes_in_order_without_overlap():
    layout = compute_layout(
        {("met", "met"): 5, ("met", "not_met"): 3, ("new", "met"): 2}, ORDER
    )

    for nodes, key_of, top_of in (
        (layout.sources, lambda r: r.source, lambda r: r.source_top),
        (layout.targets, lambda r: r.target, lambda r: r.target_top),
    ):
        for node in nodes:
            offset = node.top
            for ribbon in [r for r in layout.ribbons if key_of(r) == node.key]:
                assert top_of(ribbon) == pytest.approx(offset)
                offset += ribbon.height
            assert offset == pytest.approx(node.top + node.height)
        for upper, lower in pairwise(nodes):
            assert lower.top == pytest.approx(upper.top + upper.height + NODE_GAP)


def test_heights_are_proportional_and_fill_the_fullest_column():
    layout = compute_layout({("met", "met"): 6, ("new", "not_met"): 3}, ORDER)
    large, small = layout.ribbons

    assert large.height == pytest.approx(2 * small.height)
    assert large.height + small.height + NODE_GAP == pytest.approx(1)
