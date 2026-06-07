import pytest

from test.api.api_fixture import get_test_client
from test.api.contract_assertions import SUPPORTED_SUCCESS_RESPONSE_KINDS
from utils.endpoint_contracts import (
    declared_contract_endpoints,
    ENDPOINT_ERROR_CONTRACTS,
    ENGINE_ERROR_CONTRACTS,
    FORM_REQUIRED_FIELDS,
    JSON_REQUIRED_FIELDS,
    OPTIONAL_JSON_FIELDS,
    QUERY_REQUIRED_FIELDS,
    REQUEST_VALIDATION_ERROR_CONTRACTS,
    SUCCESS_RESPONSE_CONTRACTS,
)


@pytest.mark.parametrize("endpoint, required_fields", sorted(QUERY_REQUIRED_FIELDS.items()))
def test_query_contracts_reject_missing_required_fields(endpoint, required_fields):
    client = get_test_client()

    response = client.get("/" + endpoint)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Missing query parameter(s): %s" % ", ".join(required_fields),
        "code": "missing_query_parameter",
        "location": "query",
        "fields": list(required_fields),
    }


@pytest.mark.parametrize("endpoint, required_fields", sorted(JSON_REQUIRED_FIELDS.items()))
def test_json_contracts_reject_missing_body(endpoint, required_fields):
    client = get_test_client()

    response = client.post("/" + endpoint)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Expected JSON request body",
        "code": "expected_json_body",
        "location": "body",
        "fields": [],
    }


@pytest.mark.parametrize("endpoint, required_fields", sorted(JSON_REQUIRED_FIELDS.items()))
def test_json_contracts_reject_non_object_body(endpoint, required_fields):
    client = get_test_client()

    response = client.post("/" + endpoint, json=[])
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Expected JSON object request body",
        "code": "expected_json_object",
        "location": "body",
        "fields": [],
    }


@pytest.mark.parametrize("endpoint, required_fields", sorted(JSON_REQUIRED_FIELDS.items()))
def test_json_contracts_reject_missing_required_fields(endpoint, required_fields):
    client = get_test_client()

    response = client.post("/" + endpoint, json={})
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Missing JSON field(s): %s" % ", ".join(required_fields),
        "code": "missing_json_field",
        "location": "json",
        "fields": list(required_fields),
    }


@pytest.mark.parametrize("endpoint, required_fields", sorted(FORM_REQUIRED_FIELDS.items()))
def test_form_contracts_reject_missing_required_files(endpoint, required_fields):
    client = get_test_client()

    response = client.post("/" + endpoint, data={}, content_type="multipart/form-data")
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Missing form file field(s): %s" % ", ".join(required_fields),
        "code": "missing_form_file",
        "location": "form",
        "fields": list(required_fields),
    }


def test_request_validation_error_contracts_are_structured():
    expected_codes = {
        "expected_json_body",
        "expected_json_object",
        "missing_form_file",
        "missing_json_field",
        "missing_query_parameter",
        "invalid_numeric_field",
    }

    assert set(REQUEST_VALIDATION_ERROR_CONTRACTS) == expected_codes
    for contract in REQUEST_VALIDATION_ERROR_CONTRACTS.values():
        assert contract["status"] == 400
        assert contract["location"] in {"body", "form", "json", "query"}


def test_endpoint_error_contracts_are_structured():
    assert set(ENDPOINT_ERROR_CONTRACTS) == {"endpoint_error"}
    for contract in ENDPOINT_ERROR_CONTRACTS.values():
        assert contract["status"] == 400
        assert contract["location"] == "endpoint"


def test_engine_error_contracts_are_structured():
    assert set(ENGINE_ERROR_CONTRACTS) == {"engine_error"}
    for contract in ENGINE_ERROR_CONTRACTS.values():
        assert contract["status"] == 200
        assert contract["location"] == "engine"


def test_optional_json_fields_belong_to_json_contracts():
    for endpoint, optional_fields in OPTIONAL_JSON_FIELDS.items():
        assert endpoint in JSON_REQUIRED_FIELDS
        assert not set(optional_fields).intersection(JSON_REQUIRED_FIELDS[endpoint])


def test_success_response_contracts_belong_to_declared_endpoints():
    declared_endpoints = declared_contract_endpoints()

    for endpoint, contract in SUCCESS_RESPONSE_CONTRACTS.items():
        assert endpoint in declared_endpoints
        assert isinstance(contract["kind"], str)
        assert contract["kind"]
        if "series" in contract:
            assert contract["series"]
        if "required_top_level" in contract:
            assert contract["required_top_level"]
        if "contains" in contract:
            assert contract["contains"]
        if "initial_comment" in contract:
            assert contract["initial_comment"]


def test_success_response_contract_kinds_are_supported_by_assertions():
    contract_kinds = {contract["kind"] for contract in SUCCESS_RESPONSE_CONTRACTS.values()}

    assert contract_kinds.issubset(SUPPORTED_SUCCESS_RESPONSE_KINDS)


def test_success_response_contracts_match_current_api_success_tests():
    endpoints_with_success_tests = {
        "upload",
        "set_config",
        "clear_cache",
        "get_dataset_schema",
        "get_dataset_header",
        "apply_rmf_file_to_dataset",
        "get_plot_data",
        "append_file_to_dataset",
        "get_lightcurve",
        "get_power_density_spectrum",
        "get_fit_powerspectrum_result",
        "get_bootstrap_results",
        "get_dynamical_spectrum",
        "get_lomb_scargle_results",
        "get_fit_lomb_scargle_result",
        "get_pulse_search",
        "get_phaseogram",
        "get_divided_lightcurves_from_colors",
        "get_cross_spectrum",
        "get_covariance_spectrum",
        "get_phase_lag_spectrum",
        "get_rms_spectrum",
        "get_rms_vs_countrate",
        "get_joined_lightcurves",
        "get_plot_data_from_models",
        "get_intermediate_files",
        "bulk_analisys",
        "get_divided_lightcurve_ds",
        "publish",
        "subscribe",
    }

    assert set(SUCCESS_RESPONSE_CONTRACTS) == endpoints_with_success_tests
