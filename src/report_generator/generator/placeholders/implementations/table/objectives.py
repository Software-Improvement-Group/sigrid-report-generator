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

from abc import ABC
from collections import Counter

from report_generator.generator.domain import objectives_listing_data
from report_generator.generator.placeholders.formatting.objectives import (
    format_scope,
    format_target,
    objective_name,
)
from report_generator.generator.placeholders.implementations.base import (
    MultiParameterList,
    ParameterizedPlaceholder,
)
from report_generator.generator.placeholders.implementations.table.base import (
    TableMatrix,
    TablePlaceholder,
)
from report_generator.generator.placeholders.rendering.pptx import (
    find_tables,
    update_table,
)
from report_generator.generator.utils.constants.objectives import CAPABILITIES


def _largest_rows(rows: list, count: int) -> list:
    """The rows applying to the most systems, in their original order."""
    largest = sorted(range(len(rows)), key=lambda i: -rows[i].systems)[:count]
    return [rows[i] for i in sorted(largest)]


def _blank_repeats(labels: list[tuple]) -> list[list[str]]:
    """Leave out the leading labels that a row shares with the row above it."""
    result = []
    previous = ()
    for current in labels:
        shared = 0
        while shared < len(previous) and previous[shared] == current[shared]:
            shared += 1
        result.append([""] * shared + list(current[shared:]))
        previous = current
    return result


def _value_columns(row) -> list:
    return [
        format_target(row.type, row.target),
        row.systems,
        f"{round(row.met_ratio * 100)}%",
    ]


class _ObjectivesTable(TablePlaceholder, ABC):
    """Fills a table with objectives, summarising the ones that do not fit."""

    header: tuple[str, ...]

    @classmethod
    def resolve_pptx(cls, presentation, key: str, value_cb):
        tables = find_tables(presentation, key)
        if not tables:
            return

        rows = value_cb()
        for table in tables:
            update_table(table, cls._to_matrix(rows, len(table.rows)))

    @classmethod
    def _to_matrix(cls, rows: list, capacity: int) -> TableMatrix:
        if len(rows) < capacity:
            return cls._format(rows)

        shown = _largest_rows(rows, capacity - 2)
        remark = f"+{len(rows) - len(shown)} more objectives in Sigrid"
        padding = [""] * (len(cls.header) - 1)
        return [*cls._format(shown), [remark, *padding]]

    @classmethod
    def _format(cls, rows: list) -> TableMatrix:
        labels = _blank_repeats(cls._labels(rows))
        return [list(cls.header)] + [
            label + cls._cells(row, rows)
            for label, row in zip(labels, rows, strict=True)
        ]


class ObjectivesOverviewTable(ParameterizedPlaceholder, _ObjectivesTable):
    """Table of one capability's objective targets that apply at the end of the period, with the number of systems each applies to and the share of those meeting it. Headers are: Objective, Target, Systems, Met."""

    key = "OBJECTIVES_OVERVIEW_TABLE_{parameter}"
    allowed_parameters = MultiParameterList(CAPABILITIES)
    header = ("Objective", "Target", "Systems", "Met")

    @classmethod
    def value(cls, capability):
        return objectives_listing_data.get_targets((capability,))

    @classmethod
    def _format(cls, rows: list) -> TableMatrix:
        if not rows:
            return [list(cls.header), ["No portfolio targets", "", "", ""]]
        return super()._format(rows)

    @classmethod
    def _labels(cls, rows):
        return [(objective_name(row.type),) for row in rows]

    @classmethod
    def _cells(cls, row, rows):
        return _value_columns(row)


class ObjectivesCapabilityTable(ParameterizedPlaceholder, _ObjectivesTable):
    """Table of the objectives of one capability that apply at the end of the period, with the systems each applies to and the share of those meeting it. Headers are: Objective, Scope, Target, Systems, Met."""

    key = "OBJECTIVES_TABLE_{parameter}"
    allowed_parameters = MultiParameterList(CAPABILITIES)
    header = ("Objective", "Scope", "Target", "Systems", "Met")

    @classmethod
    def value(cls, capability):
        return objectives_listing_data.get_capability_objectives(capability)

    @classmethod
    def _labels(cls, rows):
        return [(objective_name(row.type),) for row in rows]

    @classmethod
    def _cells(cls, row, rows):
        return [cls._scope(row, rows), *_value_columns(row)]

    @classmethod
    def _scope(cls, row, rows) -> str:
        if row.is_system_specific:
            return "System objectives"
        scope = format_scope(row.conditions)
        if scope:
            return scope
        rows_per_type = Counter(other.type for other in rows)
        return "All other systems" if rows_per_type[row.type] > 1 else "All systems"
