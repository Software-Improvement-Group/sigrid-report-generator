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

from report_generator.generator.domain.shared.errors import NoDataAvailableError
from report_generator.generator.domain.system.architecture import ArchitectureData

_API = "report_generator.generator.context.sigrid_api.get_architecture_findings"


def _api_response(architecture_rating):
    return {
        "ratings": {
            "architecture": architecture_rating,
            "subcharacteristics": {},
            "systemProperties": {},
        },
        "snapshotDate": "2026-12-09",
    }


class TestNoArchitectureData:
    @pytest.mark.parametrize("response", [_api_response(0), _api_response(None)])
    def test_system_without_rating_raises_no_data(self, response):
        with patch(_API, return_value=response):
            with pytest.raises(NoDataAvailableError):
                _ = ArchitectureData().data

    def test_rated_system_returns_data(self):
        response = _api_response(3.2)
        with patch(_API, return_value=response):
            assert ArchitectureData().data == response
