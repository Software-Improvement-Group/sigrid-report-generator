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

"""What the objectives modules have in common: periods, evaluations and the status rule."""

from enum import Enum
from functools import cached_property

from report_generator.generator.context import sigrid_api
from report_generator.generator.context.portfolio_filters import (
    filter_data_on_portfolio_arguments,
)
from report_generator.generator.utils.time_series import Period


class ObjectiveStatus(Enum):
    MET = "MET"
    IMPROVED = "IMPROVED"
    UNCHANGED = "UNCHANGED"
    WORSENED = "WORSENED"
    UNKNOWN = "UNKNOWN"


_STATUS_OF_DELTA = {
    "IMPROVING": ObjectiveStatus.IMPROVED,
    "DETERIORATING": ObjectiveStatus.WORSENED,
    "SIMILAR": ObjectiveStatus.UNCHANGED,
}


def objective_status(evaluation: dict) -> ObjectiveStatus:
    """Where an objective stands at the end of the period."""
    if evaluation["targetMetAtEnd"] == "UNKNOWN":
        return ObjectiveStatus.UNKNOWN
    if evaluation["targetMetAtEnd"] == "MET":
        return ObjectiveStatus.MET
    return _STATUS_OF_DELTA.get(evaluation["delta"], ObjectiveStatus.UNKNOWN)


@filter_data_on_portfolio_arguments(data_tag="systems", system_tag="systemName")
def _filtered_evaluation(period):
    return sigrid_api.get_objectives_evaluation(period)


def objectives_of(evaluations: list[dict], capability: str | None) -> list[dict]:
    """The objectives of one capability, or of all of them if none is given."""
    return [
        objective
        for system in evaluations
        for objective in system["objectives"]
        if capability is None or objective["feature"] == capability
    ]


class ObjectivesBase:
    """The objective evaluations, limited to the systems selected by the filters."""

    @cached_property
    def periods(self):
        return Period.for_last_year_months()

    @cached_property
    def comparison_period(self):
        period = sigrid_api.get_period()
        return Period(period[0], period[1])

    @cached_property
    def objectives_evaluation_trend(self):
        return [
            (period, _filtered_evaluation(period)["systems"]) for period in self.periods
        ]

    @cached_property
    def objectives_evaluation_status(self):
        return _filtered_evaluation(self.comparison_period)["systems"]
