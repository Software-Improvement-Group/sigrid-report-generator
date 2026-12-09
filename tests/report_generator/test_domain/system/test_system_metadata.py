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

from report_generator.generator.context import sigrid_api
from report_generator.generator.domain.system.system_metadata import SystemMetadata

_GET_METADATA = "report_generator.generator.context.sigrid_api.get_system_metadata"


@pytest.fixture
def system_in_context():
    def _set(system):
        sigrid_api.set_context(system=system)

    yield _set
    sigrid_api.reset_context()


def test_display_name_is_used_when_set():
    with patch(_GET_METADATA, return_value={"displayName": "Shiny App"}):
        assert SystemMetadata().display_name == "Shiny App"


@pytest.mark.parametrize(("system", "expected"), [("my-app", "My-app"), ("abc", "ABC")])
def test_display_name_falls_back_to_formatted_system_name(
    system_in_context, system, expected
):
    system_in_context(system)
    with patch(_GET_METADATA, return_value={"displayName": None}):
        assert SystemMetadata().display_name == expected
