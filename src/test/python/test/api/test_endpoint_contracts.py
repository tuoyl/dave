import os
import re
from io import BytesIO

import pytest
from flask import Flask, request

from config import CONFIG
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
from test.api.contract_assertions import (
    assert_error_response_contract,
    SUPPORTED_SUCCESS_RESPONSE_KINDS,
)
from utils.endpoint_contracts import (
    declared_contract_endpoints,
    ENDPOINT_HTTP_METHODS,
    ENDPOINT_ERROR_CONTRACTS,
    ENGINE_ERROR_CONTRACTS,
    FORM_REQUIRED_FIELDS,
    JSON_CROSS_FIELD_SCHEMAS,
    JSON_FIELD_SCHEMAS,
    JSON_FIELD_TYPES,
    JSON_REQUIRED_FIELDS,
    NO_REQUEST_FIELD_ENDPOINTS,
    NO_REQUEST_PAYLOAD_KINDS,
    NUMERIC_JSON_FIELDS,
    OPTIONAL_JSON_FIELDS,
    QUERY_REQUIRED_FIELDS,
    REQUEST_VALIDATION_ERROR_CONTRACTS,
    SUCCESS_RESPONSE_CONTRACTS,
)
from utils.request_validation import (
    RequestValidationError,
    ROUTE_PARAM_LIMITS,
    SAMPLING_PARAM_LIMITS,
    optional_json_value,
    parse_bounded_positive_float,
    parse_bounded_positive_int,
    parse_float,
    parse_int,
    parse_positive_float,
    parse_positive_int,
    require_form_files,
    require_json_cross_field_schemas,
    require_json_field_types,
    require_json_field_schemas,
    require_json_keys,
    require_json_null,
    require_query_args,
)


REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../../.."))
TEST_SERVER_PY = os.path.join(REPO_ROOT, "src", "test", "python", "test", "api", "test_server.py")
REQUEST_VALIDATION_APP = Flask("request-validation-tests")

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


SERVER_REQUEST_VALIDATION_TESTS = (
    "test_get_dataset_schema_requires_filename_query_parameter",
    "test_get_plot_data_requires_json_body",
    "test_get_plot_data_requires_json_object_body",
    "test_get_plot_data_reports_missing_json_fields",
    "test_get_lightcurve_reports_invalid_numeric_field",
)


def get_test_server_function_body(function_name):
    with open(TEST_SERVER_PY) as test_server_file:
        source = test_server_file.read()

    match = re.search(
        r"^def %s\(\):\n(?P<body>.*?)(?=^def test_|\Z)" % re.escape(function_name),
        source,
        re.MULTILINE | re.DOTALL,
    )
    assert match, "missing test_server function: %s" % function_name
    return match.group("body")


def numeric_json_field_cases():
    for endpoint, numeric_fields_by_type in sorted(NUMERIC_JSON_FIELDS.items()):
        for expected_type, fields in sorted(numeric_fields_by_type.items()):
            for field in fields:
                yield endpoint, field, expected_type


def positive_route_integer_cases():
    for endpoint in ("get_fit_lomb_scargle_result", "get_lomb_scargle_results"):
        for field in ("nyquist_factor", "samples_per_peak"):
            yield endpoint, field
    for field in ("oversampling", "nharm", "nbin"):
        yield "get_pulse_search", field
    for field in ("nph", "nt"):
        yield "get_phaseogram", field
    for endpoint in (
        "get_covariance_spectrum",
        "get_phase_lag_spectrum",
        "get_rms_spectrum",
        "get_rms_vs_countrate",
    ):
        yield endpoint, "n_bands"
    yield "get_bootstrap_results", "n_iter"


def positive_route_float_cases():
    yield "get_pulse_search", "segment_size"


def bounded_positive_route_float_cases():
    yield "get_pulse_search", "segment_size", ROUTE_PARAM_LIMITS["pulse_search_segment_size"]


def bounded_positive_route_integer_cases():
    for endpoint in ("get_fit_lomb_scargle_result", "get_lomb_scargle_results"):
        for field in ("nyquist_factor", "samples_per_peak"):
            yield endpoint, field, ROUTE_PARAM_LIMITS["lomb_scargle_control"]
    yield "get_phaseogram", "nph", ROUTE_PARAM_LIMITS["phaseogram_nph"]
    yield "get_phaseogram", "nt", ROUTE_PARAM_LIMITS["phaseogram_nt"]
    for endpoint in (
        "get_covariance_spectrum",
        "get_phase_lag_spectrum",
        "get_rms_spectrum",
        "get_rms_vs_countrate",
    ):
        yield endpoint, "n_bands", CONFIG.MAX_PLOT_POINTS
    yield "get_bootstrap_results", "n_iter", ROUTE_PARAM_LIMITS["bootstrap_n_iter"]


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


def error_contract_groups():
    return (
        REQUEST_VALIDATION_ERROR_CONTRACTS,
        ENDPOINT_ERROR_CONTRACTS,
        ENGINE_ERROR_CONTRACTS,
    )


def series_shape_groups(contract):
    return (
        set(contract.get("scalar_series", ())),
        set(contract.get("numeric_series", ())),
        set(contract.get("numeric_matrix_series", ())),
        set(contract.get("numeric_value_object_series", ())),
        set(contract.get("parameter_error_object_series", ())),
        set(contract.get("string_series", ())),
    )


SUCCESS_RESPONSE_NAME_FIELDS = (
    "series",
    "scalar_series",
    "numeric_series",
    "numeric_matrix_series",
    "rectangular_numeric_matrix_series",
    "numeric_value_object_series",
    "parameter_error_object_series",
    "string_series",
    "parameter_fields",
    "integer_parameter_fields",
    "numeric_parameter_fields",
    "string_parameter_fields",
    "boolean_parameter_fields",
    "statistics_fields",
    "optional_statistics_fields",
    "required_top_level",
)


def current_api_success_test_endpoints():
    test_server_path = os.path.join(os.path.dirname(__file__), "test_server.py")
    with open(test_server_path) as test_server_file:
        test_server_source = test_server_file.read()

    return set(re.findall(
        r'assert_success_response_contract\(\s*["\']([^"\']+)["\']',
        test_server_source,
    ))


SUCCESS_RESPONSE_ALLOWED_KEYS_BY_KIND = {
    "bulk-analysis-result": {"kind"},
    "cache-key-string": {"kind"},
    "empty-text": {"kind"},
    "energy-channel-map": {"kind"},
    "filename-list": {"kind"},
    "fit-result": {
        "boolean_parameter_fields",
        "integer_parameter_fields",
        "kind",
        "numeric_parameter_fields",
        "optional_statistics_fields",
        "parameter_fields",
        "series",
        "statistics_fields",
        "string_parameter_fields",
    },
    "hdu-column-schema": {"kind", "required_top_level"},
    "hdu-header-map": {"kind", "required_top_level"},
    "plain-text": {"contains", "kind"},
    "series-list": {
        "kind",
        "matrix_dimensions",
        "matrix_row_dimensions",
        "matrix_row_counts",
        "numeric_matrix_series",
        "numeric_series",
        "numeric_value_object_dimensions",
        "numeric_value_object_series",
        "parameter_error_object_series",
        "rectangular_numeric_matrix_series",
        "scalar_series",
        "series",
        "series_length_relations",
        "strictly_increasing_series",
        "string_series",
    },
    "sse-stream": {"initial_comment", "kind"},
}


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
        if expected_schema in {
            "numeric_list",
            "non_empty_numeric_list",
            "strictly_increasing_numeric_list",
        }:
            yield endpoint, field, expected_schema


def strictly_increasing_numeric_list_field_schema_cases():
    for endpoint, field, expected_schema in json_field_schema_cases():
        if expected_schema == "strictly_increasing_numeric_list":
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
        if expected_schema in {"model_list", "non_empty_model_list"}:
            yield endpoint, field, expected_schema


def non_empty_model_field_schema_cases():
    for endpoint, field, expected_schema in json_field_schema_cases():
        if expected_schema == "non_empty_model_list":
            yield endpoint, field, expected_schema


def prior_field_schema_cases():
    for endpoint, field, expected_schema in json_field_schema_cases():
        if expected_schema == "prior_list":
            yield endpoint, field, expected_schema


def model_prior_alignment_cases():
    for endpoint, schemas in JSON_CROSS_FIELD_SCHEMAS.items():
        if "model_prior_alignment" in schemas:
            yield endpoint


def sampling_params_field_schema_cases():
    for endpoint, field, expected_schema in json_field_schema_cases():
        if expected_schema == "sampling_params":
            yield endpoint, field, expected_schema


def sampling_param_limit_cases():
    for endpoint, field, expected_schema in sampling_params_field_schema_cases():
        for param_name, max_value in SAMPLING_PARAM_LIMITS.items():
            yield endpoint, field, param_name, max_value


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


def non_empty_string_field_schema_cases():
    for endpoint, field, expected_schema in json_field_schema_cases():
        if expected_schema == "non_empty_string":
            yield endpoint, field, expected_schema


def non_empty_numeric_list_field_schema_cases():
    for endpoint, field, expected_schema in json_field_schema_cases():
        if expected_schema in {"non_empty_numeric_list", "strictly_increasing_numeric_list"}:
            yield endpoint, field, expected_schema


def string_list_field_schema_cases():
    for endpoint, field, expected_schema in json_field_schema_cases():
        if expected_schema == "string_list":
            yield endpoint, field, expected_schema


SUPPORTED_INVALID_SCHEMA_FIXTURES = {
    "axis_list",
    "axis_pair",
    "filter_list",
    "lightcurve_stat_options",
    "lightcurve_variance_options",
    "lomb_scargle_norm",
    "model_list",
    "non_empty_model_list",
    "non_empty_numeric_list",
    "non_empty_string",
    "numeric_list",
    "numeric_pair",
    "numeric_triple",
    "pds_norm",
    "pds_type",
    "plot_config_list",
    "plot_style",
    "prior_list",
    "pulse_search_mode",
    "rms_norm",
    "sampling_params",
    "server_config",
    "strictly_increasing_numeric_list",
    "string_list",
}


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
    if expected_schema == "non_empty_model_list":
        return [], field, expected_schema
    if expected_schema == "non_empty_string":
        return "", field, expected_schema
    if expected_schema in {"non_empty_numeric_list", "strictly_increasing_numeric_list"}:
        return [], field, expected_schema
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


def assert_request_validation_error(
        response,
        error_code,
        expected_error,
        expected_fields=None,
        expected_type=None):
    assert_error_response_contract(
        error_code,
        response.status_code,
        response.get_json(),
        expected_error=expected_error,
        expected_fields=expected_fields or [],
        expected_type=expected_type,
    )


def assert_invalid_json_schema(response, field_path, expected_type):
    assert_request_validation_error(
        response,
        "invalid_json_field_schema",
        "Invalid JSON field '%s': expected %s" % (field_path, expected_type),
        expected_fields=[field_path],
        expected_type=expected_type,
    )


def assert_parse_error(error, field_name, expected_type):
    assert error.to_payload() == {
        "error": "Invalid numeric field '%s': expected %s" % (field_name, expected_type),
        "code": "invalid_numeric_field",
        "location": "json",
        "fields": [field_name],
        "expected_type": expected_type,
    }


def assert_validation_payload(
        error,
        error_code,
        message,
        location,
        fields=None,
        expected_type=None):
    payload = {
        "error": message,
        "code": error_code,
        "location": location,
        "fields": fields or [],
    }
    if expected_type is not None:
        payload["expected_type"] = expected_type

    assert error.to_payload() == payload


def test_numeric_parse_helpers_convert_frontend_string_values_once():
    assert parse_float("1.5", "dt") == 1.5
    assert parse_int("7", "nph") == 7
    assert parse_positive_float("2.5", "segment_size") == 2.5
    assert parse_positive_int("3", "niter") == 3
    assert parse_bounded_positive_float("4.5", "segment_size", 5.0) == 4.5
    assert parse_bounded_positive_int("4", "nph", 5) == 4


@pytest.mark.parametrize(
    "parser, value, field_name, expected_type",
    (
        (parse_float, True, "dt", "float"),
        (parse_int, True, "nph", "integer"),
        (parse_positive_float, 0, "segment_size", "positive_float"),
        (parse_positive_int, -1, "niter", "positive_integer"),
        (
            lambda value, field_name: parse_bounded_positive_float(value, field_name, 10.0),
            11.0,
            "segment_size",
            "positive_float_range",
        ),
        (
            lambda value, field_name: parse_bounded_positive_int(value, field_name, 10),
            11,
            "nph",
            "positive_integer_range",
        ),
    ),
)
def test_numeric_parse_helpers_raise_structured_request_validation_errors(
        parser, value, field_name, expected_type):
    with pytest.raises(RequestValidationError) as exc_info:
        parser(value, field_name)

    assert_parse_error(exc_info.value, field_name, expected_type)


def test_require_query_args_returns_args_when_fields_are_present():
    with REQUEST_VALIDATION_APP.test_request_context("/dataset?filename=events.fits"):
        args = require_query_args(request, "filename")

    assert args["filename"] == "events.fits"


def test_require_query_args_reports_missing_fields():
    with REQUEST_VALIDATION_APP.test_request_context("/dataset"):
        with pytest.raises(RequestValidationError) as exc_info:
            require_query_args(request, "filename", "hdu")

    assert_validation_payload(
        exc_info.value,
        "missing_query_parameter",
        "Missing query parameter(s): filename, hdu",
        "query",
        ["filename", "hdu"],
    )


def test_require_form_files_returns_files_when_fields_are_present():
    data = {"file": (BytesIO(b"event data"), "events.fits")}
    with REQUEST_VALIDATION_APP.test_request_context(
            "/upload",
            method="POST",
            data=data,
            content_type="multipart/form-data"):
        files = require_form_files(request, "file")

    assert files.getlist("file")[0].filename == "events.fits"


def test_require_form_files_reports_missing_fields():
    with REQUEST_VALIDATION_APP.test_request_context(
            "/upload",
            method="POST",
            data={},
            content_type="multipart/form-data"):
        with pytest.raises(RequestValidationError) as exc_info:
            require_form_files(request, "file")

    assert_validation_payload(
        exc_info.value,
        "missing_form_file",
        "Missing form file field(s): file",
        "form",
        ["file"],
    )


def test_require_json_keys_returns_payload_when_fields_are_present():
    with REQUEST_VALIDATION_APP.test_request_context(
            "/plot",
            method="POST",
            json={"filename": "events.fits", "axis": []}):
        payload = require_json_keys(request, "filename")

    assert payload == {"filename": "events.fits", "axis": []}


def test_require_json_keys_reports_missing_json_body():
    with REQUEST_VALIDATION_APP.test_request_context("/plot", method="POST"):
        with pytest.raises(RequestValidationError) as exc_info:
            require_json_keys(request, "filename")

    assert_validation_payload(
        exc_info.value,
        "expected_json_body",
        "Expected JSON request body",
        "body",
    )


def test_require_json_keys_reports_non_object_json_body():
    with REQUEST_VALIDATION_APP.test_request_context("/plot", method="POST", json=[]):
        with pytest.raises(RequestValidationError) as exc_info:
            require_json_keys(request, "filename")

    assert_validation_payload(
        exc_info.value,
        "expected_json_object",
        "Expected JSON object request body",
        "body",
    )


def test_require_json_keys_reports_missing_fields():
    with REQUEST_VALIDATION_APP.test_request_context(
            "/plot",
            method="POST",
            json={"filename": "events.fits"}):
        with pytest.raises(RequestValidationError) as exc_info:
            require_json_keys(request, "filename", "axes")

    assert_validation_payload(
        exc_info.value,
        "missing_json_field",
        "Missing JSON field(s): axes",
        "json",
        ["axes"],
    )


def test_require_json_null_accepts_legacy_empty_body():
    with REQUEST_VALIDATION_APP.test_request_context("/clear_cache", method="POST"):
        payload = require_json_null(request)

    assert payload is None


def test_require_json_null_accepts_frontend_json_null_body():
    with REQUEST_VALIDATION_APP.test_request_context(
            "/clear_cache",
            method="POST",
            data="null",
            content_type="application/json"):
        payload = require_json_null(request)

    assert payload is None


def test_require_json_null_rejects_json_objects():
    with REQUEST_VALIDATION_APP.test_request_context(
            "/clear_cache",
            method="POST",
            json={}):
        with pytest.raises(RequestValidationError) as exc_info:
            require_json_null(request)

    assert_validation_payload(
        exc_info.value,
        "expected_json_null",
        "Expected JSON null request body",
        "body",
    )


def test_require_json_null_rejects_invalid_non_empty_bodies():
    with REQUEST_VALIDATION_APP.test_request_context(
            "/clear_cache",
            method="POST",
            data="not-json",
            content_type="text/plain"):
        with pytest.raises(RequestValidationError) as exc_info:
            require_json_null(request)

    assert_validation_payload(
        exc_info.value,
        "expected_json_null",
        "Expected JSON null request body",
        "body",
    )


def test_optional_json_value_returns_present_values_without_copying():
    value = {"niter": 100}
    payload = {"sampling_params": value}

    assert optional_json_value(payload, "sampling_params") is value


def test_optional_json_value_returns_default_for_missing_fields():
    payload = {"models": []}

    assert optional_json_value(payload, "priors") is None
    assert optional_json_value(payload, "priors", []) == []


def test_require_json_field_types_returns_payload_when_types_match():
    payload = {"axis": [], "settings": {}, "filename": "events.fits"}

    validated = require_json_field_types(
        payload,
        {
            "list": ("axis",),
            "object": ("settings",),
            "string": ("filename",),
        },
    )

    assert validated is payload


def test_require_json_field_types_reports_invalid_type():
    with pytest.raises(RequestValidationError) as exc_info:
        require_json_field_types({"axis": {}}, {"list": ("axis",)})

    assert_validation_payload(
        exc_info.value,
        "invalid_json_field_type",
        "Invalid JSON field 'axis': expected list",
        "json",
        ["axis"],
        "list",
    )


def test_require_json_field_types_reports_unknown_type_names():
    with pytest.raises(ValueError) as exc_info:
        require_json_field_types({"axis": []}, {"not_a_type": ("axis",)})

    assert str(exc_info.value) == "Unknown JSON field type: not_a_type"


def test_require_json_field_schemas_reports_unknown_schema_names():
    with pytest.raises(ValueError) as exc_info:
        require_json_field_schemas({"axis": []}, {"not_a_schema": ("axis",)})

    assert str(exc_info.value) == "Unknown json field schema: not_a_schema"


def test_require_json_cross_field_schemas_reports_unknown_schema_names():
    with pytest.raises(ValueError) as exc_info:
        require_json_cross_field_schemas({}, ("not_a_cross_schema",))

    assert str(exc_info.value) == (
        "Unknown json cross-field schema: not_a_cross_schema"
    )


@pytest.mark.parametrize("endpoint, required_fields", sorted(QUERY_REQUIRED_FIELDS.items()))
def test_query_contracts_reject_missing_required_fields(endpoint, required_fields):
    client = get_test_client()

    response = client.get("/" + endpoint)

    assert_request_validation_error(
        response,
        "missing_query_parameter",
        "Missing query parameter(s): %s" % ", ".join(required_fields),
        expected_fields=required_fields,
    )


@pytest.mark.parametrize("endpoint, required_fields", sorted(JSON_REQUIRED_FIELDS.items()))
def test_json_contracts_reject_missing_body(endpoint, required_fields):
    client = get_test_client()

    response = client.post("/" + endpoint)

    assert_request_validation_error(response, "expected_json_body", "Expected JSON request body")


@pytest.mark.parametrize("endpoint, required_fields", sorted(JSON_REQUIRED_FIELDS.items()))
def test_json_contracts_reject_non_object_body(endpoint, required_fields):
    client = get_test_client()

    response = client.post("/" + endpoint, json=[])

    assert_request_validation_error(
        response,
        "expected_json_object",
        "Expected JSON object request body",
    )


@pytest.mark.parametrize("endpoint, required_fields", sorted(JSON_REQUIRED_FIELDS.items()))
def test_json_contracts_reject_missing_required_fields(endpoint, required_fields):
    client = get_test_client()

    response = client.post("/" + endpoint, json={})

    assert_request_validation_error(
        response,
        "missing_json_field",
        "Missing JSON field(s): %s" % ", ".join(required_fields),
        expected_fields=required_fields,
    )


@pytest.mark.parametrize("endpoint, required_fields", sorted(FORM_REQUIRED_FIELDS.items()))
def test_form_contracts_reject_missing_required_files(endpoint, required_fields):
    client = get_test_client()

    response = client.post("/" + endpoint, data={}, content_type="multipart/form-data")

    assert_request_validation_error(
        response,
        "missing_form_file",
        "Missing form file field(s): %s" % ", ".join(required_fields),
        expected_fields=required_fields,
    )


@pytest.mark.parametrize("endpoint, field, expected_type", list(numeric_json_field_cases()))
def test_json_contracts_reject_invalid_numeric_fields(endpoint, field, expected_type):
    client = get_test_client()
    payload = NUMERIC_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = "not-a-number"

    response = client.post("/" + endpoint, json=payload)

    assert_request_validation_error(
        response,
        "invalid_numeric_field",
        "Invalid numeric field '%s': expected %s" % (field, expected_type),
        expected_fields=[field],
        expected_type=expected_type,
    )


@pytest.mark.parametrize("endpoint, field, expected_type", list(numeric_json_field_cases()))
def test_json_contracts_reject_boolean_numeric_fields(endpoint, field, expected_type):
    client = get_test_client()
    payload = NUMERIC_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = True

    response = client.post("/" + endpoint, json=payload)

    assert_request_validation_error(
        response,
        "invalid_numeric_field",
        "Invalid numeric field '%s': expected %s" % (field, expected_type),
        expected_fields=[field],
        expected_type=expected_type,
    )


@pytest.mark.parametrize("endpoint, field", list(positive_route_integer_cases()))
def test_route_contracts_reject_zero_positive_integer_controls(endpoint, field):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = 0

    response = client.post("/" + endpoint, json=payload)

    assert_request_validation_error(
        response,
        "invalid_numeric_field",
        "Invalid numeric field '%s': expected positive_integer" % field,
        expected_fields=[field],
        expected_type="positive_integer",
    )


@pytest.mark.parametrize("endpoint, field", list(positive_route_integer_cases()))
def test_route_contracts_reject_negative_positive_integer_controls(endpoint, field):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = -1

    response = client.post("/" + endpoint, json=payload)

    assert_request_validation_error(
        response,
        "invalid_numeric_field",
        "Invalid numeric field '%s': expected positive_integer" % field,
        expected_fields=[field],
        expected_type="positive_integer",
    )


@pytest.mark.parametrize("endpoint, field", list(positive_route_float_cases()))
def test_route_contracts_reject_zero_positive_float_controls(endpoint, field):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = 0

    response = client.post("/" + endpoint, json=payload)

    assert_request_validation_error(
        response,
        "invalid_numeric_field",
        "Invalid numeric field '%s': expected positive_float" % field,
        expected_fields=[field],
        expected_type="positive_float",
    )


@pytest.mark.parametrize("endpoint, field", list(positive_route_float_cases()))
def test_route_contracts_reject_negative_positive_float_controls(endpoint, field):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = -1

    response = client.post("/" + endpoint, json=payload)

    assert_request_validation_error(
        response,
        "invalid_numeric_field",
        "Invalid numeric field '%s': expected positive_float" % field,
        expected_fields=[field],
        expected_type="positive_float",
    )


@pytest.mark.parametrize("endpoint, field, max_value", list(bounded_positive_route_float_cases()))
def test_route_contracts_reject_over_max_positive_float_controls(endpoint, field, max_value):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = max_value + 1

    response = client.post("/" + endpoint, json=payload)

    assert_request_validation_error(
        response,
        "invalid_numeric_field",
        "Invalid numeric field '%s': expected positive_float_range" % field,
        expected_fields=[field],
        expected_type="positive_float_range",
    )


@pytest.mark.parametrize("endpoint, field, max_value", list(bounded_positive_route_integer_cases()))
def test_route_contracts_reject_over_max_positive_integer_controls(endpoint, field, max_value):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = max_value + 1

    response = client.post("/" + endpoint, json=payload)

    assert_request_validation_error(
        response,
        "invalid_numeric_field",
        "Invalid numeric field '%s': expected positive_integer_range" % field,
        expected_fields=[field],
        expected_type="positive_integer_range",
    )


@pytest.mark.parametrize("endpoint, field, expected_type", list(json_field_type_cases()))
def test_json_contracts_reject_invalid_field_types(endpoint, field, expected_type):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [] if expected_type == "object" else {}

    response = client.post("/" + endpoint, json=payload)

    assert_request_validation_error(
        response,
        "invalid_json_field_type",
        "Invalid JSON field '%s': expected %s" % (field, expected_type),
        expected_fields=[field],
        expected_type=expected_type,
    )


@pytest.mark.parametrize("endpoint, field, expected_schema", list(json_field_schema_cases()))
def test_json_contracts_reject_invalid_field_schemas(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    invalid_value, expected_field, expected_type = invalid_schema_value(field, expected_schema)
    payload[field] = invalid_value

    response = client.post("/" + endpoint, json=payload)

    assert_request_validation_error(
        response,
        "invalid_json_field_schema",
        "Invalid JSON field '%s': expected %s" % (expected_field, expected_type),
        expected_fields=[expected_field],
        expected_type=expected_type,
    )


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

    assert_invalid_json_schema(response, field_path, "axis_item")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(axis_field_schema_cases()))
def test_json_contracts_reject_blank_axis_string_items(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [
        {"table": "   ", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]
    field_path = "%s[0].table" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "string")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(numeric_pair_field_schema_cases()))
def test_json_contracts_reject_invalid_numeric_pair_items(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [0, "not-a-number"]
    field_path = "%s[1]" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "float")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(numeric_pair_field_schema_cases()))
def test_json_contracts_reject_boolean_numeric_pair_items(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [0, True]
    field_path = "%s[1]" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "float")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(numeric_triple_field_schema_cases()))
def test_json_contracts_reject_invalid_numeric_triple_items(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [0, 1, "not-a-number"]
    field_path = "%s[2]" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "float")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(numeric_triple_field_schema_cases()))
def test_json_contracts_reject_boolean_numeric_triple_items(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [0, 1, True]
    field_path = "%s[2]" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "float")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(numeric_list_field_schema_cases()))
def test_json_contracts_reject_invalid_numeric_list_items(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [0, "not-a-number"]
    field_path = "%s[1]" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "float")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(numeric_list_field_schema_cases()))
def test_json_contracts_reject_boolean_numeric_list_items(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [0, True]
    field_path = "%s[1]" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "float")


@pytest.mark.parametrize(
    "endpoint, field, expected_schema",
    list(strictly_increasing_numeric_list_field_schema_cases()),
)
def test_json_contracts_reject_non_increasing_numeric_list_items(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [0.0, 1.0, 1.0]
    field_path = "%s[2]" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "strictly_increasing_numeric_list")


@pytest.mark.parametrize(
    "endpoint, field, expected_schema",
    list(non_empty_numeric_list_field_schema_cases()),
)
def test_json_contracts_reject_empty_non_empty_numeric_lists(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = []

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field, expected_schema)


@pytest.mark.parametrize("endpoint, field, expected_schema", list(enum_field_schema_cases()))
def test_json_contracts_reject_invalid_enum_values(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    invalid_value, expected_field, expected_type = invalid_schema_value(field, expected_schema)
    payload[field] = invalid_value

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, expected_field, expected_type)


@pytest.mark.parametrize("endpoint, field, expected_schema", list(non_empty_string_field_schema_cases()))
def test_json_contracts_reject_blank_non_empty_strings(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = "   "

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field, "non_empty_string")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(string_list_field_schema_cases()))
def test_json_contracts_reject_blank_string_list_items(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = ["valid-path", "   "]
    field_path = "%s[1]" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "string")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(filter_field_schema_cases()))
def test_json_contracts_reject_filter_items_without_required_keys(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [
        {"table": "EVENTS", "column": "TIME", "from": 0},
    ]
    field_path = "%s[0].to" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "filter_item")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(filter_field_schema_cases()))
def test_json_contracts_reject_blank_filter_string_items(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [
        {"table": "EVENTS", "column": "   ", "from": 0, "to": 1},
    ]
    field_path = "%s[0].column" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "string")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(filter_field_schema_cases()))
def test_json_contracts_reject_blank_optional_filter_string_items(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [
        {"table": "EVENTS", "column": "TIME", "from": 0, "to": 1, "source": "   "},
    ]
    field_path = "%s[0].source" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "string")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(filter_field_schema_cases()))
def test_json_contracts_reject_invalid_filter_numeric_items(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [
        {"table": "EVENTS", "column": "TIME", "from": 0, "to": "not-a-number"},
    ]
    field_path = "%s[0].to" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "float")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(filter_field_schema_cases()))
def test_json_contracts_reject_inverted_filter_ranges(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [
        {"table": "EVENTS", "column": "TIME", "from": 2, "to": 1},
    ]
    field_path = "%s[0].to" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "filter_range")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(lightcurve_stat_options_field_schema_cases()))
def test_json_contracts_reject_lightcurve_stat_options_without_active_params(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = {"niter": 10, "lam": 1000}
    field_path = "%s.p" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "option_item")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(lightcurve_stat_options_field_schema_cases()))
def test_json_contracts_reject_invalid_lightcurve_stat_option_values(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = {"niter": "not-an-integer"}
    field_path = "%s.niter" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "integer")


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

    assert_invalid_json_schema(response, field_path, "integer")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(plot_config_field_schema_cases()))
def test_json_contracts_reject_empty_plot_config_lists(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = []

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field, "plot_config_list")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(plot_config_field_schema_cases()))
def test_json_contracts_reject_plot_configs_without_required_keys(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [
        {"id": "bulk_lc", "class": "LcPlot", "filters": []},
    ]
    field_path = "%s[0].dt" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "plot_config")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(plot_config_field_schema_cases()))
def test_json_contracts_reject_blank_plot_config_strings(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [
        {"id": "   ", "class": "LcPlot", "dt": 16, "filters": [], "styles": {"title": "Bulk"}},
    ]
    field_path = "%s[0].id" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "string")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(plot_config_field_schema_cases()))
def test_json_contracts_reject_unsupported_plot_config_classes(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [
        {"id": "bulk_pds", "class": "PDSPlot", "dt": 16, "filters": [], "styles": {"title": "Bulk"}},
    ]
    field_path = "%s[0].class" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "plot_config_class")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(plot_config_field_schema_cases()))
def test_json_contracts_reject_invalid_plot_config_numeric_fields(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [
        {"id": "bulk_lc", "class": "LcPlot", "dt": "not-a-number", "filters": [], "styles": {"title": "Bulk"}},
    ]
    field_path = "%s[0].dt" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "float")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(plot_config_field_schema_cases()))
def test_json_contracts_reject_invalid_plot_config_filters(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [
        {"id": "bulk_lc", "class": "LcPlot", "dt": 16, "filters": [None], "styles": {"title": "Bulk"}},
    ]
    field_path = "%s[0].filters[0]" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "object")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(plot_config_field_schema_cases()))
def test_json_contracts_reject_invalid_plot_config_style_type(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [
        {"id": "bulk_lc", "class": "LcPlot", "dt": 16, "filters": [], "styles": None},
    ]
    field_path = "%s[0].styles" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "object")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(plot_config_field_schema_cases()))
def test_json_contracts_reject_plot_config_styles_without_title(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [
        {"id": "bulk_lc", "class": "LcPlot", "dt": 16, "filters": [], "styles": {}},
    ]
    field_path = "%s[0].styles.title" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "plot_config_style")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(plot_config_field_schema_cases()))
def test_json_contracts_reject_blank_plot_config_style_titles(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [
        {"id": "bulk_lc", "class": "LcPlot", "dt": 16, "filters": [], "styles": {"title": "   "}},
    ]
    field_path = "%s[0].styles.title" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "string")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(plot_style_field_schema_cases()))
def test_json_contracts_reject_invalid_plot_style_types(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = {"type": None, "labels": ["TIME", "PI"]}
    field_path = "%s.type" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "string")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(plot_style_field_schema_cases()))
def test_json_contracts_reject_blank_plot_style_types(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = {"type": "   ", "labels": ["TIME", "PI"]}
    field_path = "%s.type" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "string")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(plot_style_field_schema_cases()))
def test_json_contracts_reject_unknown_plot_style_types(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = {"type": "surface", "labels": ["TIME", "PI", "POWER"]}
    field_path = "%s.type" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "plot_style_type")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(plot_style_field_schema_cases()))
def test_json_contracts_reject_missing_plot_style_labels(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = {"type": "scatter"}
    field_path = "%s.labels" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "style_item")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(plot_style_field_schema_cases()))
def test_json_contracts_reject_invalid_plot_style_labels_type(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = {"type": "scatter", "labels": "TIME"}
    field_path = "%s.labels" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "list")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(plot_style_field_schema_cases()))
def test_json_contracts_reject_short_plot_style_labels(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = {"type": "scatter", "labels": ["TIME"]}
    field_path = "%s.labels" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "plot_style_labels")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(plot_style_field_schema_cases()))
def test_json_contracts_reject_blank_plot_style_labels(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = {"type": "scatter", "labels": ["TIME", "   "]}
    field_path = "%s.labels[1]" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "string")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(plot_style_field_schema_cases()))
def test_json_contracts_reject_missing_plot_style_z_label(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = {"type": "3d", "labels": ["TIME", "PI"]}
    field_path = "%s.labels" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "plot_style_labels")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(model_field_schema_cases()))
def test_json_contracts_reject_unknown_model_types(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [{"type": "Unsupported", "amplitude": 1.0}]
    field_path = "%s[0].type" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "model_type")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(model_field_schema_cases()))
def test_json_contracts_reject_blank_model_types(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [{"type": "   ", "amplitude": 1.0}]
    field_path = "%s[0].type" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "string")


@pytest.mark.parametrize(
    "endpoint, field, expected_schema",
    list(non_empty_model_field_schema_cases()),
)
def test_json_contracts_reject_empty_non_empty_model_lists(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = []

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field, expected_schema)


@pytest.mark.parametrize("endpoint, field, expected_schema", list(model_field_schema_cases()))
def test_json_contracts_reject_models_without_required_params(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [{"type": "Gaussian", "amplitude": 1.0, "mean": 0.0}]
    field_path = "%s[0].stddev" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "model_item")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(model_field_schema_cases()))
def test_json_contracts_reject_invalid_model_numeric_params(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [{"type": "Const", "amplitude": "not-a-number"}]
    field_path = "%s[0].amplitude" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "float")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(model_field_schema_cases()))
def test_json_contracts_reject_invalid_fixed_model_params(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [{"type": "Const", "amplitude": 1.0, "fixed": ["mean"]}]
    field_path = "%s[0].fixed[0]" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "model_param")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(model_field_schema_cases()))
def test_json_contracts_reject_blank_fixed_model_params(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [{"type": "Const", "amplitude": 1.0, "fixed": ["   "]}]
    field_path = "%s[0].fixed[0]" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "string")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(prior_field_schema_cases()))
def test_json_contracts_reject_unknown_prior_types(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [{"amplitude": {"type": "unsupported", "min": 0, "max": 1}}]
    field_path = "%s[0].amplitude.type" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "prior_type")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(prior_field_schema_cases()))
def test_json_contracts_reject_blank_prior_types(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [{"amplitude": {"type": "   ", "min": 0, "max": 1}}]
    field_path = "%s[0].amplitude.type" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "string")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(prior_field_schema_cases()))
def test_json_contracts_reject_empty_prior_lists(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = []

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field, "prior_list")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(prior_field_schema_cases()))
def test_json_contracts_reject_empty_prior_maps(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [{}]
    field_path = "%s[0]" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "prior_map")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(prior_field_schema_cases()))
def test_json_contracts_reject_priors_without_required_params(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [{"amplitude": {"type": "uniform", "min": 0}}]
    field_path = "%s[0].amplitude.max" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "prior_item")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(prior_field_schema_cases()))
def test_json_contracts_reject_invalid_prior_numeric_params(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [{"amplitude": {"type": "normal", "mean": 1, "sigma": "not-a-number"}}]
    field_path = "%s[0].amplitude.sigma" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "float")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(prior_field_schema_cases()))
def test_json_contracts_reject_inverted_uniform_prior_ranges(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [{"amplitude": {"type": "uniform", "min": 2, "max": 1}}]
    field_path = "%s[0].amplitude.max" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "prior_range")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(prior_field_schema_cases()))
def test_json_contracts_reject_non_positive_normal_prior_sigma(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [{"amplitude": {"type": "normal", "mean": 1, "sigma": 0}}]
    field_path = "%s[0].amplitude.sigma" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "positive_float")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(prior_field_schema_cases()))
def test_json_contracts_reject_negative_lognormal_prior_sigma(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = [{"amplitude": {"type": "lognormal", "mean": 1, "sigma": -0.1}}]
    field_path = "%s[0].amplitude.sigma" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "positive_float")


@pytest.mark.parametrize("endpoint", list(model_prior_alignment_cases()))
def test_json_contracts_reject_prior_lists_that_do_not_match_model_count(endpoint):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload["models"] = [
        {"type": "Const", "amplitude": 1.0},
        {"type": "Const", "amplitude": 2.0},
    ]
    payload["priors"] = [{"amplitude": {"type": "uniform", "min": 0, "max": 1}}]

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, "priors", "model_prior_alignment")


@pytest.mark.parametrize("endpoint", list(model_prior_alignment_cases()))
def test_json_contracts_reject_priors_for_unknown_model_parameters(endpoint):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload["models"] = [{"type": "Const", "amplitude": 1.0}]
    payload["priors"] = [{"not_a_parameter": {"type": "uniform", "min": 0, "max": 1}}]

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, "priors[0].not_a_parameter", "model_prior_alignment")


@pytest.mark.parametrize("endpoint", list(model_prior_alignment_cases()))
def test_json_contracts_reject_priors_for_fixed_model_parameters(endpoint):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload["models"] = [{"type": "Const", "amplitude": 1.0, "fixed": ["amplitude"]}]
    payload["priors"] = [{"amplitude": {"type": "uniform", "min": 0, "max": 1}}]

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, "priors[0].amplitude", "model_prior_alignment")


@pytest.mark.parametrize("endpoint", list(model_prior_alignment_cases()))
def test_json_contracts_reject_priors_that_do_not_cover_free_model_parameters(endpoint):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload["models"] = [
        {"type": "Gaussian", "amplitude": 1.0, "mean": 2.0, "stddev": 3.0},
    ]
    payload["priors"] = [
        {"amplitude": {"type": "uniform", "min": 0, "max": 1}},
    ]

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, "priors[0].mean", "model_prior_alignment")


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

    assert_invalid_json_schema(response, field_path, "integer")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(sampling_params_field_schema_cases()))
def test_json_contracts_reject_zero_sampling_param_values(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = {
        "nwalkers": 250,
        "niter": 0,
        "burnin": 50,
        "threads": 1,
        "nsamples": 500,
    }
    field_path = "%s.niter" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "positive_integer")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(sampling_params_field_schema_cases()))
def test_json_contracts_reject_negative_sampling_param_values(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = {
        "nwalkers": 250,
        "niter": 50,
        "burnin": 50,
        "threads": -1,
        "nsamples": 500,
    }
    field_path = "%s.threads" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "positive_integer")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(sampling_params_field_schema_cases()))
def test_json_contracts_reject_sampling_burnin_that_is_not_smaller_than_niter(
        endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = {
        "nwalkers": 250,
        "niter": 50,
        "burnin": 50,
        "threads": 1,
        "nsamples": 500,
    }
    field_path = "%s.burnin" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "sampling_burnin")


@pytest.mark.parametrize("endpoint, field, param_name, max_value", list(sampling_param_limit_cases()))
def test_json_contracts_reject_sampling_param_values_above_frontend_bounds(
        endpoint, field, param_name, max_value):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field] = {
        "nwalkers": 250,
        "niter": 50,
        "burnin": 25,
        "threads": 1,
        "nsamples": 500,
    }
    payload[field][param_name] = max_value + 1
    if param_name == "burnin":
        payload[field]["niter"] = max_value
    elif param_name == "niter":
        payload[field]["burnin"] = 1
    field_path = "%s.%s" % (field, param_name)

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "positive_integer_range")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(server_config_field_schema_cases()))
def test_json_contracts_reject_invalid_server_config_boolean_values(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field]["IS_LOCAL_SERVER"] = "false"
    field_path = "%s.IS_LOCAL_SERVER" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "boolean")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(server_config_field_schema_cases()))
def test_json_contracts_reject_invalid_server_config_numeric_values(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field]["MAX_PLOT_POINTS"] = "not-an-integer"
    field_path = "%s.MAX_PLOT_POINTS" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "integer")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(server_config_field_schema_cases()))
def test_json_contracts_reject_invalid_server_config_string_values(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field]["TIME_COLUMN"] = ""
    field_path = "%s.TIME_COLUMN" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "string")


@pytest.mark.parametrize("endpoint, field, expected_schema", list(server_config_field_schema_cases()))
def test_json_contracts_reject_blank_server_config_string_values(endpoint, field, expected_schema):
    client = get_test_client()
    payload = JSON_FIELD_TYPE_PAYLOAD_FACTORIES[endpoint]()
    payload[field]["TIME_COLUMN"] = "   "
    field_path = "%s.TIME_COLUMN" % field

    response = client.post("/" + endpoint, json=payload)

    assert_invalid_json_schema(response, field_path, "string")


def test_request_validation_error_contracts_are_structured():
    expected_codes = {
        "expected_json_body",
        "expected_json_null",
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


def test_request_validation_error_payload_discards_blank_contract_strings():
    error = RequestValidationError(
        "Invalid numeric field 'dt': expected float",
        "invalid_numeric_field",
        "json",
        fields=[" dt ", "   ", ""],
        expected_type=" float ",
    )

    assert error.to_payload() == {
        "error": "Invalid numeric field 'dt': expected float",
        "code": "invalid_numeric_field",
        "location": "json",
        "fields": ["dt"],
        "expected_type": "float",
    }


def test_server_request_validation_tests_use_shared_error_helper():
    offenders = []

    for function_name in SERVER_REQUEST_VALIDATION_TESTS:
        function_body = get_test_server_function_body(function_name)
        if "assert_request_validation_error(" not in function_body:
            offenders.append(function_name)

    assert offenders == []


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


def test_error_contract_codes_are_unique_across_groups():
    all_error_codes = []
    for contracts in error_contract_groups():
        all_error_codes.extend(contracts)

    assert len(all_error_codes) == len(set(all_error_codes))


def test_error_contract_codes_are_nonblank_strings():
    for contracts in error_contract_groups():
        for code in contracts:
            assert isinstance(code, str)
            assert code.strip()


def test_error_contracts_only_declare_status_and_location():
    for contracts in error_contract_groups():
        for code, contract in contracts.items():
            assert set(contract) == {"status", "location"}, code


def assert_nonblank_string_tuple(name, values):
    assert values, name
    for value in values:
        assert isinstance(value, str), name
        assert value.strip(), name


def test_request_contract_endpoint_and_field_metadata_is_nonblank():
    endpoint_field_contracts = (
        FORM_REQUIRED_FIELDS,
        QUERY_REQUIRED_FIELDS,
        JSON_REQUIRED_FIELDS,
        OPTIONAL_JSON_FIELDS,
    )
    for contracts in endpoint_field_contracts:
        for endpoint, fields in contracts.items():
            assert isinstance(endpoint, str)
            assert endpoint.strip()
            assert_nonblank_string_tuple(endpoint, fields)

    for endpoint in NO_REQUEST_FIELD_ENDPOINTS:
        assert isinstance(endpoint, str)
        assert endpoint.strip()

    for endpoint, payload_kind in NO_REQUEST_PAYLOAD_KINDS.items():
        assert isinstance(endpoint, str)
        assert endpoint.strip()
        assert payload_kind in {"json-null", "sse-none"}

    for endpoint, fields_by_type in NUMERIC_JSON_FIELDS.items():
        assert isinstance(endpoint, str)
        assert endpoint.strip()
        for expected_type, fields in fields_by_type.items():
            assert isinstance(expected_type, str)
            assert expected_type.strip()
            assert_nonblank_string_tuple("%s.%s" % (endpoint, expected_type), fields)

    for endpoint, fields_by_type in JSON_FIELD_TYPES.items():
        assert isinstance(endpoint, str)
        assert endpoint.strip()
        for expected_type, fields in fields_by_type.items():
            assert isinstance(expected_type, str)
            assert expected_type.strip()
            assert_nonblank_string_tuple("%s.%s" % (endpoint, expected_type), fields)

    for endpoint, fields_by_schema in JSON_FIELD_SCHEMAS.items():
        assert isinstance(endpoint, str)
        assert endpoint.strip()
        for expected_schema, fields in fields_by_schema.items():
            assert isinstance(expected_schema, str)
            assert expected_schema.strip()
            assert_nonblank_string_tuple("%s.%s" % (endpoint, expected_schema), fields)

    for endpoint, schemas in JSON_CROSS_FIELD_SCHEMAS.items():
        assert isinstance(endpoint, str)
        assert endpoint.strip()
        assert_nonblank_string_tuple("%s.cross_field_schemas" % endpoint, schemas)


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


def test_json_field_schema_negative_fixtures_cover_declared_schemas():
    declared_schemas = set()
    for fields_by_schema in JSON_FIELD_SCHEMAS.values():
        declared_schemas.update(fields_by_schema)

    assert declared_schemas.issubset(SUPPORTED_INVALID_SCHEMA_FIXTURES)
    for schema_name in sorted(declared_schemas):
        invalid_value, expected_field, expected_type = invalid_schema_value("field", schema_name)

        assert invalid_value is not None
        assert isinstance(expected_field, str)
        assert expected_field.strip()
        assert isinstance(expected_type, str)
        assert expected_type.strip()


def test_json_cross_field_schemas_belong_to_json_contracts():
    assert set(JSON_CROSS_FIELD_SCHEMAS).issubset(JSON_REQUIRED_FIELDS)
    assert set(JSON_CROSS_FIELD_SCHEMAS).issubset(JSON_FIELD_TYPE_PAYLOAD_FACTORIES)
    for endpoint, schemas in JSON_CROSS_FIELD_SCHEMAS.items():
        assert "models" in declared_json_fields(endpoint)
        assert "priors" in declared_json_fields(endpoint)
        assert set(schemas).issubset({"model_prior_alignment"})


def test_no_request_field_endpoints_are_derived_from_payload_kinds():
    assert NO_REQUEST_FIELD_ENDPOINTS == set(NO_REQUEST_PAYLOAD_KINDS)


def test_endpoint_http_methods_cover_declared_contract_endpoints():
    assert set(ENDPOINT_HTTP_METHODS) == declared_contract_endpoints()
    for endpoint, methods in ENDPOINT_HTTP_METHODS.items():
        assert methods, endpoint
        for method in methods:
            assert method in {"GET", "POST"}, endpoint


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
            if "strictly_increasing_series" in contract:
                assert set(contract["strictly_increasing_series"]).issubset(contract["series"])
                assert set(contract["strictly_increasing_series"]).issubset(
                    contract.get("numeric_series", ())
                )
            if "numeric_matrix_series" in contract:
                assert set(contract["numeric_matrix_series"]).issubset(contract["series"])
            if "rectangular_numeric_matrix_series" in contract:
                assert set(contract["rectangular_numeric_matrix_series"]).issubset(contract["series"])
                assert set(contract["rectangular_numeric_matrix_series"]).issubset(
                    contract.get("numeric_matrix_series", ())
                )
            if "matrix_row_counts" in contract:
                assert set(contract["matrix_row_counts"]).issubset(contract["series"])
                assert set(contract["matrix_row_counts"]).issubset(
                    contract.get("numeric_matrix_series", ())
                )
                assert all(
                    isinstance(count, int) and not isinstance(count, bool) and count > 0
                    for count in contract["matrix_row_counts"].values()
                )
            if "series_length_relations" in contract:
                for left, right, offset in contract["series_length_relations"]:
                    assert left in contract["series"]
                    assert right in contract["series"]
                    assert isinstance(offset, int) and not isinstance(offset, bool)
            if "matrix_dimensions" in contract:
                assert set(contract["matrix_dimensions"]).issubset(contract["series"])
                assert set(contract["matrix_dimensions"]).issubset(
                    contract.get("rectangular_numeric_matrix_series", ())
                )
                for dimensions in contract["matrix_dimensions"].values():
                    assert set(dimensions) == {"rows", "columns"}
                    assert dimensions["rows"] in contract["series"]
                    assert dimensions["columns"] in contract["series"]
            if "matrix_row_dimensions" in contract:
                assert set(contract["matrix_row_dimensions"]).issubset(contract["series"])
                assert set(contract["matrix_row_dimensions"]).issubset(
                    contract.get("numeric_matrix_series", ())
                )
                for dimensions in contract["matrix_row_dimensions"].values():
                    assert set(dimensions) == {"columns", "rows", "optional_empty_rows"}
                    assert dimensions["columns"] in contract["series"]
                    assert dimensions["rows"]
                    assert all(
                        isinstance(row, int) and not isinstance(row, bool) and row >= 0
                        for row in dimensions["rows"]
                    )
                    assert set(dimensions["optional_empty_rows"]).issubset(dimensions["rows"])
            if "numeric_value_object_series" in contract:
                assert set(contract["numeric_value_object_series"]).issubset(contract["series"])
            if "numeric_value_object_dimensions" in contract:
                assert set(contract["numeric_value_object_dimensions"]).issubset(contract["series"])
                assert set(contract["numeric_value_object_dimensions"]).issubset(
                    contract.get("numeric_value_object_series", ())
                )
                for dimensions in contract["numeric_value_object_dimensions"].values():
                    assert set(dimensions) == {"columns"}
                    assert dimensions["columns"] in contract["series"]
            if "parameter_error_object_series" in contract:
                assert set(contract["parameter_error_object_series"]).issubset(contract["series"])
            if "string_series" in contract:
                assert set(contract["string_series"]).issubset(contract["series"])
        if "required_top_level" in contract:
            assert contract["required_top_level"]
        if "contains" in contract:
            assert contract["contains"]
            assert all(isinstance(item, str) and item.strip() for item in contract["contains"])
        if contract["kind"] == "fit-result":
            assert contract["series"] == ("parameters", "statistics")
            assert set(contract.get("integer_parameter_fields", ())).issubset(
                contract.get("parameter_fields", ())
            )
            assert set(contract.get("numeric_parameter_fields", ())).issubset(
                contract.get("parameter_fields", ())
            )
            assert set(contract.get("string_parameter_fields", ())).issubset(
                contract.get("parameter_fields", ())
            )
            assert not set(contract.get("boolean_parameter_fields", ())).intersection(
                contract.get("parameter_fields", ())
            )
            assert contract.get("statistics_fields")
            assert not set(contract.get("optional_statistics_fields", ())).intersection(
                contract.get("statistics_fields", ())
            )
        if "initial_comment" in contract:
            assert contract["initial_comment"]
            assert isinstance(contract["initial_comment"], str)
            assert contract["initial_comment"].strip()
            assert contract["initial_comment"].startswith(":")
            assert "\n" not in contract["initial_comment"]


def test_success_response_contract_name_metadata_is_nonblank():
    for endpoint, contract in SUCCESS_RESPONSE_CONTRACTS.items():
        for field in SUCCESS_RESPONSE_NAME_FIELDS:
            for item in contract.get(field, ()):
                assert isinstance(item, str), "%s %s item must be a string" % (endpoint, field)
                assert item.strip(), "%s %s item must not be blank" % (endpoint, field)


def test_fit_result_parameter_field_type_groups_are_complete_and_disjoint():
    for endpoint, contract in SUCCESS_RESPONSE_CONTRACTS.items():
        if contract["kind"] != "fit-result":
            continue

        required_parameter_fields = set(contract.get("parameter_fields", ()))
        integer_fields = set(contract.get("integer_parameter_fields", ()))
        numeric_fields = set(contract.get("numeric_parameter_fields", ()))
        string_fields = set(contract.get("string_parameter_fields", ()))
        boolean_fields = set(contract.get("boolean_parameter_fields", ()))
        typed_required_fields = integer_fields | numeric_fields | string_fields
        all_typed_fields = typed_required_fields | boolean_fields

        assert required_parameter_fields == typed_required_fields, endpoint
        assert len(all_typed_fields) == (
            len(integer_fields) + len(numeric_fields) + len(string_fields) + len(boolean_fields)
        ), endpoint
        assert not boolean_fields.intersection(required_parameter_fields), endpoint


def test_success_response_series_names_are_unique():
    for endpoint, contract in SUCCESS_RESPONSE_CONTRACTS.items():
        if "series" in contract:
            assert len(contract["series"]) == len(set(contract["series"])), endpoint


def test_success_response_series_shape_groups_are_disjoint():
    for endpoint, contract in SUCCESS_RESPONSE_CONTRACTS.items():
        seen = set()
        for group in series_shape_groups(contract):
            assert not seen.intersection(group), endpoint
            seen.update(group)


def test_success_response_series_list_entries_are_shape_classified():
    for endpoint, contract in SUCCESS_RESPONSE_CONTRACTS.items():
        if contract["kind"] != "series-list":
            continue

        classified_series = set()
        for group in series_shape_groups(contract):
            classified_series.update(group)

        assert set(contract["series"]) == classified_series, endpoint


def test_success_response_contract_kinds_are_supported_by_assertions():
    contract_kinds = {contract["kind"] for contract in SUCCESS_RESPONSE_CONTRACTS.values()}

    assert contract_kinds.issubset(SUPPORTED_SUCCESS_RESPONSE_KINDS)


def test_success_response_contracts_only_declare_kind_supported_keys():
    assert set(SUCCESS_RESPONSE_ALLOWED_KEYS_BY_KIND) == SUPPORTED_SUCCESS_RESPONSE_KINDS

    for endpoint, contract in SUCCESS_RESPONSE_CONTRACTS.items():
        allowed_keys = SUCCESS_RESPONSE_ALLOWED_KEYS_BY_KIND[contract["kind"]]
        assert set(contract).issubset(allowed_keys), endpoint


def test_success_response_contracts_match_current_api_success_tests():
    assert set(SUCCESS_RESPONSE_CONTRACTS) == current_api_success_test_endpoints()
