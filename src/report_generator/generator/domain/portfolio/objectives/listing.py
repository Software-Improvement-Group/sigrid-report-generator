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

from dataclasses import dataclass
from functools import cached_property

from report_generator.generator.context import sigrid_api
from report_generator.generator.domain.portfolio.objectives.shared import (
    ObjectivesBase,
)
from report_generator.generator.domain.shared.errors import NoDataAvailableError
from report_generator.generator.utils.constants.objectives import (
    CAPABILITIES,
    MAINTAINABILITY_AND_ARCHITECTURE,
    OBJECTIVE_SEVERITIES,
    OBJECTIVE_TYPES,
    OSH_AND_SECURITY,
)

_LISTED_CAPABILITIES = MAINTAINABILITY_AND_ARCHITECTURE + OSH_AND_SECURITY


@dataclass(frozen=True)
class ObjectiveTarget:
    """A target and the systems it applies to."""

    capability: str
    type: str
    target: str | float | None
    """None when systems have their own target."""
    systems: int
    met: int
    conditions: dict | None = None
    """Scope of the portfolio objective; None when the row is not a single objective."""
    priority: int | None = None
    """Position of the portfolio objective in Sigrid's priority order, if a single one."""

    @property
    def is_system_specific(self) -> bool:
        return self.target is None

    @property
    def met_ratio(self) -> float:
        return self.met / self.systems


def _scope_conditions(conditions: dict) -> dict:
    """The API marks an objective without scope as ``{"unconditional": true}``."""
    return {
        name: value for name, value in conditions.items() if name != "unconditional"
    }


def _specific_target(objective: dict):
    return None if objective["level"] == "SYSTEM" else objective["target"]


def _group(objectives: list[dict], key) -> dict:
    groups = {}
    for objective in objectives:
        groups.setdefault(key(objective), []).append(objective)
    return groups


def _to_target(objectives: list[dict], **portfolio_objective) -> ObjectiveTarget:
    """Summarise objectives that share a capability, type and target."""
    first = objectives[0]
    return ObjectiveTarget(
        capability=first["feature"],
        type=first["type"],
        target=_specific_target(first),
        systems=len(objectives),
        met=sum(objective["targetMetAtEnd"] == "MET" for objective in objectives),
        **portfolio_objective,
    )


def _strictness(target) -> float:
    """Sort value of a target: the stricter, the lower."""
    if isinstance(target, str):
        return OBJECTIVE_SEVERITIES.index(target)
    return -target


def _type_position(objective_type: str) -> int:
    if objective_type in OBJECTIVE_TYPES:
        return OBJECTIVE_TYPES.index(objective_type)
    return len(OBJECTIVE_TYPES)


def _listing_order(row: ObjectiveTarget) -> tuple:
    """Per type, portfolio objectives first and system-specific targets last. Portfolio
    objectives follow Sigrid's priority order, merged targets go from strict to lenient."""
    strictness = 0 if row.is_system_specific else _strictness(row.target)
    return (
        _LISTED_CAPABILITIES.index(row.capability),
        _type_position(row.type),
        row.type,
        row.is_system_specific,
        row.priority or 0,
        strictness,
    )


def _sorted_rows(rows) -> list[ObjectiveTarget]:
    return sorted(rows, key=_listing_order)


def _require(objectives: list[dict]) -> list[dict]:
    if not objectives:
        raise NoDataAvailableError("No objectives to list.")
    return objectives


class ObjectivesListingData(ObjectivesBase):
    """The objectives that apply at the end of the period."""

    def _objectives(self, capabilities) -> list[dict]:
        return [
            objective
            for system in self.objectives_evaluation_status
            for objective in system["objectives"]
            if objective["feature"] in capabilities
        ]

    @cached_property
    def _portfolio_objectives_by_id(self) -> dict:
        response = sigrid_api.get_portfolio_objectives()
        return {entry["id"]: entry for entry in response["objectives"]}

    def _targets(self, capabilities) -> list[ObjectiveTarget]:
        groups = _group(
            self._objectives(capabilities),
            lambda o: (o["feature"], o["type"], _specific_target(o)),
        )
        return _sorted_rows(_to_target(group) for group in groups.values())

    def _types_with_portfolio_target(self, capabilities) -> set[str]:
        rows = self._targets(capabilities)
        return {row.type for row in rows if not row.is_system_specific}

    def get_targets(self, capabilities) -> list[ObjectiveTarget]:
        """One row per distinct target of each type that has a portfolio target."""
        _require(self._objectives(CAPABILITIES))
        types = self._types_with_portfolio_target(capabilities)
        return [row for row in self._targets(capabilities) if row.type in types]

    def get_system_only_targets(self, capabilities) -> list[ObjectiveTarget]:
        """One row per type that only has system-specific targets."""
        types = self._types_with_portfolio_target(capabilities)
        return [row for row in self._targets(capabilities) if row.type not in types]

    def get_capability_objectives(self, capability: str) -> list[ObjectiveTarget]:
        """One row per portfolio objective, and one per type for system objectives."""
        groups = _group(
            _require(self._objectives((capability,))),
            lambda o: (o["type"], o.get("parentId")),
        )
        return _sorted_rows(
            _to_target(group, **self._portfolio_objective(parent_id))
            for (_, parent_id), group in groups.items()
        )

    def _portfolio_objective(self, parent_id: int | None) -> dict:
        if parent_id is None:
            return {}
        entry = self._portfolio_objectives_by_id[parent_id]
        return {
            "conditions": _scope_conditions(entry["conditions"]),
            "priority": entry["order"],
        }


objectives_listing_data = ObjectivesListingData()
