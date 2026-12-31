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

from report_generator.generator.domain import objectives_data
from report_generator.generator.placeholders.implementations.base import (
    MultiParameterList,
    Placeholder,
    PlaceholderDocType,
)
from report_generator.generator.placeholders.implementations.images.base import (
    _AbstractImage,
    _AbstractParameterizedImagePlaceholder,
)
from report_generator.generator.placeholders.implementations.images.sankey.draw import (
    draw_sankey,
)
from report_generator.generator.utils.constants.objectives import CAPABILITIES


class _SankeyImage(_AbstractImage):
    @classmethod
    def draw_image(cls, width, height, fig_data):
        return draw_sankey((width, height), fig_data)


class ObjectivesSystemsSankeyPlaceholder(Placeholder, _SankeyImage):
    """Sankey diagram of the number of systems meeting all, some or none of their objectives
    at the start and at the end of the period, including systems new in the period."""

    key = "OBJECTIVES_SANKEY_SYSTEMS"
    __doc_type__ = PlaceholderDocType.IMAGE

    @classmethod
    def value(cls):
        return objectives_data.get_system_flows()


class ObjectivesCapabilitySankeyPlaceholder(
    _AbstractParameterizedImagePlaceholder, _SankeyImage
):
    """Sankey diagram of the number of objectives of one capability that are met or not met
    at the start and at the end of the period, including objectives of new systems."""

    key = "OBJECTIVES_SANKEY_{parameter}"
    allowed_parameters = MultiParameterList(CAPABILITIES)

    @classmethod
    def value(cls, capability):
        return objectives_data.get_capability_flows(capability)
