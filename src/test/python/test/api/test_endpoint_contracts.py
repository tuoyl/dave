import pytest

from test.api.api_fixture import (
    append_file_payload,
    bootstrap_results_payload,
    bulk_analysis_payload,
    covariance_spectrum_payload,
    cross_spectrum_payload,
    divided_lightcurve_dataset_payload,
    divided_lightcurves_from_colors_payload,
    dynamical_spectrum_payload,
    fit_lomb_scargle_payload,
    fit_powerspectrum_payload,
    get_test_client,
    intermediate_files_payload,
    joined_lightcurves_payload,
    lightcurve_payload,
    lomb_scargle_payload,
    phase_lag_spectrum_payload,
    phaseogram_payload,
    plot_data_from_models_payload,
    plot_data_payload,
    power_density_spectrum_payload,
    publish_payload,
    pulse_search_payload,
    rms_spectrum_payload,
    rms_vs_countrate_payload,
    server_config_payload,
)
from test.api.contract_assertions import SUPPORTED_SUCCESS_RESPONSE_KINDS
from utils.endpoint_contracts import (
    declared_contract_endpoints,
    ENDPOINT_ERROR_CONTRACTS,
    ENGINE_ERROR_CONTRACTS,
    FORM_REQUIRED_FIELDS,
    JSON_FIELD_SCHEMAS,
    JSON_FIELD_TYPES,
    JSON_REQUIRED_FIELDS,
    NUMERIC_JSON_FIELDS,
    OPTIONAL_JSON_FIELDS,
    QUERY_REQUIRED_FIELDS,
    REQUEST_VALIDATION_ERROR_CONTRACTS,
    SUCCESS_RESPONSE_CONTRACTS,
)


NUMERIC_PAYLOAD_FACTORIES = {
    "get_bootstrap_results": bootstrap_results_payload,
    "get_covariance_spectrum": covariance_spectrum_payload,
    "get_cross_spectrum": cross_spectrum_payload,
    "get_divided_lightcurves_from_colors": divided_lightcurves_from_colors_payload,
    "get_dynamical_spectrum": dynamical_spectrum_payload,
    "get_fit_lomb_scargle_result": fit_lomb_scargle_payload,
    "get_fit_powerspectrum_result": fit_powerspectrum_payload,
    "get_joined_lightcurves": joined_lightcurves_payload,
    "get_lightcurve": lightcurve_payload,
    "get_lomb_scargle_results": lomb_scargle_payload,
    "get_phase_lag_spectrum": phase_lag_spectrum_payload,
    "get_phaseogram": phaseogram_payload,
    "get_power_density_spectrum": power_density_spectrum_payload,
    "get_pulse_search": pulse_search_payload,
    "get_rms_spectrum": rms_spectrum_payload,
    "get_rms_vs_countrate": rms_vs_countrate_payload,
}


JSON_FIELD_TYPE_PAYLOAD_FACTORIES = {
    "append_file_to_dataset": append_file_payload,
    "bulk_analisys": bulk_analysis_payload,
    "get_bootstrap_results": bootstrap_results_payload,
    "get_covariance_spectrum": covariance_spectrum_payload,
    "get_cross_spectrum": cross_spectrum_payload,
    "get_divided_lightcurve_ds": divided_lightcurve_dataset_payload,
    "get_divided_lightcurves_from_colors": divided_lightcurves_from_colors_payload,
    "get_dynamical_spectrum": dynamical_spectrum_payload,
    "get_fit_lomb_scargle_result": fit_lomb_scargle_payload,
    "get_fit_powerspectrum_result": fit_powerspectrum_payload,
    "get_intermediate_files": intermediate_files_payload,
    "get_joined_lightcurves": joined_lightcurves_payload,
    "get_lightcurve": lightcurve_payload,
    "get_lomb_scargle_results": lomb_scargle_payload,
    "get_phase_lag_spectrum": phase_lag_spectrum_payload,
    "get_phaseogram": phaseogram_payload,
    "get_plot_data": plot_data_payload,
    "get_plot_data_from_models": plot_data_from_models_payload,
    "get_power_density_spectrum": power_density_spectrum_payload,
    "get_pulse_search": pulse_search_payload,
    "get_rms_spectrum": rms_spectrum_payload,
    "get_rms_vs_countrate": rms_vs_countrate_payload,
    "publish": publish_payload,
    "set_config": server_config_payload,
}


def numeric_json_field_cases():
    for endpoint, numeric_fields_by_type in sorted(NUMERIC_JSON_FIELDS.items()):
        for expected_type, fields in sorted(numeric_fields_by_type.items()):
            for field in fields:
                yield endpoint, field, expected_type


def declared_json_fields(endpoint):
    return set(JSON_REQUIRED_FIELDS[endpoint]) | set(OPTIONAL_JSON_FIELDS.get(endpoint, ()))


def json_field_type_cases():
    for endpoint, fields_by_type in sorted(JSON_FIELD_TYPES.items()):
        for expected_type, fields in sorted(fields_by_type.items()):
            for field in fields:
                yield endpoint, field, expected_type


def json_field_schema_cases():
    for endpoint, fields_by_schema in sorted(JSON_FIELD_SCHEMAS.items()):
        for expected_schema, fields in sorted(fields_by_schema.items()):
            for field in fields:
                yield endpoint, field, expected_schema


def axis_field_schema_cases():
    for endpoint, field, expected_schema in json_field_schema_cases():
        if expected_schema in {"axis_list", "axis_pair"}:
            yield endpoint, field, expected_schema


def numeric_pair_field_schema_cases():
    for endpoint, field, expected_schema in json_field_schema_cases():
        if expected_schema == "numeric_pair":
            yield endpoint, field, expected_schema


def lightcurve_stat_options_field_schema_cases():
    for endpoint, field, expected_schema in json_field_schema_cases():
        if expected_schema == "lightcurve_stat_options":
            yield endpoint, field, expected_schema


def lightcurve_variance_options_field_schema_cases():
    for endpoint, field, expected_schema in json_field_schema_cases():
        if expected_schema == "lightcurve_variance_options":
            yield endpoint, field, expected_schema


def numeric_triple_field_schema_cases():
    for endpoint, field, expected_schema in json_field_schema_cases():
        if expected_schema == "numeric_triple":
            yield endpoint, field, expected_schema


def numeric_list_field_schema_cases():
    for endpoint, field, expected_schema in json_field_schema_cases():
        if expected_schema == "numeric_list":
            yield endpoint, field, expected_schema


def enum_field_schema_cases():
    enum_schemas = {
        "lomb_scargle_norm",
        "pds_norm",
        "pds_type",
        "pulse_search_mode",
        "rms_norm",
    }
    for endpoint, field, expected_schema in json_field_schema_cases():
        if expected_schema in enum_schemas:
            yield endpoint, field, expected_schema


def filter_field_schema_cases():
    for endpoint, field, expected_schema in json_field_schema_cases():
        if expected_schema == "filter_list":
            yield endpoint, field, expected_schema


def model_field_schema_cases():
    for endpoint, field, expected_schema in json_field_schema_cases():
        if expected_schema == "model_list":
            yield endpoint, field, expected_schema


def prior_field_schema_cases():
    for endpoint, field, expected_schema in json_field_schema_cases():
        if expected_schema == "prior_list":
            yield endpoint, field, expected_schema


def sampling_params_field_schema_cases():
    for endpoint, field, expected_schema in json_field_schema_cases():
        if expected_schema == "sampling_params":
            yield endpoint, field, expected_schema


def server_config_field_schema_cases():
    for endpoint, field, expected_schema in json_field_schema_cases():
        if expected_schema == "server_config":
            yield endpoint, field, expected_schema


def plot_config_field_schema_cases():
    for endpoint, field, expected_schema in json_field_schema_cases():
        if expected_schema == "plot_config_list":
            yield endpoint, field, expected_schema


def plot_style_field_schema_cases():
    for endpoint, field, expected_schema in json_field_schema_cases():
        if expected_schema == "plot_style":
            yield endpoint, field, expected_schema


def invalid_schema_value(field, expected_schema):
    if expected_schema == "axis_pair":
        return [{"table": "EVENTS", "column": "TIME"}], field, expected_schema
    if expected_schema == "axis_list":
        return [], field, expected_schema
    if expected_schema == "filter_list":
        return [None], "%s[0]" % field, "object"
    if expected_schema == "lightcurve_stat_options":
        return {}, "%s.niter" % field, "option_item"
    if expected_schema == "lightcurve_variance_options":
        return {"min_counts": 10}, "%s.min_bins" % field, "option_item"
    if expected_schema == "lomb_scargle_norm":
        return "unsupported", field, expected_schema
    if expected_schema == "model_list":
        return [None], "%s[0]" % field, "object"
    if expected_schema == "non_empty_string":
        return "", field, expected_schema
    if expected_schema == "numeric_list":
        return [0, "not-a-number"], "%s[1]" % field, "float"
    if expected_schema == "numeric_pair":
        return [], field, expected_schema
    if expected_schema == "numeric_triple":
        return [0, 1], field, expected_schema
    if expected_schema == "pds_norm":
        return "unsupported", field, expected_schema
    if expected_schema == "pds_type":
        return "unsupported", field, expected_schema
    if expected_schema == "plot_config_list":
        return [None], "%s[0]" % field, "object"
    if expected_schema == "plot_style":
        return {}, "%s.type" % field, "style_item"
    if expected_schema == "pulse_search_mode":
        return "unsupported", field, expected_schema
    if expected_schema == "prior_list":
        return [None], "%s[0]" % field, "object"
    if expected_schema == "rms_norm":
        return "abs", field, expected_schema
    if expected_schema == "sampling_params":
        return {"nwalkers": 1}, "%s.niter" % field, "sampling_param"
    if expected_schema == "server_config":
        return {"IS_LOCAL_SERVER": True}, "%s.LOG_TO_SERVER_ENABLED" % field, "config_item"
    if expected_schema == "string_list":
        return [None], "%s[0]" % field, "string"
    raise AssertionError("Unsupported schema: %s" % expected_schema)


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


@pytest.mark.parametrize("endpoint, field, expected_type", list(numeric_json_field_cases()))
def test_json_contracts_reject_invalid_numeric_fields(endpoint, field, expected_type):
    client = get_test_client()
    payload = NUMERIC_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = "not-a-number"

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid numeric field '%s': expected %s" % (field, expected_type),
        "code": "invalid_numeric_field",
        "location": "json",
        "fields": [field],
        "expected_type": expected_type,
    }


@pytest.mark.parametrize("endpoint, field, expected_type", list(json_field_type_cases()))
def test_json_contracts_reject_invalid_field_types(endpoint, field, expected_type):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [] if expected_type == "object" else {}

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected %s" % (field, expected_type),
        "code": "invalid_json_field_type",
        "location": "json",
        "fields": [field],
        "expected_type": expected_type,
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(json_field_schema_cases()))
def test_json_contracts_reject_invalid_field_schemas(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    invalid_value, expected_field, expected_type = invalid_schema_value(field, expected_schema)
    payload[field] = invalid_value

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected %s" % (expected_field, expected_type),
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [expected_field],
        "expected_type": expected_type,
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(axis_field_schema_cases()))
def test_json_contracts_reject_axis_items_without_required_keys(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [
        {"table": "EVENTS"},
        {"table": "EVENTS", "column": "PHA"},
    ]
    field_path = "%s[0].column" % field

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected axis_item" % field_path,
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [field_path],
        "expected_type": "axis_item",
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(numeric_pair_field_schema_cases()))
def test_json_contracts_reject_invalid_numeric_pair_items(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [0, "not-a-number"]
    field_path = "%s[1]" % field

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected float" % field_path,
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [field_path],
        "expected_type": "float",
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(numeric_triple_field_schema_cases()))
def test_json_contracts_reject_invalid_numeric_triple_items(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [0, 1, "not-a-number"]
    field_path = "%s[2]" % field

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected float" % field_path,
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [field_path],
        "expected_type": "float",
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(numeric_list_field_schema_cases()))
def test_json_contracts_reject_invalid_numeric_list_items(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [0, "not-a-number"]
    field_path = "%s[1]" % field

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected float" % field_path,
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [field_path],
        "expected_type": "float",
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(enum_field_schema_cases()))
def test_json_contracts_reject_invalid_enum_values(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    invalid_value, expected_field, expected_type = invalid_schema_value(field, expected_schema)
    payload[field] = invalid_value

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected %s" % (expected_field, expected_type),
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [expected_field],
        "expected_type": expected_type,
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(filter_field_schema_cases()))
def test_json_contracts_reject_filter_items_without_required_keys(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [
        {"table": "EVENTS", "column": "TIME", "from": 0},
    ]
    field_path = "%s[0].to" % field

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected filter_item" % field_path,
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [field_path],
        "expected_type": "filter_item",
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(filter_field_schema_cases()))
def test_json_contracts_reject_invalid_filter_numeric_items(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [
        {"table": "EVENTS", "column": "TIME", "from": 0, "to": "not-a-number"},
    ]
    field_path = "%s[0].to" % field

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected float" % field_path,
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [field_path],
        "expected_type": "float",
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(lightcurve_stat_options_field_schema_cases()))
def test_json_contracts_reject_lightcurve_stat_options_without_active_params(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = {"niter": 10, "lam": 1000}
    field_path = "%s.p" % field

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected option_item" % field_path,
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [field_path],
        "expected_type": "option_item",
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(lightcurve_stat_options_field_schema_cases()))
def test_json_contracts_reject_invalid_lightcurve_stat_option_values(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = {"niter": "not-an-integer"}
    field_path = "%s.niter" % field

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected integer" % field_path,
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [field_path],
        "expected_type": "integer",
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(lightcurve_variance_options_field_schema_cases()))
def test_json_contracts_reject_invalid_lightcurve_variance_option_values(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = {
        "min_counts": 10,
        "min_bins": 20,
        "mean_count": "not-an-integer",
    }
    field_path = "%s.mean_count" % field

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected integer" % field_path,
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [field_path],
        "expected_type": "integer",
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(plot_config_field_schema_cases()))
def test_json_contracts_reject_plot_configs_without_required_keys(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [
        {"id": "bulk_lc", "class": "LcPlot", "filters": []},
    ]
    field_path = "%s[0].dt" % field

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected plot_config" % field_path,
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [field_path],
        "expected_type": "plot_config",
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(plot_config_field_schema_cases()))
def test_json_contracts_reject_invalid_plot_config_numeric_fields(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [
        {"id": "bulk_lc", "class": "LcPlot", "dt": "not-a-number", "filters": []},
    ]
    field_path = "%s[0].dt" % field

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected float" % field_path,
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [field_path],
        "expected_type": "float",
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(plot_config_field_schema_cases()))
def test_json_contracts_reject_invalid_plot_config_filters(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [
        {"id": "bulk_lc", "class": "LcPlot", "dt": 16, "filters": [None]},
    ]
    field_path = "%s[0].filters[0]" % field

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected object" % field_path,
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [field_path],
        "expected_type": "object",
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(plot_style_field_schema_cases()))
def test_json_contracts_reject_invalid_plot_style_types(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = {"type": None}
    field_path = "%s.type" % field

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected string" % field_path,
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [field_path],
        "expected_type": "string",
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(model_field_schema_cases()))
def test_json_contracts_reject_unknown_model_types(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [{"type": "Unsupported", "amplitude": 1.0}]
    field_path = "%s[0].type" % field

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected model_type" % field_path,
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [field_path],
        "expected_type": "model_type",
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(model_field_schema_cases()))
def test_json_contracts_reject_models_without_required_params(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [{"type": "Gaussian", "amplitude": 1.0, "mean": 0.0}]
    field_path = "%s[0].stddev" % field

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected model_item" % field_path,
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [field_path],
        "expected_type": "model_item",
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(model_field_schema_cases()))
def test_json_contracts_reject_invalid_model_numeric_params(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [{"type": "Const", "amplitude": "not-a-number"}]
    field_path = "%s[0].amplitude" % field

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected float" % field_path,
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [field_path],
        "expected_type": "float",
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(model_field_schema_cases()))
def test_json_contracts_reject_invalid_fixed_model_params(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [{"type": "Const", "amplitude": 1.0, "fixed": ["mean"]}]
    field_path = "%s[0].fixed[0]" % field

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected model_param" % field_path,
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [field_path],
        "expected_type": "model_param",
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(prior_field_schema_cases()))
def test_json_contracts_reject_unknown_prior_types(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [{"amplitude": {"type": "unsupported", "min": 0, "max": 1}}]
    field_path = "%s[0].amplitude.type" % field

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected prior_type" % field_path,
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [field_path],
        "expected_type": "prior_type",
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(prior_field_schema_cases()))
def test_json_contracts_reject_priors_without_required_params(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [{"amplitude": {"type": "uniform", "min": 0}}]
    field_path = "%s[0].amplitude.max" % field

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected prior_item" % field_path,
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [field_path],
        "expected_type": "prior_item",
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(prior_field_schema_cases()))
def test_json_contracts_reject_invalid_prior_numeric_params(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [{"amplitude": {"type": "normal", "mean": 1, "sigma": "not-a-number"}}]
    field_path = "%s[0].amplitude.sigma" % field

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected float" % field_path,
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [field_path],
        "expected_type": "float",
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(sampling_params_field_schema_cases()))
def test_json_contracts_reject_invalid_sampling_param_values(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = {
        "nwalkers": 250,
        "niter": "not-an-integer",
        "burnin": 50,
        "threads": 1,
        "nsamples": 500,
    }
    field_path = "%s.niter" % field

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected integer" % field_path,
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [field_path],
        "expected_type": "integer",
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(server_config_field_schema_cases()))
def test_json_contracts_reject_invalid_server_config_boolean_values(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field]["IS_LOCAL_SERVER"] = "false"
    field_path = "%s.IS_LOCAL_SERVER" % field

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected boolean" % field_path,
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [field_path],
        "expected_type": "boolean",
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(server_config_field_schema_cases()))
def test_json_contracts_reject_invalid_server_config_numeric_values(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field]["MAX_PLOT_POINTS"] = "not-an-integer"
    field_path = "%s.MAX_PLOT_POINTS" % field

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected integer" % field_path,
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [field_path],
        "expected_type": "integer",
    }


@pytest.mark.parametrize("endpoint, field, expected_schema", list(server_config_field_schema_cases()))
def test_json_contracts_reject_invalid_server_config_string_values(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field]["TIME_COLUMN"] = ""
    field_path = "%s.TIME_COLUMN" % field

    response = client.post("/" + endpoint, json=payload)
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {
        "error": "Invalid JSON field '%s': expected string" % field_path,
        "code": "invalid_json_field_schema",
        "location": "json",
        "fields": [field_path],
        "expected_type": "string",
    }


def test_request_validation_error_contracts_are_structured():
    expected_codes = {
        "expected_json_body",
        "expected_json_object",
        "invalid_json_field_schema",
        "invalid_json_field_type",
        "invalid_numeric_field",
        "missing_form_file",
        "missing_json_field",
        "missing_query_parameter",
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


def test_numeric_json_fields_belong_to_json_contracts():
    assert set(NUMERIC_JSON_FIELDS).issubset(JSON_REQUIRED_FIELDS)
    assert set(NUMERIC_JSON_FIELDS) == set(NUMERIC_PAYLOAD_FACTORIES)
    for endpoint, numeric_fields_by_type in NUMERIC_JSON_FIELDS.items():
        for numeric_fields in numeric_fields_by_type.values():
            assert set(numeric_fields).issubset(JSON_REQUIRED_FIELDS[endpoint])


def test_json_field_types_belong_to_json_contracts():
    assert set(JSON_FIELD_TYPES).issubset(JSON_REQUIRED_FIELDS)
    assert set(JSON_FIELD_TYPES) == set(JSON_FIELD_TYPE_PAYLOAD_FACTORIES)
    for endpoint, fields_by_type in JSON_FIELD_TYPES.items():
        for fields in fields_by_type.values():
            assert set(fields).issubset(declared_json_fields(endpoint))


def test_json_field_schemas_belong_to_json_contracts():
    assert set(JSON_FIELD_SCHEMAS).issubset(JSON_REQUIRED_FIELDS)
    assert set(JSON_FIELD_SCHEMAS).issubset(JSON_FIELD_TYPE_PAYLOAD_FACTORIES)
    for endpoint, fields_by_schema in JSON_FIELD_SCHEMAS.items():
        typed_fields = set()
        for fields in JSON_FIELD_TYPES[endpoint].values():
            typed_fields.update(fields)
        for fields in fields_by_schema.values():
            assert set(fields).issubset(declared_json_fields(endpoint))
            assert set(fields).issubset(typed_fields)


def test_success_response_contracts_belong_to_declared_endpoints():
    declared_endpoints = declared_contract_endpoints()

    for endpoint, contract in SUCCESS_RESPONSE_CONTRACTS.items():
        assert endpoint in declared_endpoints
        assert isinstance(contract["kind"], str)
        assert contract["kind"]
        if "series" in contract:
            assert contract["series"]
            if "scalar_series" in contract:
                assert set(contract["scalar_series"]).issubset(contract["series"])
            if "numeric_series" in contract:
                assert set(contract["numeric_series"]).issubset(contract["series"])
            if "numeric_matrix_series" in contract:
                assert set(contract["numeric_matrix_series"]).issubset(contract["series"])
            if "numeric_value_object_series" in contract:
                assert set(contract["numeric_value_object_series"]).issubset(contract["series"])
            if "parameter_error_object_series" in contract:
                assert set(contract["parameter_error_object_series"]).issubset(contract["series"])
            if "string_series" in contract:
                assert set(contract["string_series"]).issubset(contract["series"])
        if "required_top_level" in contract:
            assert contract["required_top_level"]
        if "contains" in contract:
            assert contract["contains"]
        if contract["kind"] == "fit-result":
            assert contract["series"] == ("parameters", "statistics")
            assert set(contract.get("numeric_parameter_fields", ())).issubset(
                contract.get("parameter_fields", ())
            )
            assert set(contract.get("string_parameter_fields", ())).issubset(
                contract.get("parameter_fields", ())
            )
            assert contract.get("statistics_fields")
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
