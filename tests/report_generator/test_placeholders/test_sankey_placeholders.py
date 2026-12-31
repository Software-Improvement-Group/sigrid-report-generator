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

import matplotlib.pyplot as plt
import pytest
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.util import Inches

from report_generator.generator.domain.portfolio.objectives import FlowState
from report_generator.generator.domain.shared.errors import NoDataAvailableError
from report_generator.generator.placeholders.implementations.images import placeholders
from report_generator.generator.placeholders.implementations.images.sankey.placeholders import (
    ObjectivesCapabilitySankeyPlaceholder,
    ObjectivesSystemsSankeyPlaceholder,
)
from report_generator.generator.report import Report, ReportType

plt.switch_backend("Agg")

DOMAIN = (
    "report_generator.generator.placeholders.implementations.images.sankey"
    ".placeholders.objectives_data"
)
FLOWS = {(FlowState.MET, FlowState.MET): 1}


def _report(*keys):
    """A presentation with one slide per key."""
    presentation = Presentation()
    for key in keys:
        slide = presentation.slides.add_slide(presentation.slide_layouts[6])
        box = slide.shapes.add_textbox(Inches(1), Inches(2), Inches(8), Inches(4))
        box.text_frame.text = key
    return Report(presentation, ReportType.PRESENTATION)


def test_placeholders_are_registered():
    assert {
        ObjectivesSystemsSankeyPlaceholder,
        ObjectivesCapabilitySankeyPlaceholder,
    } <= placeholders


@patch(DOMAIN)
def test_key_is_replaced_by_a_picture_of_the_same_size(domain):
    domain.get_system_flows.return_value = FLOWS
    report = _report("OBJECTIVES_SANKEY_SYSTEMS")

    ObjectivesSystemsSankeyPlaceholder.resolve(report)

    (picture,) = report.content.slides[0].shapes
    assert picture.shape_type == MSO_SHAPE_TYPE.PICTURE
    assert (picture.left, picture.top) == (Inches(1), Inches(2))
    assert (picture.width, picture.height) == (Inches(8), Inches(4))


@pytest.mark.parametrize(
    "capability",
    ["ARCHITECTURE_QUALITY", "MAINTAINABILITY", "OPEN_SOURCE_HEALTH", "SECURITY"],
)
@patch(DOMAIN)
def test_capability_key_shows_that_capability(domain, capability):
    domain.get_capability_flows.return_value = FLOWS
    report = _report(f"OBJECTIVES_SANKEY_{capability}")

    ObjectivesCapabilitySankeyPlaceholder.resolve(report)

    domain.get_capability_flows.assert_called_once_with(capability)
    assert report.content.slides[0].shapes[0].shape_type == MSO_SHAPE_TYPE.PICTURE


@patch(DOMAIN)
def test_slide_without_data_is_removed(domain):
    domain.get_system_flows.side_effect = NoDataAvailableError("nothing")
    report = _report("OBJECTIVES_SANKEY_SYSTEMS", "OTHER")

    ObjectivesSystemsSankeyPlaceholder.resolve(report)

    (slide,) = report.content.slides
    assert slide.shapes[0].text_frame.text == "OTHER"


@patch(DOMAIN)
def test_data_is_not_fetched_for_templates_without_the_key(domain):
    report = _report("OTHER")

    ObjectivesSystemsSankeyPlaceholder.resolve(report)
    ObjectivesCapabilitySankeyPlaceholder.resolve(report)

    assert not domain.method_calls
