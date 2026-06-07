from test.fixture import *

import pytest

from server import create_app
from utils.endpoint_contracts import JSON_REQUIRED_FIELDS, OPTIONAL_JSON_FIELDS, QUERY_REQUIRED_FIELDS


def get_test_client():
    app = create_app(testing=True)
    return app.test_client()


@pytest.mark.parametrize("endpoint, required_fields", sorted(QUERY_REQUIRED_FIELDS.items()))
def test_query_contracts_reject_missing_required_fields(endpoint, required_fields):
    client = get_test_client()

    response = client.get("/" + endpoint)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Missing query parameter(s): %s" % ", ".join(required_fields)
    }


@pytest.mark.parametrize("endpoint, required_fields", sorted(JSON_REQUIRED_FIELDS.items()))
def test_json_contracts_reject_missing_required_fields(endpoint, required_fields):
    client = get_test_client()

    response = client.post("/" + endpoint, json={})
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Missing JSON field(s): %s" % ", ".join(required_fields)
    }


def test_optional_json_fields_belong_to_json_contracts():
    for endpoint, optional_fields in OPTIONAL_JSON_FIELDS.items():
        assert endpoint in JSON_REQUIRED_FIELDS
        assert not set(optional_fields).intersection(JSON_REQUIRED_FIELDS[endpoint])
