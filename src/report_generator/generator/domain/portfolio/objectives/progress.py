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

import numpy as np

from report_generator.generator.domain.portfolio.objectives.shared import (
    ObjectivesBase,
    ObjectiveStatus,
    objective_status,
)


def _objectives_of(evaluations: list[dict], capability: str | None) -> list[dict]:
    """The objectives of one capability, or of all of them if none is given."""
    return [
        objective
        for system in evaluations
        for objective in system["objectives"]
        if capability is None or objective["feature"] == capability
    ]


def _share_met(objectives: list[dict], moment: str) -> float:
    """Percentage met at a moment, of the objectives whose status is known."""
    known = sum(objective_status(o) != ObjectiveStatus.UNKNOWN for o in objectives)
    if not known:
        return 0
    return sum(o[moment] == "MET" for o in objectives) * 100.0 / known


class ProgressSigridData(ObjectivesBase):
    def __init__(self):
        self.capabilities = [
            "SECURITY",
            "OPEN_SOURCE_HEALTH",
            "ARCHITECTURE_QUALITY",
            "MAINTAINABILITY",
        ]

    def get_portfolio_trend_series(self, capability):
        row = [[], [], [], []]
        for _period, evaluation in self.objectives_evaluation_trend:
            row = np.hstack(
                (row, self.get_portfolio_percentage(evaluation, capability))
            )
        res = row[0] + row[1]
        return [res]

    def get_portfolio_status_series(self):
        evaluation = self.objectives_evaluation_status
        return self.get_portfolio_percentage(evaluation, None)

    def get_capability_status_series(self):
        evaluation = self.objectives_evaluation_status

        row = [[], [], [], []]
        for capability in self.capabilities:
            row = np.hstack(
                (row, self.get_portfolio_percentage(evaluation, capability))
            )
        return row

    def get_portfolio_percentage(self, evaluations, capability):
        """Shares of the objectives that were already met, improved, worsened and the
        rest, comparing the start of the period with its end."""
        selected = _objectives_of(evaluations, capability)
        at_start = _share_met(selected, "targetMetAtStart")
        at_end = _share_met(selected, "targetMetAtEnd")
        already_met = min(at_start, at_end)
        improved = np.round(max(at_end - at_start, 0.0), 0)
        worsened = np.round(max(at_start - at_end, 0.0), 0)
        return [
            [np.round(already_met, 0)],
            [improved],
            [worsened],
            [100.0 - already_met - improved - worsened],
        ]


progress_sigrid_data = ProgressSigridData()
