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

import matplotlib.pyplot as plt
import pytest
from matplotlib.colors import to_hex

from report_generator.generator.domain.portfolio.objectives import FlowState
from report_generator.generator.placeholders import rendering
from report_generator.generator.placeholders.implementations.images.sankey.draw import (
    draw_sankey,
)

GREEN = f"#{rendering.pptx.FIVE_STAR_COLOR}".lower()
RED = f"#{rendering.pptx.ONE_STAR_COLOR}".lower()
GREY = f"#{rendering.pptx.NA_STAR_COLOR}".lower()


@pytest.fixture(autouse=True)
def close_figures():
    yield
    plt.close("all")


def _draw(flows):
    return draw_sankey((8, 4), flows).axes[0]


def _texts(ax):
    return [text.get_text() for text in ax.texts]


@pytest.mark.parametrize(
    "source, target, color",
    [
        (FlowState.NONE_MET, FlowState.SOME_MET, GREEN),
        (FlowState.SOME_MET, FlowState.ALL_MET, GREEN),
        (FlowState.NOT_MET, FlowState.MET, GREEN),
        (FlowState.ALL_MET, FlowState.SOME_MET, RED),
        (FlowState.SOME_MET, FlowState.NONE_MET, RED),
        (FlowState.MET, FlowState.NOT_MET, RED),
        (FlowState.MET, FlowState.MET, GREY),
        (FlowState.NEW, FlowState.NONE_MET, GREY),
    ],
)
def test_ribbon_color_shows_the_direction_of_change(source, target, color):
    ax = _draw({(source, target): 1})

    assert to_hex(ax.collections[0].get_facecolor()[0]) == color


@pytest.mark.parametrize(
    "state, label",
    [
        (FlowState.ALL_MET, "All met"),
        (FlowState.SOME_MET, "Some met"),
        (FlowState.NONE_MET, "None met"),
        (FlowState.MET, "Met"),
        (FlowState.NOT_MET, "Not met"),
        (FlowState.NEW, "New"),
    ],
)
def test_every_state_is_labelled_with_its_count(state, label):
    assert f"{label}\n7" in _texts(_draw({(state, state): 7}))


def test_start_is_drawn_left_and_end_right():
    ax = _draw({(FlowState.NOT_MET, FlowState.MET): 4})
    positions = {text.get_text(): text.get_position()[0] for text in ax.texts}

    assert positions["Start of period"] < positions["End of period"]
    assert positions["Not met\n4"] < positions["Met\n4"]


def test_no_text_besides_captions_labels_and_counts():
    ax = _draw({(FlowState.MET, FlowState.MET): 1})

    assert sorted(_texts(ax)) == [
        "1",
        "End of period",
        "Met\n1",
        "Met\n1",
        "Start of period",
    ]
