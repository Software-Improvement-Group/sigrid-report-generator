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

from report_generator.generator.domain.portfolio.objectives.progress import (
    ProgressSigridData,
)

SHARED = "report_generator.generator.domain.portfolio.objectives.shared.sigrid_api"


def _system(name, at_start, at_end):
    objective = {
        "feature": "SECURITY",
        "targetMetAtStart": at_start,
        "targetMetAtEnd": at_end,
        "delta": "SIMILAR",
    }
    return {"systemName": name, "objectives": [objective]}


@patch(f"{SHARED}.get_portfolio_metadata")
@patch(f"{SHARED}.get_objectives_evaluation")
@patch(f"{SHARED}.get_period", return_value=("2025-01-01", "2025-12-31"))
def test_progress_only_counts_the_systems_selected_by_the_filters(
    _period, evaluation, metadata
):
    evaluation.return_value = {
        "systems": [_system("kept", "MET", "MET"), _system("filtered", "MET", "MET")]
    }
    metadata.return_value = [
        {"systemName": "kept", "active": True, "isDevelopmentOnly": False}
    ]

    [system] = ProgressSigridData().objectives_evaluation_status

    assert system["systemName"] == "kept"


def test_progress_splits_met_objectives_into_already_met_and_worsened():
    systems = [_system("a", "MET", "MET"), _system("b", "MET", "NOT_MET")]

    result = ProgressSigridData().get_portfolio_percentage(systems, None)

    assert result == [[50.0], [0.0], [50.0], [0.0]]
