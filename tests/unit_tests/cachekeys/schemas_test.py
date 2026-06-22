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

from superset.cachekeys.schemas import CacheInvalidationRequestSchema, Datasource


def test_datasource_schema_valid() -> None:
    schema = Datasource()
    result = schema.load(
        {
            "database_name": "my_db",
            "datasource_name": "my_table",
            "schema": "public",
            "datasource_type": "table",
        }
    )
    assert result["database_name"] == "my_db"
    assert result["datasource_type"] == "table"


def test_datasource_schema_rejects_invalid_type() -> None:
    schema = Datasource()
    with pytest.raises(ValidationError, match="datasource_type"):
        schema.load(
            {
                "datasource_type": "invalid_type",
            }
        )


def test_datasource_schema_allows_null_catalog() -> None:
    schema = Datasource()
    result = schema.load(
        {
            "datasource_type": "table",
            "catalog": None,
        }
    )
    assert result["catalog"] is None


def test_cache_invalidation_request_with_uids() -> None:
    schema = CacheInvalidationRequestSchema()
    result = schema.load({"datasource_uids": ["uid1", "uid2"]})
    assert result["datasource_uids"] == ["uid1", "uid2"]


def test_cache_invalidation_request_with_datasources() -> None:
    schema = CacheInvalidationRequestSchema()
    result = schema.load(
        {
            "datasources": [
                {
                    "database_name": "db",
                    "datasource_name": "tbl",
                    "datasource_type": "table",
                    "schema": "public",
                }
            ]
        }
    )
    assert len(result["datasources"]) == 1
    assert result["datasources"][0]["database_name"] == "db"


def test_cache_invalidation_request_empty() -> None:
    schema = CacheInvalidationRequestSchema()
    result = schema.load({})
    assert "datasource_uids" not in result
    assert "datasources" not in result


def test_cache_invalidation_request_both_fields() -> None:
    schema = CacheInvalidationRequestSchema()
    result = schema.load(
        {
            "datasource_uids": ["uid1"],
            "datasources": [
                {
                    "datasource_type": "table",
                    "database_name": "db",
                    "datasource_name": "tbl",
                    "schema": "public",
                }
            ],
        }
    )
    assert len(result["datasource_uids"]) == 1
    assert len(result["datasources"]) == 1
