from math import isfinite
from numbers import Integral, Number

from utils.endpoint_contracts import (
    ENDPOINT_ERROR_CONTRACTS,
    ENGINE_ERROR_CONTRACTS,
    REQUEST_VALIDATION_ERROR_CONTRACTS,
    SUCCESS_RESPONSE_CONTRACTS,
)


SUPPORTED_SUCCESS_RESPONSE_KINDS = {
    "bulk-analysis-result",
    "cache-key-string",
    "empty-text",
    "energy-channel-map",
    "filename-list",
    "fit-result",
    "hdu-column-schema",
    "hdu-header-map",
    "plain-text",
    "series-list",
    "sse-stream",
}


ERROR_RESPONSE_CONTRACTS = {}
ERROR_RESPONSE_CONTRACTS.update(REQUEST_VALIDATION_ERROR_CONTRACTS)
ERROR_RESPONSE_CONTRACTS.update(ENDPOINT_ERROR_CONTRACTS)
ERROR_RESPONSE_CONTRACTS.update(ENGINE_ERROR_CONTRACTS)


def _is_finite_number(value):
    if not _is_numeric(value):
        return False
    try:
        return isfinite(value)
    except TypeError:
        return False


def _is_numeric(value):
    return isinstance(value, Number) and not isinstance(value, bool)


def _assert_series_payload(endpoint, payload, contract):
    series = contract["series"]
    scalar_series = set(contract.get("scalar_series", ()))
    numeric_series = set(contract.get("numeric_series", ()))
    numeric_matrix_series = set(contract.get("numeric_matrix_series", ()))
    rectangular_numeric_matrix_series = set(contract.get("rectangular_numeric_matrix_series", ()))
    matrix_row_counts = contract.get("matrix_row_counts", {})
    matrix_dimensions = contract.get("matrix_dimensions", {})
    matrix_row_dimensions = contract.get("matrix_row_dimensions", {})
    numeric_value_object_dimensions = contract.get("numeric_value_object_dimensions", {})
    series_length_relations = contract.get("series_length_relations", ())
    strictly_increasing_series = set(contract.get("strictly_increasing_series", ()))
    numeric_value_object_series = set(contract.get("numeric_value_object_series", ()))
    parameter_error_object_series = set(contract.get("parameter_error_object_series", ()))
    string_series = set(contract.get("string_series", ()))
    series_lengths = {}
    matrix_row_lengths = {}
    matrix_shapes = {}
    numeric_value_object_row_lengths = {}

    assert isinstance(payload, list), "%s response must be a series list" % endpoint
    assert len(payload) == len(series), (
        "%s response series count changed: expected %s, got %s"
        % (endpoint, len(series), len(payload))
    )

    for index, item in enumerate(payload):
        series_name = series[index]
        assert isinstance(item, dict), "%s series %s must be an object" % (endpoint, index)
        assert "values" in item, "%s series %s is missing values" % (endpoint, index)
        if series_name in scalar_series:
            assert set(item) == {"values"}, (
                "%s series %s scalar series must only contain values" % (endpoint, index)
            )
            assert _is_numeric(item["values"]), (
                "%s series %s values must be a scalar number" % (endpoint, index)
            )
            assert _is_finite_number(item["values"]), (
                "%s series %s values must be finite" % (endpoint, index)
            )
        else:
            assert isinstance(item["values"], list), (
                "%s series %s values must be a list" % (endpoint, index)
            )
            series_lengths[series_name] = len(item["values"])
            if series_name in numeric_series:
                assert all(_is_numeric(value) for value in item["values"]), (
                    "%s series %s values must be numeric" % (endpoint, index)
                )
                assert all(_is_finite_number(value) for value in item["values"]), (
                    "%s series %s values must be finite" % (endpoint, index)
                )
                if series_name in strictly_increasing_series:
                    assert all(
                        left < right for left, right in zip(item["values"], item["values"][1:])
                    ), "%s series %s values must be strictly increasing" % (endpoint, index)
            if series_name in numeric_matrix_series:
                _assert_numeric_matrix(endpoint, index, item["values"])
                matrix_row_lengths[series_name] = [len(row) for row in item["values"]]
            if series_name in rectangular_numeric_matrix_series:
                _assert_rectangular_numeric_matrix(endpoint, index, item["values"])
                matrix_shapes[series_name] = (len(item["values"]), len(item["values"][0]))
            if series_name in matrix_row_counts:
                assert len(item["values"]) == matrix_row_counts[series_name], (
                    "%s series %s values matrix row count changed: expected %s, got %s"
                    % (endpoint, index, matrix_row_counts[series_name], len(item["values"]))
                )
            if series_name in numeric_value_object_series:
                assert all(
                    isinstance(row, dict)
                    and set(row) == {"values"}
                    and isinstance(row["values"], list)
                    and all(_is_numeric(value) for value in row["values"])
                    for row in item["values"]
                ), "%s series %s values must be numeric value objects" % (endpoint, index)
                assert all(
                    isinstance(row, dict)
                    and set(row) == {"values"}
                    and isinstance(row["values"], list)
                    and all(_is_finite_number(value) for value in row["values"])
                    for row in item["values"]
                ), "%s series %s values must be finite numeric value objects" % (endpoint, index)
                numeric_value_object_row_lengths[series_name] = [
                    len(row["values"]) for row in item["values"]
                ]
            if series_name in parameter_error_object_series:
                assert all(
                    isinstance(row, dict)
                    and set(row) == {"index", "name", "err"}
                    and isinstance(row["index"], int)
                    and not isinstance(row["index"], bool)
                    and isinstance(row["name"], str)
                    and row["name"].strip()
                    and isinstance(row["err"], list)
                    and row["err"]
                    and all(_is_numeric(value) for value in row["err"])
                    for row in item["values"]
                ), "%s series %s values must be parameter error objects" % (endpoint, index)
                assert all(
                    all(_is_finite_number(value) for value in row["err"])
                    for row in item["values"]
                ), "%s series %s values must be finite parameter error objects" % (endpoint, index)
            if series_name in string_series:
                assert all(isinstance(value, str) for value in item["values"]), (
                    "%s series %s values must be strings" % (endpoint, index)
                )
        assert set(item).issubset({"values", "error_values"}), (
            "%s series %s has unexpected keys: %s" % (endpoint, index, sorted(item))
        )
        if "error_values" in item:
            assert series_name in numeric_series, (
                "%s series %s error_values are only allowed for numeric series"
                % (endpoint, index)
            )
            assert isinstance(item["error_values"], list), (
                "%s series %s error_values must be a list" % (endpoint, index)
            )
            if item["error_values"]:
                assert len(item["error_values"]) == len(item["values"]), (
                    "%s series %s error_values length must match values length" % (endpoint, index)
                )
                if series_name in numeric_series:
                    assert all(_is_numeric(value) for value in item["error_values"]), (
                        "%s series %s error_values must be numeric" % (endpoint, index)
                    )
                    assert all(_is_finite_number(value) for value in item["error_values"]), (
                        "%s series %s error_values must be finite" % (endpoint, index)
                    )

    for left, right, offset in series_length_relations:
        assert series_lengths[left] == series_lengths[right] + offset, (
            "%s series %s length must equal %s length %+d"
            % (endpoint, left, right, offset)
        )
    for matrix_series, dimensions in matrix_dimensions.items():
        expected_rows = series_lengths[dimensions["rows"]]
        expected_columns = series_lengths[dimensions["columns"]]
        actual_rows, actual_columns = matrix_shapes[matrix_series]
        assert actual_rows == expected_rows, (
            "%s matrix %s row count must match %s length"
            % (endpoint, matrix_series, dimensions["rows"])
        )
        assert actual_columns == expected_columns, (
            "%s matrix %s column count must match %s length"
            % (endpoint, matrix_series, dimensions["columns"])
        )
    for matrix_series, dimensions in matrix_row_dimensions.items():
        expected_columns = series_lengths[dimensions["columns"]]
        optional_empty_rows = set(dimensions["optional_empty_rows"])
        row_lengths = matrix_row_lengths[matrix_series]
        for row_index in dimensions["rows"]:
            assert row_index < len(row_lengths), (
                "%s matrix %s row %s must be present" % (endpoint, matrix_series, row_index)
            )
            actual_columns = row_lengths[row_index]
            if row_index in optional_empty_rows and actual_columns == 0:
                continue
            assert actual_columns == expected_columns, (
                "%s matrix %s row %s column count must match %s length"
                % (endpoint, matrix_series, row_index, dimensions["columns"])
            )
    for value_object_series, dimensions in numeric_value_object_dimensions.items():
        expected_columns = series_lengths[dimensions["columns"]]
        for row_index, actual_columns in enumerate(numeric_value_object_row_lengths[value_object_series]):
            assert actual_columns == expected_columns, (
                "%s value object %s row %s column count must match %s length"
                % (endpoint, value_object_series, row_index, dimensions["columns"])
            )


def _assert_fit_result(endpoint, payload, contract):
    series = contract["series"]
    parameter_fields = set(contract.get("parameter_fields", ()))
    integer_parameter_fields = set(contract.get("integer_parameter_fields", ()))
    numeric_parameter_fields = set(contract.get("numeric_parameter_fields", ()))
    string_parameter_fields = set(contract.get("string_parameter_fields", ()))
    boolean_parameter_fields = set(contract.get("boolean_parameter_fields", ()))
    allowed_parameter_fields = (
        parameter_fields
        | integer_parameter_fields
        | numeric_parameter_fields
        | string_parameter_fields
        | boolean_parameter_fields
    )
    statistics_fields = set(contract.get("statistics_fields", ()))
    optional_statistics_fields = set(contract.get("optional_statistics_fields", ()))
    allowed_statistics_fields = statistics_fields | optional_statistics_fields

    assert isinstance(payload, list), "%s response must be a series list" % endpoint
    assert len(payload) == len(series), (
        "%s response series count changed: expected %s, got %s"
        % (endpoint, len(series), len(payload))
    )
    assert len(payload) == 2
    for index, item in enumerate(payload):
        assert isinstance(item, dict), "%s series %s must be an object" % (endpoint, index)
        assert set(item) == {"values"}, "%s series %s must only contain values" % (endpoint, index)
    assert isinstance(payload[0]["values"], list)
    assert isinstance(payload[1]["values"], dict)
    assert payload[0]["values"], "%s fit parameters must not be empty" % endpoint
    assert payload[1]["values"], "%s fit statistics must not be empty" % endpoint

    for parameter_index, parameter in enumerate(payload[0]["values"]):
        assert isinstance(parameter, dict), (
            "%s fit parameter %s must be an object" % (endpoint, parameter_index)
        )
        assert parameter_fields.issubset(parameter), (
            "%s fit parameter %s is missing required fields" % (endpoint, parameter_index)
        )
        assert set(parameter).issubset(allowed_parameter_fields), (
            "%s fit parameter %s has unexpected fields: %s"
            % (endpoint, parameter_index, sorted(set(parameter) - allowed_parameter_fields))
        )
        for field in integer_parameter_fields:
            assert isinstance(parameter[field], int) and not isinstance(parameter[field], bool), (
                "%s fit parameter %s.%s must be integer" % (endpoint, parameter_index, field)
            )
        for field in numeric_parameter_fields:
            assert _is_numeric(parameter[field]), (
                "%s fit parameter %s.%s must be numeric" % (endpoint, parameter_index, field)
            )
            assert _is_finite_number(parameter[field]), (
                "%s fit parameter %s.%s must be finite" % (endpoint, parameter_index, field)
            )
        for field in string_parameter_fields:
            assert isinstance(parameter[field], str), (
                "%s fit parameter %s.%s must be a string" % (endpoint, parameter_index, field)
            )
            assert parameter[field].strip(), (
                "%s fit parameter %s.%s must not be blank" % (endpoint, parameter_index, field)
            )
        for field in boolean_parameter_fields:
            if field in parameter:
                assert isinstance(parameter[field], bool), (
                    "%s fit parameter %s.%s must be boolean" % (endpoint, parameter_index, field)
                )

    statistics = payload[1]["values"]
    assert statistics_fields.issubset(statistics), (
        "%s fit statistics are missing required fields" % endpoint
    )
    assert set(statistics).issubset(allowed_statistics_fields), (
        "%s fit statistics have unexpected fields: %s"
        % (endpoint, sorted(set(statistics) - allowed_statistics_fields))
    )
    for field in allowed_statistics_fields:
        if field not in statistics:
            continue
        assert _is_numeric(statistics[field]), (
            "%s fit statistics %s must be numeric" % (endpoint, field)
        )
        assert _is_finite_number(statistics[field]), (
            "%s fit statistics %s must be finite" % (endpoint, field)
        )


def _assert_required_top_level_map(endpoint, payload, contract):
    assert isinstance(payload, dict), "%s response must be an object" % endpoint
    for key in contract["required_top_level"]:
        assert key in payload, "%s response is missing %s" % (endpoint, key)
        assert isinstance(payload[key], dict), "%s.%s must be an object" % (endpoint, key)


def _assert_numeric_matrix(endpoint, series_index, values):
    assert all(
        isinstance(row, list)
        and all(_is_numeric(value) for value in row)
        for row in values
    ), "%s series %s values must be a numeric matrix" % (endpoint, series_index)
    assert all(
        isinstance(row, list)
        and all(_is_finite_number(value) for value in row)
        for row in values
    ), "%s series %s values must be a finite numeric matrix" % (endpoint, series_index)


def _assert_rectangular_numeric_matrix(endpoint, series_index, values):
    assert values, "%s series %s values matrix must not be empty" % (endpoint, series_index)
    assert all(row for row in values), (
        "%s series %s values matrix rows must not be empty" % (endpoint, series_index)
    )
    row_length = len(values[0])
    assert all(len(row) == row_length for row in values), (
        "%s series %s values matrix must be rectangular" % (endpoint, series_index)
    )


def _as_text(payload):
    if isinstance(payload, bytes):
        return payload.decode("utf-8")
    return payload


def assert_error_response_contract(
        error_code,
        status_code,
        payload,
        expected_error=None,
        expected_fields=None,
        expected_type=None):
    contract = ERROR_RESPONSE_CONTRACTS[error_code]

    assert status_code == contract["status"]
    assert isinstance(payload, dict), "%s error response must be an object" % error_code
    assert payload["code"] == error_code
    assert payload["location"] == contract["location"]
    assert isinstance(payload["error"], str)
    assert payload["error"], "%s error message must not be empty" % error_code
    assert payload["error"].strip(), "%s error message must not be blank" % error_code
    assert isinstance(payload["fields"], list)
    assert all(isinstance(field, str) for field in payload["fields"]), (
        "%s error fields must be strings" % error_code
    )
    assert all(field.strip() for field in payload["fields"]), (
        "%s error fields must not be blank" % error_code
    )
    assert set(payload).issubset({"error", "code", "location", "fields", "expected_type"})

    if expected_error is not None:
        assert payload["error"] == expected_error
    if expected_fields is not None:
        assert payload["fields"] == list(expected_fields)
    if "expected_type" in payload:
        assert isinstance(payload["expected_type"], str), (
            "%s expected_type must be a string" % error_code
        )
        assert payload["expected_type"].strip(), (
            "%s expected_type must not be blank" % error_code
        )
        assert error_code in {"invalid_numeric_field", "invalid_json_field_type", "invalid_json_field_schema"}
    if expected_type is not None:
        assert payload.get("expected_type") == expected_type


def assert_success_response_contract(endpoint, payload):
    contract = SUCCESS_RESPONSE_CONTRACTS[endpoint]
    kind = contract["kind"]

    assert kind in SUPPORTED_SUCCESS_RESPONSE_KINDS, "Unsupported contract kind: %s" % kind

    if kind == "series-list":
        _assert_series_payload(endpoint, payload, contract)
    elif kind == "fit-result":
        _assert_fit_result(endpoint, payload, contract)
    elif kind == "filename-list":
        assert isinstance(payload, list), "%s response must be a filename list" % endpoint
        assert all(isinstance(item, str) for item in payload)
        assert all(item for item in payload), "%s response filenames must not be empty" % endpoint
        assert all(item.strip() for item in payload), (
            "%s response filenames must not be blank" % endpoint
        )
    elif kind == "cache-key-string":
        assert isinstance(payload, str), "%s response must be a cache key string" % endpoint
        assert payload
        assert payload.strip(), "%s response cache key must not be blank" % endpoint
    elif kind == "empty-text":
        assert _as_text(payload) == ""
    elif kind == "plain-text":
        text = _as_text(payload)
        assert isinstance(text, str), "%s response must be text" % endpoint
        assert text.strip(), "%s response text must not be blank" % endpoint
        for needle in contract["contains"]:
            assert needle in text, "%s response is missing %s" % (endpoint, needle)
    elif kind == "hdu-column-schema":
        _assert_required_top_level_map(endpoint, payload, contract)
        for hdu_name, columns in payload.items():
            assert isinstance(hdu_name, str), "%s HDU name must be a string" % endpoint
            assert hdu_name.strip(), "%s HDU name must not be blank" % endpoint
            assert isinstance(columns, dict), "%s.%s must be a column map" % (endpoint, hdu_name)
            for column_name, column_schema in columns.items():
                assert isinstance(column_name, str), (
                    "%s.%s column name must be a string" % (endpoint, hdu_name)
                )
                assert column_name.strip(), (
                    "%s.%s column name must not be blank" % (endpoint, hdu_name)
                )
                assert isinstance(column_schema, dict), (
                    "%s.%s.%s must be a schema object" % (endpoint, hdu_name, column_name)
                )
                if column_name in {"HEADER", "HEADER_COMMENTS"}:
                    for header_name, header_value in column_schema.items():
                        assert isinstance(header_name, str), (
                            "%s.%s.%s header name must be a string"
                            % (endpoint, hdu_name, column_name)
                        )
                        assert header_name.strip(), (
                            "%s.%s.%s header name must not be blank"
                            % (endpoint, hdu_name, column_name)
                        )
                        assert isinstance(header_value, str), (
                            "%s.%s.%s.%s header value must be a string"
                            % (endpoint, hdu_name, column_name, header_name)
                        )
                    continue
                assert {"id", "count", "min_value", "max_value"}.issubset(column_schema), (
                    "%s.%s.%s schema is missing required fields" % (endpoint, hdu_name, column_name)
                )
                assert set(column_schema) == {"id", "count", "min_value", "max_value"}, (
                    "%s.%s.%s schema has unexpected fields: %s"
                    % (
                        endpoint,
                        hdu_name,
                        column_name,
                        sorted(set(column_schema) - {"id", "count", "min_value", "max_value"}),
                    )
                )
                assert isinstance(column_schema["id"], str), (
                    "%s.%s.%s id must be a string" % (endpoint, hdu_name, column_name)
                )
                assert column_schema["id"] == column_name, (
                    "%s.%s.%s id must match column name" % (endpoint, hdu_name, column_name)
                )
                assert isinstance(column_schema["count"], Integral) and not isinstance(
                    column_schema["count"],
                    bool,
                ), "%s.%s.%s count must be an integer" % (endpoint, hdu_name, column_name)
                assert column_schema["count"] >= 0, (
                    "%s.%s.%s count must be non-negative" % (endpoint, hdu_name, column_name)
                )
                for field in ("min_value", "max_value"):
                    assert _is_finite_number(column_schema[field]), (
                        "%s.%s.%s %s must be finite numeric"
                        % (endpoint, hdu_name, column_name, field)
                    )
                assert column_schema["min_value"] <= column_schema["max_value"], (
                    "%s.%s.%s min_value must be <= max_value"
                    % (endpoint, hdu_name, column_name)
                )
    elif kind == "hdu-header-map":
        _assert_required_top_level_map(endpoint, payload, contract)
        for hdu_name, header in payload.items():
            assert isinstance(hdu_name, str), "%s HDU name must be a string" % endpoint
            assert hdu_name.strip(), "%s HDU name must not be blank" % endpoint
            assert isinstance(header, dict), "%s.%s must be a header map" % (endpoint, hdu_name)
            for header_name in header:
                assert isinstance(header_name, str), (
                    "%s.%s header name must be a string" % (endpoint, hdu_name)
                )
                assert header_name.strip(), (
                    "%s.%s header name must not be blank" % (endpoint, hdu_name)
                )
                assert isinstance(header[header_name], str), (
                    "%s.%s.%s header value must be a string" % (endpoint, hdu_name, header_name)
                )
    elif kind == "energy-channel-map":
        assert isinstance(payload, list), "%s response must be an energy map list" % endpoint
        assert payload, "%s response energy map must not be empty" % endpoint
        assert all(isinstance(item, Number) and not isinstance(item, bool) for item in payload), (
            "%s response energy map values must be numeric" % endpoint
        )
        assert all(_is_finite_number(item) for item in payload), (
            "%s response energy map values must be finite" % endpoint
        )
        assert all(payload[index] <= payload[index + 1] for index in range(len(payload) - 1)), (
            "%s response energy map values must be non-decreasing" % endpoint
        )
    elif kind == "bulk-analysis-result":
        assert isinstance(payload, dict), "%s response must be an object" % endpoint
        assert set(payload) == {"outdir", "plot_configs"}, (
            "%s response has unexpected fields: %s"
            % (endpoint, sorted(set(payload) - {"outdir", "plot_configs"}))
        )
        assert isinstance(payload.get("outdir"), str)
        assert payload["outdir"].strip(), "%s response outdir must not be blank" % endpoint
        assert isinstance(payload.get("plot_configs"), list)
        assert payload["plot_configs"], "%s response plot_configs must not be empty" % endpoint
        for item in payload["plot_configs"]:
            assert isinstance(item, dict)
            assert set(item) == {"plotId", "filenames"}, (
                "%s response plot config has unexpected fields: %s"
                % (endpoint, sorted(set(item) - {"plotId", "filenames"}))
            )
            assert isinstance(item.get("plotId"), str)
            assert item["plotId"].strip(), "%s response plotId must not be blank" % endpoint
            assert isinstance(item.get("filenames"), list)
            assert item["filenames"], "%s response plot config filenames must not be empty" % endpoint
            assert all(isinstance(filename, str) for filename in item["filenames"])
            assert all(filename.strip() for filename in item["filenames"]), (
                "%s response plot config filenames must not be blank" % endpoint
            )
    elif kind == "sse-stream":
        text = _as_text(payload)
        assert isinstance(text, str), "%s response must be text" % endpoint
        expected_initial_event = "%s\n\n" % contract["initial_comment"]
        assert text.startswith(expected_initial_event), (
            "%s response must start with initial SSE comment event" % endpoint
        )
    else:
        raise AssertionError("Unsupported contract kind: %s" % kind)
