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

from unittest.mock import patch

import pytest

from report_generator.generator.domain.portfolio.objectives.listing import (
    ObjectivesListingData,
)
from report_generator.generator.domain.portfolio.objectives.shared import (
    ObjectivesBase,
)
from report_generator.generator.domain.shared.errors import NoDataAvailableError

ALL = ("MAINTAINABILITY", "ARCHITECTURE_QUALITY", "OPEN_SOURCE_HEALTH", "SECURITY")
MODULE = "report_generator.generator.domain.portfolio.objectives.listing"


def _objective(target, parent_id=None, met="NOT_MET", feature="MAINTAINABILITY"):
    level = "SYSTEM" if parent_id is None else "PORTFOLIO"
    objective = {
        "feature": feature,
        "type": feature,
        "target": target,
        "level": level,
        "targetMetAtEnd": met,
    }
    return objective if parent_id is None else objective | {"parentId": parent_id}


@pytest.fixture
def evaluation():
    systems = []
    with patch.object(ObjectivesBase, "objectives_evaluation_status", systems):
        yield lambda *objectives: systems.extend(
            {"systemName": f"system{i}", "objectives": [objective]}
            for i, objective in enumerate(objectives)
        )


def test_system_objectives_are_one_row_whatever_their_targets(evaluation):
    evaluation(_objective(2.0, met="MET"), _objective(5.0))

    [row] = ObjectivesListingData().get_system_only_targets(ALL)

    assert row.is_system_specific
    assert (row.systems, row.met_ratio) == (2, 0.5)


def test_targets_are_merged_and_listed_from_strict_to_lenient(evaluation):
    evaluation(
        _objective(3.0, parent_id=1),
        _objective(4.0, parent_id=2),
        _objective(3.0, parent_id=3),
        _objective(3.5),
    )

    rows = ObjectivesListingData().get_targets(ALL)

    assert [(row.target, row.systems) for row in rows] == [
        (4.0, 1),
        (3.0, 2),
        (None, 1),
    ]


def test_severity_targets_are_listed_from_strict_to_lenient(evaluation):
    evaluation(
        _objective("HIGH", parent_id=1, feature="SECURITY"),
        _objective("NONE", parent_id=2, feature="SECURITY"),
        _objective("INFORMATION", parent_id=3, feature="SECURITY"),
    )

    rows = ObjectivesListingData().get_targets(ALL)

    assert [row.target for row in rows] == ["NONE", "INFORMATION", "HIGH"]


def test_types_without_a_portfolio_target_are_kept_out_of_the_overview(evaluation):
    evaluation(
        _objective(3.0, parent_id=1),
        _objective(2.0, feature="SECURITY"),
    )
    data = ObjectivesListingData()

    assert [row.capability for row in data.get_targets(ALL)] == ["MAINTAINABILITY"]
    assert [row.capability for row in data.get_system_only_targets(ALL)] == ["SECURITY"]


def test_maintainability_is_listed_above_architecture(evaluation):
    evaluation(
        _objective(3.0, parent_id=1, feature="ARCHITECTURE_QUALITY"),
        _objective(3.0, parent_id=2),
    )

    rows = ObjectivesListingData().get_targets(ALL)

    assert [row.capability for row in rows] == [
        "MAINTAINABILITY",
        "ARCHITECTURE_QUALITY",
    ]


def test_reliability_is_left_out(evaluation):
    evaluation(_objective("LOW", parent_id=1, feature="RELIABILITY"))

    with pytest.raises(NoDataAvailableError):
        ObjectivesListingData().get_targets(ALL)


@patch(f"{MODULE}.sigrid_api")
def test_capability_rows_follow_the_priority_order_with_system_specific_last(
    api, evaluation
):
    api.get_portfolio_objectives.return_value = {
        "objectives": [
            {"id": 1, "order": 2, "conditions": {"unconditional": True}},
            {"id": 2, "order": 1, "conditions": {"lifecyclePhase": ["EOL"]}},
        ]
    }
    evaluation(
        _objective(2.0),
        _objective(3.0, parent_id=1),
        _objective(2.5, parent_id=2),
        _objective(3.0, parent_id=1, feature="SECURITY"),
    )

    rows = ObjectivesListingData().get_capability_objectives("MAINTAINABILITY")

    assert [row.conditions for row in rows] == [
        {"lifecyclePhase": ["EOL"]},
        {},
        None,
    ]
