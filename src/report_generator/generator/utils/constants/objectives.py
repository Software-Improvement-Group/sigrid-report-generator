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

CAPABILITIES = (
    "ARCHITECTURE_QUALITY",
    "MAINTAINABILITY",
    "OPEN_SOURCE_HEALTH",
    "SECURITY",
)

# The capabilities on each objectives overview slide, in the order they are listed.
MAINTAINABILITY_AND_ARCHITECTURE = ("MAINTAINABILITY", "ARCHITECTURE_QUALITY")
OSH_AND_SECURITY = ("OPEN_SOURCE_HEALTH", "SECURITY")

# The order in which objective types are listed, overall objectives first.
OBJECTIVE_TYPES = (
    "ARCHITECTURE_QUALITY",
    "ARCHITECTURE_QUALITY_CODE_BREAKDOWN",
    "ARCHITECTURE_QUALITY_COMPONENT_COUPLING",
    "ARCHITECTURE_QUALITY_COMPONENT_ADJACENCY",
    "ARCHITECTURE_QUALITY_COMPONENT_COHESION",
    "ARCHITECTURE_QUALITY_COMMUNICATION_CENTRALIZATION",
    "ARCHITECTURE_QUALITY_DATA_COUPLING",
    "ARCHITECTURE_QUALITY_BOUNDED_EVOLUTION",
    "ARCHITECTURE_QUALITY_KNOWLEDGE_DISTRIBUTION",
    "ARCHITECTURE_QUALITY_COMPONENT_FRESHNESS",
    "MAINTAINABILITY",
    "TEST_CODE_RATIO",
    "MAINTAINABILITY_DUPLICATION",
    "MAINTAINABILITY_UNIT_SIZE",
    "MAINTAINABILITY_UNIT_COMPLEXITY",
    "MAINTAINABILITY_UNIT_INTERFACING",
    "MAINTAINABILITY_MODULE_COUPLING",
    "MAINTAINABILITY_COMPONENT_INDEPENDENCE",
    "MAINTAINABILITY_COMPONENT_ENTANGLEMENT",
    "OSH_MAX_SEVERITY",
    "OSH_MAX_LICENSE_RISK",
    "OSH_MAX_FRESHNESS_RISK",
    "SECURITY_MAX_SEVERITY",
)

# Allowed values of severity objectives, strictest first.
OBJECTIVE_SEVERITIES = ("NONE", "INFORMATION", "LOW", "MEDIUM", "HIGH", "CRITICAL")
