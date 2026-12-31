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

from report_generator.generator.placeholders.formatting.formatters import print_star
from report_generator.generator.utils.constants.metadata import (
    METADATA_BUSINESS_CRITICALITY_MAPPING,
    METADATA_DEPLOYMENT_MAPPING,
    METADATA_DISTRIBUTION_MAPPING,
    METADATA_LIFECYCLE_MAPPING,
    METADATA_TECHNOLOGY_CATEGORY_MAPPING,
)

_CAPABILITY_NAMES = {
    "ARCHITECTURE_QUALITY": "Architecture",
    "MAINTAINABILITY": "Maintainability",
    "OPEN_SOURCE_HEALTH": "Open Source Health",
    "SECURITY": "Security",
}

_OBJECTIVE_NAMES = {
    "ARCHITECTURE_QUALITY": "Overall rating",
    "MAINTAINABILITY": "Overall rating",
    "OSH_MAX_SEVERITY": "Max. vulnerability severity",
    "OSH_MAX_LICENSE_RISK": "Max. license risk",
    "OSH_MAX_FRESHNESS_RISK": "Max. freshness risk",
    "SECURITY_MAX_SEVERITY": "Max. finding severity",
}

# What a severity target of "NONE" asks for.
_NOTHING_ALLOWED = {
    "OSH_MAX_SEVERITY": "No vulnerabilities",
    "OSH_MAX_LICENSE_RISK": "No license risks",
    "OSH_MAX_FRESHNESS_RISK": "No freshness risks",
    "SECURITY_MAX_SEVERITY": "No findings",
}

# Condition name to its label and the readable form of its values.
# Conditions with free-text values have no value mapping.
_CONDITIONS = {
    "businessCriticality": (
        "Business criticality",
        METADATA_BUSINESS_CRITICALITY_MAPPING,
    ),
    "deploymentType": ("Deployment type", METADATA_DEPLOYMENT_MAPPING),
    "lifecyclePhase": ("Lifecycle phase", METADATA_LIFECYCLE_MAPPING),
    "softwareDistributionStrategy": ("Distribution", METADATA_DISTRIBUTION_MAPPING),
    "technologyCategory": ("Technology", METADATA_TECHNOLOGY_CATEGORY_MAPPING),
    "division": ("Division", {}),
    "supplier": ("Supplier", {}),
    "team": ("Team", {}),
}

_TYPE_PREFIXES = ("ARCHITECTURE_QUALITY_", "MAINTAINABILITY_")


def capability_name(capability: str) -> str:
    return _CAPABILITY_NAMES[capability]


def objective_name(objective_type: str) -> str:
    if objective_type in _OBJECTIVE_NAMES:
        return _OBJECTIVE_NAMES[objective_type]
    name = objective_type
    for prefix in _TYPE_PREFIXES:
        name = name.removeprefix(prefix)
    return name.replace("_", " ").capitalize()


def format_target(objective_type: str, target: str | float | None) -> str:
    if target is None:
        return "System-specific"
    if target == "NONE":
        return _NOTHING_ALLOWED[objective_type]
    if isinstance(target, str):
        return target.capitalize()
    if objective_type == "TEST_CODE_RATIO":
        return f"≥ {round(target * 100)}%"
    return f"≥ {target:.1f}{print_star()}"


def format_scope(conditions: dict) -> str:
    """Describe the conditions of a portfolio objective; empty if it has none."""
    parts = []
    for name, values in conditions.items():
        if not values:
            continue
        label, value_names = _CONDITIONS.get(name, (name, {}))
        readable = ", ".join(value_names.get(value, value) for value in values)
        parts.append(f"{label}: {readable}")
    return "; ".join(parts)


def format_system_only_targets(rows) -> str:
    """One line naming the objective types that are only set per system."""
    if not rows:
        return ""
    parts = [
        f"{capability_name(row.capability)} {objective_name(row.type).lower()} "
        f"({row.systems} {'system' if row.systems == 1 else 'systems'})"
        for row in rows
    ]
    return f"Only set per system: {', '.join(parts)}"
