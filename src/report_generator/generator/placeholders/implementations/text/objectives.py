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

from report_generator.generator.domain import (
    objectives_data,
    objectives_listing_data,
)
from report_generator.generator.placeholders.formatting.objectives import (
    format_system_only_targets,
)
from report_generator.generator.utils.constants.objectives import (
    MAINTAINABILITY_AND_ARCHITECTURE,
    OSH_AND_SECURITY,
)

from .base import text_placeholder


@text_placeholder()
def objectives_period_start():
    """The start date of the period on which objectives are being reported."""
    return objectives_data.comparison_period.start.strftime("%B %Y")


@text_placeholder()
def objectives_period_end():
    """The end date of the period on which objectives are being reported."""
    return objectives_data.comparison_period.end.strftime("%B %Y")


def _system_only_footnote(capabilities) -> str:
    rows = objectives_listing_data.get_system_only_targets(capabilities)
    return format_system_only_targets(rows)


@text_placeholder()
def objectives_overview_footnote():
    """The Maintainability and Architecture objective types that only have system-specific targets, which the overview table leaves out. Empty if there are none."""
    return _system_only_footnote(MAINTAINABILITY_AND_ARCHITECTURE)


@text_placeholder()
def objectives_overview_osh_security_footnote():
    """The Open Source Health and Security objective types that only have system-specific targets, which the overview table leaves out. Empty if there are none."""
    return _system_only_footnote(OSH_AND_SECURITY)
