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

from superset.sqllab.command_status import SqlJsonExecutionStatus
from superset.sqllab.execution_context_convertor import ExecutionContextConvertor
from superset.utils import json


def test_set_payload_with_has_results() -> None:
    convertor = ExecutionContextConvertor()
    execution_context = MagicMock()
    execution_context.get_execution_result.return_value = {
        "status": "success",
        "data": [{"col": 1}],
        "query": {"rows": 1},
    }

    convertor.set_payload(execution_context, SqlJsonExecutionStatus.HAS_RESULTS)
    assert convertor.payload == {
        "status": "success",
        "data": [{"col": 1}],
        "query": {"rows": 1},
    }


def test_set_payload_with_query_is_running() -> None:
    convertor = ExecutionContextConvertor()
    execution_context = MagicMock()
    mock_dict = {"id": 1, "status": "running"}
    execution_context.query.to_dict.return_value = mock_dict

    convertor.set_payload(execution_context, SqlJsonExecutionStatus.QUERY_IS_RUNNING)
    assert convertor.payload == mock_dict


def test_set_payload_with_no_execution_result() -> None:
    convertor = ExecutionContextConvertor()
    execution_context = MagicMock()
    execution_context.get_execution_result.return_value = None

    convertor.set_payload(execution_context, SqlJsonExecutionStatus.HAS_RESULTS)
    assert convertor.payload == {}


def test_serialize_payload_has_results() -> None:
    convertor = ExecutionContextConvertor()
    convertor.set_max_row_in_display(2)

    execution_context = MagicMock()
    execution_context.get_execution_result.return_value = {
        "status": "success",
        "data": [1, 2, 3],
        "query": {"rows": 3},
    }
    convertor.set_payload(execution_context, SqlJsonExecutionStatus.HAS_RESULTS)

    serialized = convertor.serialize_payload()
    parsed = json.loads(serialized)
    assert len(parsed["data"]) == 2
    assert parsed["displayLimitReached"] is True


def test_serialize_payload_query_is_running() -> None:
    convertor = ExecutionContextConvertor()
    convertor.set_max_row_in_display(100)

    execution_context = MagicMock()
    mock_dict = {"id": 42, "status": "running"}
    execution_context.query.to_dict.return_value = mock_dict
    convertor.set_payload(execution_context, SqlJsonExecutionStatus.QUERY_IS_RUNNING)

    serialized = convertor.serialize_payload()
    parsed = json.loads(serialized)
    assert parsed["query"]["id"] == 42
    assert parsed["query"]["status"] == "running"
