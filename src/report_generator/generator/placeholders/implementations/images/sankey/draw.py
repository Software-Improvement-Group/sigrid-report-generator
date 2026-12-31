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

from typing import NamedTuple

import matplotlib.pyplot as plt
import numpy as np

from report_generator.generator.domain.portfolio.objectives import (
    Flows,
    FlowState,
)
from report_generator.generator.placeholders import rendering
from report_generator.generator.placeholders.implementations.images.sankey.layout import (
    compute_layout,
)

_GREEN = f"#{rendering.pptx.FIVE_STAR_COLOR}"
_ORANGE = f"#{rendering.pptx.TWO_STAR_COLOR}"
_RED = f"#{rendering.pptx.ONE_STAR_COLOR}"
_GREY = f"#{rendering.pptx.NA_STAR_COLOR}"
_TEXT = f"#{rendering.pptx.SIG_BLUE_COLOR}"

_NODE_STYLES = {
    FlowState.ALL_MET: ("All met", _GREEN),
    FlowState.SOME_MET: ("Some met", _ORANGE),
    FlowState.NONE_MET: ("None met", _RED),
    FlowState.MET: ("Met", _GREEN),
    FlowState.NOT_MET: ("Not met", _RED),
    FlowState.NEW: ("New", _GREY),
}
_BAR_WIDTH = 0.025
_LABEL_OFFSET = _BAR_WIDTH + 0.015
_FONT_SIZE = 10


class _Column(NamedTuple):
    """Where the bars and labels of one side of the diagram go."""

    bar_left: float
    label_x: float
    align: str


_START = _Column(-_BAR_WIDTH, -_LABEL_OFFSET, "right")
_END = _Column(1, 1 + _LABEL_OFFSET, "left")


class _Label(NamedTuple):
    x: float
    y: float
    text: str
    align: str
    size: int = _FONT_SIZE


def _ribbon_color(source: FlowState, target: FlowState) -> str:
    order = list(FlowState)
    if source in (target, FlowState.NEW):
        return _GREY
    return _GREEN if order.index(target) < order.index(source) else _RED


class _Canvas:
    """The axes a diagram is drawn on."""

    def __init__(self, size: tuple[float, float]):
        self.figure = plt.figure(figsize=size, dpi=200)
        self._ax = self.figure.add_axes((0, 0, 1, 1))
        self._ax.set_xlim(-0.2, 1.2)
        self._ax.set_ylim(1, -0.1)
        self._ax.axis("off")

    def draw_ribbon(self, ribbon):
        t = np.linspace(0, 1, 100)
        ease = t * t * (3 - 2 * t)
        top = ribbon.source_top + (ribbon.target_top - ribbon.source_top) * ease
        self._ax.fill_between(
            t,
            top,
            top + ribbon.height,
            color=_ribbon_color(ribbon.source, ribbon.target),
            alpha=0.45,
            linewidth=0,
        )
        # Next to the source, where ribbons have not crossed yet.
        middle = ribbon.source_top + ribbon.height / 2
        self._write(_Label(0.04, middle, str(ribbon.count), "left"))

    def draw_nodes(self, nodes, column: _Column):
        for node in nodes:
            label, color = _NODE_STYLES[node.key]
            corner = (column.bar_left, node.top)
            self._ax.add_patch(
                plt.Rectangle(corner, _BAR_WIDTH, node.height, color=color)
            )
            middle = node.top + node.height / 2
            text = f"{label}\n{node.count}"
            self._write(_Label(column.label_x, middle, text, column.align))

    def draw_captions(self):
        size = _FONT_SIZE + 1
        self._write(_Label(0, -0.06, "Start of period", "left", size))
        self._write(_Label(1, -0.06, "End of period", "right", size))

    def _write(self, label: _Label):
        self._ax.text(
            label.x,
            label.y,
            label.text,
            ha=label.align,
            va="center",
            color=_TEXT,
            fontsize=label.size,
        )


def draw_sankey(size: tuple[float, float], flows: Flows):
    """A figure of `size` (width, height) inches."""
    layout = compute_layout(flows, list(FlowState))
    canvas = _Canvas(size)
    for ribbon in layout.ribbons:
        canvas.draw_ribbon(ribbon)
    canvas.draw_nodes(layout.sources, _START)
    canvas.draw_nodes(layout.targets, _END)
    canvas.draw_captions()
    return canvas.figure
