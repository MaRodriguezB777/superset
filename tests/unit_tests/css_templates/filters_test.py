# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.

from unittest.mock import MagicMock

from superset.css_templates.filters import CssTemplateAllTextFilter


def _make_filter() -> CssTemplateAllTextFilter:
    return CssTemplateAllTextFilter(column_name="template_name", datamodel=MagicMock())


def test_filter_name() -> None:
    assert CssTemplateAllTextFilter.arg_name == "css_template_all_text"


def test_apply_returns_unmodified_query_for_empty_value() -> None:
    f = _make_filter()
    mock_query = MagicMock()
    result = f.apply(mock_query, "")
    assert result is mock_query


def test_apply_returns_unmodified_query_for_none_value() -> None:
    f = _make_filter()
    mock_query = MagicMock()
    result = f.apply(mock_query, None)
    assert result is mock_query


def test_apply_calls_filter_for_nonempty_value() -> None:
    f = _make_filter()
    mock_query = MagicMock()
    f.apply(mock_query, "my_search")
    mock_query.filter.assert_called_once()
