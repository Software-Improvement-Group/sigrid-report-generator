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

import logging
from collections import Counter, defaultdict
from enum import Enum
from functools import cached_property

from report_generator.generator.context import sigrid_api
from report_generator.generator.context.portfolio_filters import (
    filter_data_on_portfolio_arguments,
)
from report_generator.generator.domain.portfolio.shared import utils
from report_generator.generator.domain.shared.errors import NoDataAvailableError
from report_generator.generator.utils.constants.objectives import CAPABILITIES
from report_generator.generator.utils.time_series import Period


class ObjectiveStatus(Enum):
    MET = "MET"
    IMPROVED = "IMPROVED"
    UNCHANGED = "UNCHANGED"
    WORSENED = "WORSENED"
    UNKNOWN = "UNKNOWN"


class FlowState(Enum):
    """Where a system or objective is at one moment. Declared from best to worst."""

    ALL_MET = "ALL_MET"
    SOME_MET = "SOME_MET"
    NONE_MET = "NONE_MET"
    MET = "MET"
    NOT_MET = "NOT_MET"
    NEW = "NEW"


# Number of systems or objectives per (state at period start, state at period end).
Flows = dict[tuple[FlowState, FlowState], int]


def _objective_state(status: str) -> FlowState | None:
    if status == "UNKNOWN":
        return None
    return FlowState.MET if status == "MET" else FlowState.NOT_MET


def _objective_transition(objective: dict, is_new_system: bool) -> tuple:
    start = (
        FlowState.NEW
        if is_new_system
        else _objective_state(objective["targetMetAtStart"])
    )
    return start, _objective_state(objective["targetMetAtEnd"])


def _system_state(states: tuple[FlowState, ...]) -> FlowState:
    if all(state == FlowState.MET for state in states):
        return FlowState.ALL_MET
    return FlowState.SOME_MET if FlowState.MET in states else FlowState.NONE_MET


def _system_transition(objectives: list[dict], is_new_system: bool) -> tuple:
    """Both states cover the same objectives, so an UNKNOWN status is not a change."""
    transitions = [_objective_transition(o, is_new_system) for o in objectives]
    comparable = [(start, end) for start, end in transitions if start and end]
    if not comparable:
        return None, None
    starts, ends = zip(*comparable, strict=True)
    start = FlowState.NEW if is_new_system else _system_state(starts)
    return start, _system_state(ends)


def _to_flows(transitions: list[tuple]) -> Flows:
    known = [(start, end) for start, end in transitions if start and end]
    if not known:
        raise NoDataAvailableError("No objectives with a known status.")
    logging.debug(f"Objective flows without status: {len(transitions) - len(known)}")
    return dict(Counter(known))


class ObjectivesData:
    def __init__(self):
        self.capabilities = CAPABILITIES

    @cached_property
    def periods(self):
        return Period.for_last_year_months()

    @cached_property
    def comparison_period(self):
        period = sigrid_api.get_period()
        return Period(period[0], period[1])

    @staticmethod
    @filter_data_on_portfolio_arguments(data_tag="systems", system_tag="systemName")
    def _get_filtered_objectives_evaluation_for_period(period):
        return sigrid_api.get_objectives_evaluation(period)

    @cached_property
    def objectives_evaluation_trend(self):
        return [
            (
                period,
                ObjectivesData._get_filtered_objectives_evaluation_for_period(period)[
                    "systems"
                ],
            )
            for period in self.periods
        ]

    @cached_property
    def objectives_evaluation_status(self):
        period = self.comparison_period
        return ObjectivesData._get_filtered_objectives_evaluation_for_period(period)[
            "systems"
        ]

    @cached_property
    def teams(self):
        @filter_data_on_portfolio_arguments(system_tag="systemName")
        def get_metadata():
            return sigrid_api.get_portfolio_metadata()

        result = defaultdict(list)
        metadata = get_metadata()
        for system_metadata in metadata:
            for team in system_metadata["teamNames"]:
                result[team].append(system_metadata["systemName"])
            if len(system_metadata["teamNames"]) == 0:
                result["Unknown"].append(system_metadata["systemName"])
        return dict(sorted(result.items(), key=lambda item: item[0], reverse=True))

    def get_portfolio_trend_series(self, capability):
        series = []
        for status in ObjectiveStatus:
            row = []
            for _period, evaluation in self.objectives_evaluation_trend:
                row.append(
                    self.get_portfolio_percentage(evaluation, capability, status)
                )
            series.append(row)
        return series

    def get_portfolio_status_series(self):
        evaluation = self.objectives_evaluation_status
        return [
            [self.get_portfolio_percentage(evaluation, None, status)]
            for status in ObjectiveStatus
        ]

    def get_team_status_series(self):
        series = []
        for status in ObjectiveStatus:
            row = []
            for system_names in self.teams.values():
                evaluation = self.filter_system_evaluations(
                    self.objectives_evaluation_status, system_names
                )
                row.append(self.get_portfolio_percentage(evaluation, None, status))
            series.append(row)
        return series

    def get_capability_status_series(self):
        evaluation = self.objectives_evaluation_status

        def mapper(capability, current_status):
            return self.get_portfolio_percentage(evaluation, capability, current_status)

        series = []
        for status in ObjectiveStatus:
            row = [mapper(capability, status) for capability in self.capabilities]
            series.append(row)
        return series

    def get_portfolio_percentage(self, evaluations, capability, status):
        with_status = 0
        total = 0

        for system in evaluations:
            for objective_evaluation in system["objectives"]:
                if capability is None or objective_evaluation["feature"] == capability:
                    if self.determine_system_status(objective_evaluation) == status:
                        with_status += 1
                    total += 1

        return with_status * 100.0 / total if total > 0 else 0

    @staticmethod
    def determine_system_status(objective_evaluation):
        if objective_evaluation["targetMetAtEnd"] == "UNKNOWN":
            return ObjectiveStatus.UNKNOWN
        elif objective_evaluation["targetMetAtEnd"] == "MET":
            return ObjectiveStatus.MET
        elif objective_evaluation["delta"] == "IMPROVING":
            return ObjectiveStatus.IMPROVED
        elif objective_evaluation["delta"] == "DETERIORATING":
            return ObjectiveStatus.WORSENED
        elif objective_evaluation["delta"] == "SIMILAR":
            return ObjectiveStatus.UNCHANGED
        else:
            return ObjectiveStatus.UNKNOWN

    @staticmethod
    def filter_system_evaluations(evaluation, system_names):
        return [system for system in evaluation if system["systemName"] in system_names]

    def _compute_list_system_objectives(self):
        portfolio_objectives = self.objectives_evaluation_status
        return [
            {
                obj["feature"]
                for obj in system["objectives"]
                if obj["feature"] in self.capabilities
            }
            for system in portfolio_objectives
        ]

    @cached_property
    def objectives_coverage(self):
        list_system_obj = self._compute_list_system_objectives()
        total_systems = len(list_system_obj)

        if total_systems == 0:
            return {
                "TOTAL": 0,
                "ALL_CAPABILITIES": 0,
                **{capability: 0 for capability in self.capabilities},
            }

        all_capabilities = sum(
            1
            for system in list_system_obj
            if all(capability in system for capability in self.capabilities)
        )

        return {
            "TOTAL": total_systems,
            "ALL_CAPABILITIES": all_capabilities,
            **{
                capability: (
                    sum(1 for system in list_system_obj if capability in system)
                )
                for capability in self.capabilities
            },
        }

    # Flows between the start and the end of the period. Deactivated systems are
    # absent: Sigrid does not report their objectives.

    def get_system_flows(self) -> Flows:
        existing = utils.names_of_systems_existing_at_period_start()
        transitions = [
            _system_transition(
                system["objectives"], system["systemName"] not in existing
            )
            for system in self.objectives_evaluation_status
        ]
        return _to_flows(transitions)

    def get_capability_flows(self, capability: str) -> Flows:
        existing = utils.names_of_systems_existing_at_period_start()
        transitions = [
            _objective_transition(objective, system["systemName"] not in existing)
            for system in self.objectives_evaluation_status
            for objective in system["objectives"]
            if objective["feature"] == capability
        ]
        return _to_flows(transitions)


objectives_data = ObjectivesData()
