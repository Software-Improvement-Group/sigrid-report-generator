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

import io
import logging
from abc import ABC

import matplotlib.pyplot as plt
from pptx.util import Inches

from report_generator.generator.placeholders import rendering
from report_generator.generator.placeholders.implementations.base import (
    ParameterizedPlaceholder,
    PlaceholderDocType,
)


class _AbstractImage:
    BUNDLE_COLOR = f"#{rendering.pptx.SIG_GREY_COLOR}"
    NA_STAR_COLOR = f"#{rendering.pptx.NA_STAR_COLOR}"

    @classmethod
    def resolve_pptx(cls, presentation, key, value_cb):
        """Replace each shape holding `key` with `cls.draw_image` of the value."""
        shapes = rendering.pptx.find_shapes(presentation, key)
        if not shapes:
            return
        fig_data = value_cb()
        for shape in shapes:
            fig = cls.draw_image(
                width=shape.width.inches,
                height=shape.height.inches,
                fig_data=fig_data,
            )
            cls.create_and_add_image_to_slide(shape, fig)

    @staticmethod
    def create_and_add_image_to_slide(shape_placeholder, fig):
        pos_left = shape_placeholder.left.inches
        pos_top = shape_placeholder.top.inches
        pos_width = shape_placeholder.width.inches
        pos_height = shape_placeholder.height.inches

        if fig is None:
            logging.warning("Figure data of an image placeholder is None.")
            return

        with io.BytesIO() as buf:
            fig.savefig(
                buf, dpi="figure", bbox_inches="tight", transparent=True, pad_inches=0
            )
            buf.seek(0)

            shape_placeholder.part.slide.shapes.add_picture(
                buf,
                left=Inches(pos_left),
                top=Inches(pos_top),
                width=Inches(pos_width),
                height=Inches(pos_height),
            )

        rendering.pptx.remove_shape(shape_placeholder)
        plt.close("all")


class _AbstractParameterizedImagePlaceholder(
    ParameterizedPlaceholder, _AbstractImage, ABC
):
    __doc_type__ = PlaceholderDocType.IMAGE
