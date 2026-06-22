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

import pytest

from superset.sql_validators.base import BaseSQLValidator, SQLValidationAnnotation


def test_annotation_attributes() -> None:
    annotation = SQLValidationAnnotation(
        message="error near SELECT",
        line_number=3,
        start_column=5,
        end_column=10,
    )
    assert annotation.message == "error near SELECT"
    assert annotation.line_number == 3
    assert annotation.start_column == 5
    assert annotation.end_column == 10


def test_annotation_to_dict() -> None:
    annotation = SQLValidationAnnotation(
        message="syntax error",
        line_number=1,
        start_column=1,
        end_column=5,
    )
    result = annotation.to_dict()
    assert result == {
        "message": "syntax error",
        "line_number": 1,
        "start_column": 1,
        "end_column": 5,
    }


def test_annotation_to_dict_with_none_values() -> None:
    annotation = SQLValidationAnnotation(
        message="generic error",
        line_number=None,
        start_column=None,
        end_column=None,
    )
    result = annotation.to_dict()
    assert result["line_number"] is None
    assert result["start_column"] is None
    assert result["end_column"] is None
    assert result["message"] == "generic error"


def test_base_validator_raises_not_implemented() -> None:
    mock_db = MagicMock()
    with pytest.raises(NotImplementedError):
        BaseSQLValidator.validate(
            sql="SELECT 1",
            catalog=None,
            schema=None,
            database=mock_db,
        )


def test_base_validator_name() -> None:
    assert BaseSQLValidator.name == "BaseSQLValidator"


def test_get_validator_by_name_returns_none_for_unknown() -> None:
    from superset.sql_validators import get_validator_by_name

    assert get_validator_by_name("NonExistentValidator") is None


def test_get_validator_by_name_returns_postgres() -> None:
    from superset.sql_validators import get_validator_by_name
    from superset.sql_validators.postgres import PostgreSQLValidator

    assert get_validator_by_name("PostgreSQLValidator") is PostgreSQLValidator


def test_get_validator_by_name_returns_presto() -> None:
    from superset.sql_validators import get_validator_by_name
    from superset.sql_validators.presto_db import PrestoDBSQLValidator

    assert get_validator_by_name("PrestoDBSQLValidator") is PrestoDBSQLValidator
