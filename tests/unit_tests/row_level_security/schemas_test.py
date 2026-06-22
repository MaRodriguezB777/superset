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

import pytest
from marshmallow import ValidationError

from superset.row_level_security.schemas import (
    get_delete_ids_schema,
    RLSPostSchema,
    RLSPutSchema,
    RLSShowSchema,
    RolesSchema,
    TablesSchema,
)


def test_roles_schema_load() -> None:
    schema = RolesSchema()
    result = schema.load({"name": "Admin", "id": 1})
    assert result["name"] == "Admin"
    assert result["id"] == 1


def test_tables_schema_load() -> None:
    schema = TablesSchema()
    result = schema.load({"schema": "public", "table_name": "users", "id": 5})
    assert result["table_name"] == "users"
    assert result["schema"] == "public"


def test_rls_post_schema_valid() -> None:
    schema = RLSPostSchema()
    result = schema.load(
        {
            "name": "test_rule",
            "filter_type": "Regular",
            "tables": [1, 2],
            "roles": [1],
            "clause": "client_id = 9",
        }
    )
    assert result["name"] == "test_rule"
    assert result["filter_type"] == "Regular"
    assert result["tables"] == [1, 2]
    assert result["clause"] == "client_id = 9"


def test_rls_post_schema_rejects_empty_name() -> None:
    schema = RLSPostSchema()
    with pytest.raises(ValidationError):
        schema.load(
            {
                "name": "",
                "filter_type": "Regular",
                "tables": [1],
                "roles": [1],
                "clause": "1=1",
            }
        )


def test_rls_post_schema_rejects_missing_required_fields() -> None:
    schema = RLSPostSchema()
    with pytest.raises(ValidationError) as exc_info:
        schema.load({})
    errors = exc_info.value.messages
    assert "name" in errors
    assert "filter_type" in errors
    assert "tables" in errors
    assert "clause" in errors


def test_rls_post_schema_rejects_invalid_filter_type() -> None:
    schema = RLSPostSchema()
    with pytest.raises(ValidationError, match="filter_type"):
        schema.load(
            {
                "name": "test",
                "filter_type": "InvalidType",
                "tables": [1],
                "roles": [1],
                "clause": "1=1",
            }
        )


def test_rls_post_schema_rejects_empty_tables() -> None:
    schema = RLSPostSchema()
    with pytest.raises(ValidationError, match="tables"):
        schema.load(
            {
                "name": "test",
                "filter_type": "Regular",
                "tables": [],
                "roles": [1],
                "clause": "1=1",
            }
        )


def test_rls_post_schema_allows_optional_fields() -> None:
    schema = RLSPostSchema()
    result = schema.load(
        {
            "name": "test_rule",
            "filter_type": "Regular",
            "tables": [1],
            "roles": [1],
            "clause": "1=1",
            "description": "A test rule",
            "group_key": "department",
        }
    )
    assert result["description"] == "A test rule"
    assert result["group_key"] == "department"


def test_rls_put_schema_all_optional() -> None:
    schema = RLSPutSchema()
    result = schema.load({})
    assert result == {}


def test_rls_put_schema_partial_update() -> None:
    schema = RLSPutSchema()
    result = schema.load({"clause": "region = 'US'"})
    assert result["clause"] == "region = 'US'"


def test_rls_put_schema_rejects_invalid_filter_type() -> None:
    schema = RLSPutSchema()
    with pytest.raises(ValidationError, match="filter_type"):
        schema.load({"filter_type": "NotAFilterType"})


def test_rls_show_schema_dump() -> None:
    schema = RLSShowSchema()
    result = schema.dump(
        {
            "id": 1,
            "name": "test",
            "filter_type": "Regular",
            "roles": [{"name": "Admin", "id": 1}],
            "tables": [{"schema": "public", "table_name": "t", "id": 1}],
            "clause": "1=1",
            "group_key": "gk",
            "description": "desc",
        }
    )
    assert result["id"] == 1
    assert result["name"] == "test"
    assert len(result["roles"]) == 1
    assert len(result["tables"]) == 1


def test_get_delete_ids_schema_structure() -> None:
    assert get_delete_ids_schema["type"] == "array"
    items = get_delete_ids_schema["items"]
    assert isinstance(items, dict)
    assert items["type"] == "integer"
