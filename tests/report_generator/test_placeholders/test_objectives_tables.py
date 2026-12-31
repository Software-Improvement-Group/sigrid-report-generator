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

import pytest
from pptx import Presentation

from report_generator.generator.domain.portfolio.objectives.listing import (
    ObjectiveTarget,
)
from report_generator.generator.placeholders.formatting.objectives import (
    format_scope,
    format_system_only_targets,
    format_target,
    objective_name,
)
from report_generator.generator.placeholders.implementations.table.objectives import (
    ObjectivesCapabilityTable,
    ObjectivesOverviewTable,
)
from report_generator.generator.placeholders.rendering.pptx import update_table


def _row(target, conditions, systems=1):
    return ObjectiveTarget(
        "MAINTAINABILITY", "MAINTAINABILITY", target, systems, 0, conditions
    )


@pytest.mark.parametrize(
    ("objective_type", "target", "expected"),
    [
        ("TEST_CODE_RATIO", 0.8, "≥ 80%"),
        ("OSH_MAX_SEVERITY", "MEDIUM", "Medium"),
        ("MAINTAINABILITY", None, "System-specific"),
        ("OSH_MAX_SEVERITY", "NONE", "No vulnerabilities"),
    ],
)
def test_format_target(objective_type, target, expected):
    assert format_target(objective_type, target) == expected


def test_format_scope_translates_codes_and_keeps_free_text():
    conditions = {"lifecyclePhase": ["EOL"], "team": ["Team_A"]}

    assert format_scope(conditions) == "Lifecycle phase: End-of-life; Team: Team_A"


def test_unknown_objective_type_keeps_a_readable_name():
    assert objective_name("MAINTAINABILITY_UNIT_SIZE") == "Unit size"


def test_system_only_targets_are_named_in_one_line():
    row = ObjectiveTarget("MAINTAINABILITY", "MAINTAINABILITY_UNIT_SIZE", None, 1, 1)

    assert format_system_only_targets([row]) == (
        "Only set per system: Maintainability unit size (1 system)"
    )
    assert format_system_only_targets([]) == ""


def test_overview_says_when_a_capability_has_no_portfolio_targets():
    matrix = ObjectivesOverviewTable._to_matrix([], capacity=13)

    assert matrix[1][0] == "No portfolio targets"


def test_labels_are_not_repeated_and_the_catch_all_is_named():
    rows = [_row(None, None), _row(3.0, {})]

    matrix = ObjectivesCapabilityTable._to_matrix(rows, capacity=13)

    assert [line[:2] for line in matrix[1:]] == [
        ["Overall rating", "System objectives"],
        ["", "All other systems"],
    ]


def test_rows_that_do_not_fit_are_counted_instead_of_dropped():
    rows = [_row(3.0, {}, systems) for systems in (5, 1, 9, 2)]

    matrix = ObjectivesCapabilityTable._to_matrix(rows, capacity=4)

    assert [line[3] for line in matrix[1:-1]] == [5, 9]
    assert matrix[-1][0] == "+2 more objectives in Sigrid"


def test_blank_table_cells_keep_no_run_that_could_stretch_the_row():
    slide = Presentation().slides.add_slide(Presentation().slide_layouts[6])
    table = slide.shapes.add_table(1, 2, 0, 0, 100, 100).table
    for cell in table.rows[0].cells:
        cell.text = "Example"

    update_table(table, [["", "kept"]])

    assert [
        len(cell.text_frame.paragraphs[0].runs) for cell in table.rows[0].cells
    ] == [
        0,
        1,
    ]
