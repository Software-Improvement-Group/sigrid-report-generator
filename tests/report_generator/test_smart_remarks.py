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
from report_generator.generator.placeholders.formatting import smart_remarks


class TestArchMetricRemarksWithoutRatings:
    def test_worst_remark_is_empty_when_no_metric_is_rated(self):
        assert smart_remarks.arch_worst_metric_remark({}) == ""

    def test_best_remark_is_none_when_no_metric_is_rated(self):
        assert smart_remarks.arch_best_metric_remark({}) is None

    def test_unrated_zero_metrics_are_ignored(self):
        zero_ratings = {"codeBreakdown": 0.0, "componentCoupling": 0.0}

        assert smart_remarks.arch_worst_metric_remark(zero_ratings) == ""
        assert smart_remarks.arch_best_metric_remark(zero_ratings) is None
