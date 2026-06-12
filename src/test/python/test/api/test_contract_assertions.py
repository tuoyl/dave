import pytest

from test.api.contract_assertions import assert_error_response_contract, assert_success_response_contract


def test_series_list_contract_rejects_non_list_values():
    payload = [
        {"values": {"not": "a-list"}},
        {"values": []},
        {"values": []},
        {"values": []},
        {"values": []},
    ]

    with pytest.raises(AssertionError, match="values must be a list"):
        assert_success_response_contract("get_plot_data", payload)


def test_series_list_contract_allows_empty_error_values():
    payload = [
        {"values": [1, 2], "error_values": []},
        {"values": [3, 4]},
        {"values": [0]},
        {"values": [1]},
        {"values": [5, 6]},
    ]

    assert_success_response_contract("get_plot_data", payload)


def test_series_list_contract_rejects_non_empty_mismatched_error_values_length():
    payload = [
        {"values": [1, 2], "error_values": [1]},
        {"values": []},
        {"values": []},
        {"values": []},
        {"values": []},
    ]

    with pytest.raises(AssertionError, match="error_values length must match"):
        assert_success_response_contract("get_plot_data", payload)


def test_series_list_contract_rejects_string_series_error_values():
    payload = [
        {"values": []},
        {"values": []},
        {"values": []},
        {"values": [""], "error_values": []},
    ]

    with pytest.raises(AssertionError, match="error_values are only allowed for numeric series"):
        assert_success_response_contract("get_power_density_spectrum", payload)


def test_series_list_contract_allows_declared_scalar_series():
    payload = [
        {"values": []},
        {"values": []},
        {"values": []},
        {"values": []},
        {"values": []},
        {"values": 1.0},
    ]

    assert_success_response_contract("get_rms_spectrum", payload)


def test_series_list_contract_rejects_scalar_series_error_values():
    payload = [
        {"values": []},
        {"values": []},
        {"values": []},
        {"values": []},
        {"values": []},
        {"values": 1.0, "error_values": []},
    ]

    with pytest.raises(AssertionError, match="scalar series must only contain values"):
        assert_success_response_contract("get_rms_spectrum", payload)


def test_series_list_contract_rejects_undeclared_scalar_values():
    payload = [
        {"values": 1.0},
        {"values": []},
        {"values": []},
        {"values": []},
        {"values": []},
    ]

    with pytest.raises(AssertionError, match="values must be a list"):
        assert_success_response_contract("get_plot_data", payload)


def test_series_list_contract_rejects_non_numeric_declared_numeric_values():
    payload = [
        {"values": ["not-numeric"]},
        {"values": []},
        {"values": []},
        {"values": [""]},
    ]

    with pytest.raises(AssertionError, match="values must be numeric"):
        assert_success_response_contract("get_power_density_spectrum", payload)


def test_series_list_contract_rejects_non_finite_declared_numeric_values():
    payload = [
        {"values": [float("nan")]},
        {"values": []},
        {"values": []},
        {"values": [""]},
    ]

    with pytest.raises(AssertionError, match="values must be finite"):
        assert_success_response_contract("get_power_density_spectrum", payload)


def test_series_list_contract_rejects_boolean_declared_numeric_values():
    payload = [
        {"values": [True]},
        {"values": []},
        {"values": []},
        {"values": [""]},
    ]

    with pytest.raises(AssertionError, match="values must be numeric"):
        assert_success_response_contract("get_power_density_spectrum", payload)


def test_series_list_contract_rejects_non_increasing_declared_numeric_series():
    payload = [
        {"values": [[1.0] * 3] * 8},
        {"values": [0.0, 0.5, 0.5, 1.0]},
        {"values": [float(index) for index in range(9)]},
        {"values": [0.25, 0.75, 1.25]},
        {"values": [float(index) for index in range(8)]},
        {"values": [0.0, 1.0]},
    ]

    with pytest.raises(AssertionError, match="values must be strictly increasing"):
        assert_success_response_contract("get_phaseogram", payload)


def test_series_list_contract_rejects_non_increasing_declared_frequency_axis():
    payload = [
        {"values": [0.1, 0.2, 0.2]},
        {"values": [1.0, 2.0, 3.0], "error_values": [1.0, 2.0, 3.0]},
        {"values": [1024.0]},
        {"values": [""]},
    ]

    with pytest.raises(AssertionError, match="values must be strictly increasing"):
        assert_success_response_contract("get_power_density_spectrum", payload)


def test_series_list_contract_rejects_declared_axis_value_length_relation_drift():
    payload = [
        {"values": [0.1, 0.2, 0.3]},
        {"values": [1.0, 2.0], "error_values": [1.0, 2.0]},
        {"values": [1024.0]},
        {"values": [""]},
    ]

    with pytest.raises(AssertionError, match="power length must equal frequency length \\+0"):
        assert_success_response_contract("get_power_density_spectrum", payload)


def test_series_list_contract_rejects_non_numeric_declared_numeric_error_values():
    payload = [
        {"values": []},
        {"values": [1.0], "error_values": ["not-numeric"]},
        {"values": []},
        {"values": [""]},
    ]

    with pytest.raises(AssertionError, match="error_values must be numeric"):
        assert_success_response_contract("get_power_density_spectrum", payload)


def test_series_list_contract_rejects_non_finite_declared_numeric_error_values():
    payload = [
        {"values": []},
        {"values": [1.0], "error_values": [float("inf")]},
        {"values": []},
        {"values": [""]},
    ]

    with pytest.raises(AssertionError, match="error_values must be finite"):
        assert_success_response_contract("get_power_density_spectrum", payload)


def test_series_list_contract_rejects_boolean_declared_numeric_error_values():
    payload = [
        {"values": []},
        {"values": [1.0], "error_values": [True]},
        {"values": []},
        {"values": [""]},
    ]

    with pytest.raises(AssertionError, match="error_values must be numeric"):
        assert_success_response_contract("get_power_density_spectrum", payload)


def test_series_list_contract_rejects_non_string_declared_string_values():
    payload = [
        {"values": []},
        {"values": []},
        {"values": []},
        {"values": [1.0]},
    ]

    with pytest.raises(AssertionError, match="values must be strings"):
        assert_success_response_contract("get_power_density_spectrum", payload)


def test_series_list_contract_rejects_non_numeric_declared_numeric_matrix_values():
    payload = [
        {"values": []},
        {"values": []},
        {"values": [[1.0], ["not-numeric"]]},
        {"values": [[1.0], []]},
        {"values": []},
        {"values": [""]},
    ]

    with pytest.raises(AssertionError, match="values must be a numeric matrix"):
        assert_success_response_contract("get_cross_spectrum", payload)


def test_series_list_contract_rejects_non_finite_declared_numeric_matrix_values():
    payload = [
        {"values": []},
        {"values": []},
        {"values": [[1.0], [float("nan")]]},
        {"values": [[1.0], []]},
        {"values": []},
        {"values": [""]},
    ]

    with pytest.raises(AssertionError, match="values must be a finite numeric matrix"):
        assert_success_response_contract("get_cross_spectrum", payload)


def test_series_list_contract_rejects_boolean_declared_numeric_matrix_values():
    payload = [
        {"values": []},
        {"values": []},
        {"values": [[1.0], [True]]},
        {"values": [[1.0], []]},
        {"values": []},
        {"values": [""]},
    ]

    with pytest.raises(AssertionError, match="values must be a numeric matrix"):
        assert_success_response_contract("get_cross_spectrum", payload)


def test_series_list_contract_rejects_matrix_series_error_values():
    payload = [
        {"values": []},
        {"values": []},
        {"values": [[1.0], []], "error_values": []},
        {"values": [[1.0], []]},
        {"values": []},
        {"values": [""]},
    ]

    with pytest.raises(AssertionError, match="error_values are only allowed for numeric series"):
        assert_success_response_contract("get_cross_spectrum", payload)


def test_series_list_contract_rejects_empty_declared_numeric_matrix_rows():
    payload = [
        {"values": [[1.0], []]},
        {"values": []},
        {"values": []},
        {"values": []},
        {"values": []},
        {"values": []},
    ]

    with pytest.raises(AssertionError, match="values matrix rows must not be empty"):
        assert_success_response_contract("get_phaseogram", payload)


def test_series_list_contract_rejects_ragged_declared_numeric_matrix_values():
    payload = [
        {"values": [[1.0], [2.0, 3.0]]},
        {"values": []},
        {"values": []},
        {"values": []},
        {"values": []},
        {"values": []},
    ]

    with pytest.raises(AssertionError, match="values matrix must be rectangular"):
        assert_success_response_contract("get_phaseogram", payload)


def test_series_list_contract_rejects_declared_numeric_matrix_row_count_drift():
    payload = [
        {"values": [[1.0]] * 7},
        {"values": []},
        {"values": []},
        {"values": []},
        {"values": []},
        {"values": []},
    ]

    with pytest.raises(AssertionError, match="values matrix row count changed"):
        assert_success_response_contract("get_phaseogram", payload)


def test_series_list_contract_allows_declared_optional_empty_matrix_dimension_row():
    payload = [
        {"values": [0.1, 0.2]},
        {"values": [1.0, 2.0], "error_values": [1.0, 2.0]},
        {"values": [[0.0, 0.0], []]},
        {"values": [[1.0, 1.0], []]},
        {"values": [1024.0]},
        {"values": []},
    ]

    assert_success_response_contract("get_cross_spectrum", payload)


def test_series_list_contract_rejects_declared_numeric_matrix_row_count_drift_for_cross_spectrum():
    payload = [
        {"values": [0.1, 0.2]},
        {"values": [1.0, 2.0], "error_values": [1.0, 2.0]},
        {"values": [[0.0, 0.0]]},
        {"values": [[1.0, 1.0], []]},
        {"values": [1024.0]},
        {"values": []},
    ]

    with pytest.raises(AssertionError, match="values matrix row count changed"):
        assert_success_response_contract("get_cross_spectrum", payload)


def test_series_list_contract_rejects_declared_numeric_matrix_row_dimension_drift():
    payload = [
        {"values": [0.1, 0.2]},
        {"values": [1.0, 2.0], "error_values": [1.0, 2.0]},
        {"values": [[0.0], []]},
        {"values": [[1.0, 1.0], []]},
        {"values": [1024.0]},
        {"values": []},
    ]

    with pytest.raises(
            AssertionError,
            match="matrix time_lag row 0 column count must match frequency length"):
        assert_success_response_contract("get_cross_spectrum", payload)


def test_series_list_contract_rejects_declared_series_length_relation_drift():
    payload = [
        {"values": [[1.0] * 31] * 8},
        {"values": [float(index) for index in range(33)]},
        {"values": [float(index) for index in range(9)]},
        {"values": [float(index) for index in range(31)]},
        {"values": [float(index) for index in range(8)]},
        {"values": [0.0, 1.0]},
    ]

    with pytest.raises(AssertionError, match="mean_phases length must equal phases length -1"):
        assert_success_response_contract("get_phaseogram", payload)


def test_series_list_contract_rejects_declared_matrix_dimension_drift():
    payload = [
        {"values": [[1.0] * 31] * 8},
        {"values": [float(index) for index in range(33)]},
        {"values": [float(index) for index in range(9)]},
        {"values": [float(index) for index in range(32)]},
        {"values": [float(index) for index in range(8)]},
        {"values": [0.0, 1.0]},
    ]

    with pytest.raises(AssertionError, match="matrix phaseogram column count must match mean_phases"):
        assert_success_response_contract("get_phaseogram", payload)


def test_series_list_contract_rejects_non_numeric_declared_numeric_value_objects():
    payload = [
        {"values": []},
        {"values": [{"values": [1.0]}, {"values": ["not-numeric"]}]},
        {"values": []},
        {"values": []},
        {"values": [""]},
    ]

    with pytest.raises(AssertionError, match="values must be numeric value objects"):
        assert_success_response_contract("get_dynamical_spectrum", payload)


def test_series_list_contract_rejects_non_finite_declared_numeric_value_objects():
    payload = [
        {"values": []},
        {"values": [{"values": [1.0]}, {"values": [float("inf")]}]},
        {"values": []},
        {"values": []},
        {"values": [""]},
    ]

    with pytest.raises(AssertionError, match="values must be finite numeric value objects"):
        assert_success_response_contract("get_dynamical_spectrum", payload)


def test_series_list_contract_rejects_boolean_declared_numeric_value_objects():
    payload = [
        {"values": []},
        {"values": [{"values": [1.0]}, {"values": [True]}]},
        {"values": []},
        {"values": []},
        {"values": [""]},
    ]

    with pytest.raises(AssertionError, match="values must be numeric value objects"):
        assert_success_response_contract("get_dynamical_spectrum", payload)


def test_series_list_contract_rejects_declared_numeric_value_object_dimension_drift():
    payload = [
        {"values": [0.1, 0.2]},
        {"values": [{"values": [1.0, 2.0]}, {"values": [3.0]}]},
        {"values": [1.0, 2.0]},
        {"values": [1024.0]},
        {"values": [""]},
    ]

    with pytest.raises(
            AssertionError,
            match="value object power_by_time row 1 column count must match frequency length"):
        assert_success_response_contract("get_dynamical_spectrum", payload)


def test_series_list_contract_rejects_numeric_value_object_series_error_values():
    payload = [
        {"values": []},
        {"values": [{"values": [1.0]}], "error_values": []},
        {"values": []},
        {"values": []},
        {"values": [""]},
    ]

    with pytest.raises(AssertionError, match="error_values are only allowed for numeric series"):
        assert_success_response_contract("get_dynamical_spectrum", payload)


def test_series_list_contract_allows_parameter_error_objects():
    payload = [
        {"values": [{"index": 0, "name": "amplitude", "err": [0.1]}]},
        {"values": [0.0, 1.0]},
        {"values": [0.2, 0.3]},
    ]

    assert_success_response_contract("get_bootstrap_results", payload)


def test_series_list_contract_rejects_invalid_parameter_error_objects():
    payload = [
        {"values": [{"index": 0, "name": "amplitude", "err": ["not-numeric"]}]},
        {"values": []},
        {"values": []},
    ]

    with pytest.raises(AssertionError, match="values must be parameter error objects"):
        assert_success_response_contract("get_bootstrap_results", payload)


def test_series_list_contract_rejects_parameter_error_objects_with_extra_keys():
    payload = [
        {"values": [{"index": 0, "name": "amplitude", "err": [0.1], "extra": "drift"}]},
        {"values": []},
        {"values": []},
    ]

    with pytest.raises(AssertionError, match="values must be parameter error objects"):
        assert_success_response_contract("get_bootstrap_results", payload)


def test_series_list_contract_rejects_blank_parameter_error_names():
    payload = [
        {"values": [{"index": 0, "name": "   ", "err": [0.1]}]},
        {"values": []},
        {"values": []},
    ]

    with pytest.raises(AssertionError, match="values must be parameter error objects"):
        assert_success_response_contract("get_bootstrap_results", payload)


def test_series_list_contract_rejects_empty_parameter_error_lists():
    payload = [
        {"values": [{"index": 0, "name": "amplitude", "err": []}]},
        {"values": []},
        {"values": []},
    ]

    with pytest.raises(AssertionError, match="values must be parameter error objects"):
        assert_success_response_contract("get_bootstrap_results", payload)


def test_series_list_contract_rejects_non_finite_parameter_error_objects():
    payload = [
        {"values": [{"index": 0, "name": "amplitude", "err": [float("nan")]}]},
        {"values": []},
        {"values": []},
    ]

    with pytest.raises(AssertionError, match="values must be finite parameter error objects"):
        assert_success_response_contract("get_bootstrap_results", payload)


def test_series_list_contract_rejects_boolean_parameter_error_objects():
    payload = [
        {"values": [{"index": True, "name": "amplitude", "err": [0.1]}]},
        {"values": []},
        {"values": []},
    ]

    with pytest.raises(AssertionError, match="values must be parameter error objects"):
        assert_success_response_contract("get_bootstrap_results", payload)


def test_series_list_contract_rejects_non_integer_parameter_error_indexes():
    payload = [
        {"values": [{"index": 0.5, "name": "amplitude", "err": [0.1]}]},
        {"values": []},
        {"values": []},
    ]

    with pytest.raises(AssertionError, match="values must be parameter error objects"):
        assert_success_response_contract("get_bootstrap_results", payload)


def test_series_list_contract_rejects_non_finite_declared_scalar_series():
    payload = [
        {"values": []},
        {"values": []},
        {"values": []},
        {"values": []},
        {"values": []},
        {"values": float("inf")},
    ]

    with pytest.raises(AssertionError, match="values must be finite"):
        assert_success_response_contract("get_rms_spectrum", payload)


def test_series_list_contract_rejects_boolean_declared_scalar_series():
    payload = [
        {"values": []},
        {"values": []},
        {"values": []},
        {"values": []},
        {"values": []},
        {"values": True},
    ]

    with pytest.raises(AssertionError, match="values must be a scalar number"):
        assert_success_response_contract("get_rms_spectrum", payload)


def test_fit_result_contract_allows_statistics_object():
    payload = [
        {"values": [{"index": 0, "name": "amplitude", "opt": 1.0, "err": 0.1}]},
        {
            "values": {
                "deviance": 1.0,
                "aic": 1.0,
                "bic": 1.0,
                "merit": 1.0,
                "dof": 1.0,
                "dof_ratio": 1.0,
            }
        },
    ]

    assert_success_response_contract("get_fit_powerspectrum_result", payload)


def test_fit_result_contract_allows_boolean_fixed_parameter_field():
    payload = [
        {"values": [{"index": 0, "name": "amplitude", "opt": 1.0, "err": 0.1, "fixed": False}]},
        {
            "values": {
                "deviance": 1.0,
                "aic": 1.0,
                "bic": 1.0,
                "merit": 1.0,
                "dof": 1.0,
                "dof_ratio": 1.0,
            }
        },
    ]

    assert_success_response_contract("get_fit_powerspectrum_result", payload)


def test_fit_result_contract_rejects_missing_parameter_fields():
    payload = [
        {"values": [{"name": "amplitude", "opt": 1.0, "err": 0.1}]},
        {
            "values": {
                "deviance": 1.0,
                "aic": 1.0,
                "bic": 1.0,
                "merit": 1.0,
                "dof": 1.0,
                "dof_ratio": 1.0,
            }
        },
    ]

    with pytest.raises(AssertionError, match="missing required fields"):
        assert_success_response_contract("get_fit_powerspectrum_result", payload)


def test_fit_result_contract_rejects_unexpected_parameter_fields():
    payload = [
        {"values": [{"index": 0, "name": "amplitude", "opt": 1.0, "err": 0.1, "unit": "Hz"}]},
        {
            "values": {
                "deviance": 1.0,
                "aic": 1.0,
                "bic": 1.0,
                "merit": 1.0,
                "dof": 1.0,
                "dof_ratio": 1.0,
            }
        },
    ]

    with pytest.raises(AssertionError, match="unexpected fields"):
        assert_success_response_contract("get_fit_powerspectrum_result", payload)


def test_fit_result_contract_rejects_blank_parameter_names():
    payload = [
        {"values": [{"index": 0, "name": "   ", "opt": 1.0, "err": 0.1}]},
        {
            "values": {
                "deviance": 1.0,
                "aic": 1.0,
                "bic": 1.0,
                "merit": 1.0,
                "dof": 1.0,
                "dof_ratio": 1.0,
            }
        },
    ]

    with pytest.raises(AssertionError, match="must not be blank"):
        assert_success_response_contract("get_fit_powerspectrum_result", payload)


def test_fit_result_contract_rejects_non_boolean_fixed_parameter_fields():
    payload = [
        {"values": [{"index": 0, "name": "amplitude", "opt": 1.0, "err": 0.1, "fixed": "false"}]},
        {
            "values": {
                "deviance": 1.0,
                "aic": 1.0,
                "bic": 1.0,
                "merit": 1.0,
                "dof": 1.0,
                "dof_ratio": 1.0,
            }
        },
    ]

    with pytest.raises(AssertionError, match="must be boolean"):
        assert_success_response_contract("get_fit_powerspectrum_result", payload)


def test_fit_result_contract_rejects_non_numeric_statistics_fields():
    payload = [
        {"values": [{"index": 0, "name": "amplitude", "opt": 1.0, "err": 0.1}]},
        {
            "values": {
                "deviance": "not-numeric",
                "aic": 1.0,
                "bic": 1.0,
                "merit": 1.0,
                "dof": 1.0,
                "dof_ratio": 1.0,
            }
        },
    ]

    with pytest.raises(AssertionError, match="fit statistics .* must be numeric"):
        assert_success_response_contract("get_fit_powerspectrum_result", payload)


def test_fit_result_contract_rejects_non_integer_parameter_indexes():
    payload = [
        {"values": [{"index": 0.5, "name": "amplitude", "opt": 1.0, "err": 0.1}]},
        {
            "values": {
                "deviance": 1.0,
                "aic": 1.0,
                "bic": 1.0,
                "merit": 1.0,
                "dof": 1.0,
                "dof_ratio": 1.0,
            }
        },
    ]

    with pytest.raises(AssertionError, match="fit parameter .* must be integer"):
        assert_success_response_contract("get_fit_powerspectrum_result", payload)


def test_fit_result_contract_rejects_unexpected_statistics_fields():
    payload = [
        {"values": [{"index": 0, "name": "amplitude", "opt": 1.0, "err": 0.1}]},
        {
            "values": {
                "deviance": 1.0,
                "aic": 1.0,
                "bic": 1.0,
                "merit": 1.0,
                "dof": 1.0,
                "dof_ratio": 1.0,
                "runtime": 0.25,
            }
        },
    ]

    with pytest.raises(AssertionError, match="unexpected fields"):
        assert_success_response_contract("get_fit_powerspectrum_result", payload)


def test_fit_result_contract_allows_declared_optional_statistics_fields():
    payload = [
        {"values": [{"index": 0, "name": "amplitude", "opt": 1.0, "err": 0.1}]},
        {
            "values": {
                "deviance": 1.0,
                "aic": 1.0,
                "bic": 1.0,
                "merit": 1.0,
                "dof": 1.0,
                "dof_ratio": 1.0,
                "sobs": 1.0,
                "sexp": 1.0,
                "ssd": 1.0,
            }
        },
    ]

    assert_success_response_contract("get_fit_powerspectrum_result", payload)


def test_fit_result_contract_rejects_non_finite_parameter_fields():
    payload = [
        {"values": [{"index": 0, "name": "amplitude", "opt": float("inf"), "err": 0.1}]},
        {
            "values": {
                "deviance": 1.0,
                "aic": 1.0,
                "bic": 1.0,
                "merit": 1.0,
                "dof": 1.0,
                "dof_ratio": 1.0,
            }
        },
    ]

    with pytest.raises(AssertionError, match="fit parameter .* must be finite"):
        assert_success_response_contract("get_fit_powerspectrum_result", payload)


def test_fit_result_contract_rejects_boolean_parameter_fields():
    payload = [
        {"values": [{"index": 0, "name": "amplitude", "opt": True, "err": 0.1}]},
        {
            "values": {
                "deviance": 1.0,
                "aic": 1.0,
                "bic": 1.0,
                "merit": 1.0,
                "dof": 1.0,
                "dof_ratio": 1.0,
            }
        },
    ]

    with pytest.raises(AssertionError, match="fit parameter .* must be numeric"):
        assert_success_response_contract("get_fit_powerspectrum_result", payload)


def test_fit_result_contract_rejects_non_finite_statistics_fields():
    payload = [
        {"values": [{"index": 0, "name": "amplitude", "opt": 1.0, "err": 0.1}]},
        {
            "values": {
                "deviance": float("nan"),
                "aic": 1.0,
                "bic": 1.0,
                "merit": 1.0,
                "dof": 1.0,
                "dof_ratio": 1.0,
            }
        },
    ]

    with pytest.raises(AssertionError, match="fit statistics .* must be finite"):
        assert_success_response_contract("get_fit_powerspectrum_result", payload)


def test_fit_result_contract_rejects_non_finite_optional_statistics_fields():
    payload = [
        {"values": [{"index": 0, "name": "amplitude", "opt": 1.0, "err": 0.1}]},
        {
            "values": {
                "deviance": 1.0,
                "aic": 1.0,
                "bic": 1.0,
                "merit": 1.0,
                "dof": 1.0,
                "dof_ratio": 1.0,
                "sobs": float("inf"),
            }
        },
    ]

    with pytest.raises(AssertionError, match="fit statistics .* must be finite"):
        assert_success_response_contract("get_fit_powerspectrum_result", payload)


def test_fit_result_contract_rejects_boolean_statistics_fields():
    payload = [
        {"values": [{"index": 0, "name": "amplitude", "opt": 1.0, "err": 0.1}]},
        {
            "values": {
                "deviance": True,
                "aic": 1.0,
                "bic": 1.0,
                "merit": 1.0,
                "dof": 1.0,
                "dof_ratio": 1.0,
            }
        },
    ]

    with pytest.raises(AssertionError, match="fit statistics .* must be numeric"):
        assert_success_response_contract("get_fit_powerspectrum_result", payload)


def test_bulk_analysis_contract_rejects_non_string_filenames():
    payload = {
        "outdir": "/tmp/dave",
        "plot_configs": [
            {
                "plotId": "plot-1",
                "filenames": ["first.evt", 2],
            }
        ],
    }

    with pytest.raises(AssertionError):
        assert_success_response_contract("bulk_analisys", payload)


def test_bulk_analysis_contract_rejects_unexpected_top_level_fields():
    payload = {
        "outdir": "/tmp/dave",
        "plot_configs": [],
        "status": "complete",
    }

    with pytest.raises(AssertionError, match="response has unexpected fields"):
        assert_success_response_contract("bulk_analisys", payload)


def test_bulk_analysis_contract_rejects_empty_plot_config_results():
    payload = {
        "outdir": "/tmp/dave",
        "plot_configs": [],
    }

    with pytest.raises(AssertionError, match="plot_configs must not be empty"):
        assert_success_response_contract("bulk_analisys", payload)


def test_bulk_analysis_contract_rejects_unexpected_plot_config_fields():
    payload = {
        "outdir": "/tmp/dave",
        "plot_configs": [
            {
                "plotId": "plot-1",
                "filenames": ["first.evt"],
                "warnings": [],
            }
        ],
    }

    with pytest.raises(AssertionError, match="plot config has unexpected fields"):
        assert_success_response_contract("bulk_analisys", payload)


def test_bulk_analysis_contract_rejects_empty_plot_filenames():
    payload = {
        "outdir": "/tmp/dave",
        "plot_configs": [
            {
                "plotId": "plot-1",
                "filenames": [],
            }
        ],
    }

    with pytest.raises(AssertionError, match="plot config filenames must not be empty"):
        assert_success_response_contract("bulk_analisys", payload)


def test_bulk_analysis_contract_rejects_blank_outdir():
    payload = {
        "outdir": "   ",
        "plot_configs": [
            {
                "plotId": "plot-1",
                "filenames": ["first.evt"],
            }
        ],
    }

    with pytest.raises(AssertionError, match="outdir must not be blank"):
        assert_success_response_contract("bulk_analisys", payload)


def test_bulk_analysis_contract_rejects_blank_plot_ids():
    payload = {
        "outdir": "/tmp/dave",
        "plot_configs": [
            {
                "plotId": "",
                "filenames": ["first.evt"],
            }
        ],
    }

    with pytest.raises(AssertionError, match="plotId must not be blank"):
        assert_success_response_contract("bulk_analisys", payload)


def test_bulk_analysis_contract_rejects_blank_plot_filenames():
    payload = {
        "outdir": "/tmp/dave",
        "plot_configs": [
            {
                "plotId": "plot-1",
                "filenames": ["first.evt", "   "],
            }
        ],
    }

    with pytest.raises(AssertionError, match="plot config filenames must not be blank"):
        assert_success_response_contract("bulk_analisys", payload)


def test_filename_list_contract_rejects_empty_filenames():
    payload = ["event.evt", ""]

    with pytest.raises(AssertionError, match="filenames must not be empty"):
        assert_success_response_contract("upload", payload)


def test_filename_list_contract_rejects_blank_filenames():
    payload = ["event.evt", "   "]

    with pytest.raises(AssertionError, match="filenames must not be blank"):
        assert_success_response_contract("upload", payload)


def test_cache_key_string_contract_rejects_blank_cache_keys():
    with pytest.raises(AssertionError, match="cache key must not be blank"):
        assert_success_response_contract("append_file_to_dataset", "   ")


def test_plain_text_contract_rejects_blank_text():
    with pytest.raises(AssertionError, match="response text must not be blank"):
        assert_success_response_contract("set_config", "   ")


def test_sse_stream_contract_rejects_incomplete_initial_comment_event():
    payload = ": connected-but-not-a-complete-event\n\n"

    with pytest.raises(AssertionError, match="initial SSE comment event"):
        assert_success_response_contract("subscribe", payload)


def test_energy_channel_map_contract_rejects_non_finite_values():
    payload = [0.1, float("inf")]

    with pytest.raises(AssertionError, match="energy map values must be finite"):
        assert_success_response_contract("apply_rmf_file_to_dataset", payload)


def test_energy_channel_map_contract_rejects_empty_maps():
    with pytest.raises(AssertionError, match="energy map must not be empty"):
        assert_success_response_contract("apply_rmf_file_to_dataset", [])


def test_energy_channel_map_contract_rejects_non_numeric_values():
    payload = [0.1, "not-numeric"]

    with pytest.raises(AssertionError, match="energy map values must be numeric"):
        assert_success_response_contract("apply_rmf_file_to_dataset", payload)


def test_energy_channel_map_contract_rejects_boolean_values():
    payload = [0.1, True]

    with pytest.raises(AssertionError, match="energy map values must be numeric"):
        assert_success_response_contract("apply_rmf_file_to_dataset", payload)


def test_energy_channel_map_contract_rejects_decreasing_values():
    payload = [0.1, 0.3, 0.2]

    with pytest.raises(AssertionError, match="energy map values must be non-decreasing"):
        assert_success_response_contract("apply_rmf_file_to_dataset", payload)


def test_hdu_column_schema_contract_rejects_non_string_column_names():
    payload = {
        "EVENTS": {
            1: {"type": "float"},
        },
    }

    with pytest.raises(AssertionError, match="column name must be a string"):
        assert_success_response_contract("get_dataset_schema", payload)


def test_hdu_column_schema_contract_rejects_blank_column_names():
    payload = {
        "EVENTS": {
            "   ": {
                "id": "TIME",
                "count": 3,
                "min_value": 0.0,
                "max_value": 2.0,
            },
        },
    }

    with pytest.raises(AssertionError, match="column name must not be blank"):
        assert_success_response_contract("get_dataset_schema", payload)


def test_hdu_column_schema_contract_rejects_non_string_hdu_names():
    payload = {
        "EVENTS": {},
        1: {},
    }

    with pytest.raises(AssertionError, match="HDU name must be a string"):
        assert_success_response_contract("get_dataset_schema", payload)


def test_hdu_column_schema_contract_rejects_blank_hdu_names():
    payload = {
        "EVENTS": {},
        "   ": {},
    }

    with pytest.raises(AssertionError, match="HDU name must not be blank"):
        assert_success_response_contract("get_dataset_schema", payload)


def test_hdu_column_schema_contract_rejects_missing_column_schema_fields():
    payload = {
        "EVENTS": {
            "TIME": {
                "id": "TIME",
                "count": 3,
                "min_value": 0.0,
            },
        },
    }

    with pytest.raises(AssertionError, match="schema is missing required fields"):
        assert_success_response_contract("get_dataset_schema", payload)


def test_hdu_column_schema_contract_rejects_non_string_column_ids():
    payload = {
        "EVENTS": {
            "TIME": {
                "id": 1,
                "count": 3,
                "min_value": 0.0,
                "max_value": 2.0,
            },
        },
    }

    with pytest.raises(AssertionError, match="id must be a string"):
        assert_success_response_contract("get_dataset_schema", payload)


def test_hdu_column_schema_contract_rejects_mismatched_column_ids():
    payload = {
        "EVENTS": {
            "TIME": {
                "id": "PHA",
                "count": 3,
                "min_value": 0.0,
                "max_value": 2.0,
            },
        },
    }

    with pytest.raises(AssertionError, match="id must match column name"):
        assert_success_response_contract("get_dataset_schema", payload)


def test_hdu_column_schema_contract_rejects_non_finite_column_statistics():
    payload = {
        "EVENTS": {
            "TIME": {
                "id": "TIME",
                "count": 3,
                "min_value": 0.0,
                "max_value": float("nan"),
            },
        },
    }

    with pytest.raises(AssertionError, match="max_value must be finite numeric"):
        assert_success_response_contract("get_dataset_schema", payload)


def test_hdu_column_schema_contract_rejects_inverted_min_max_values():
    payload = {
        "EVENTS": {
            "TIME": {
                "id": "TIME",
                "count": 3,
                "min_value": 2.0,
                "max_value": 1.0,
            },
        },
    }

    with pytest.raises(AssertionError, match="min_value must be <= max_value"):
        assert_success_response_contract("get_dataset_schema", payload)


def test_hdu_column_schema_contract_rejects_non_integer_counts():
    payload = {
        "EVENTS": {
            "TIME": {
                "id": "TIME",
                "count": 3.5,
                "min_value": 0.0,
                "max_value": 2.0,
            },
        },
    }

    with pytest.raises(AssertionError, match="count must be an integer"):
        assert_success_response_contract("get_dataset_schema", payload)


def test_hdu_column_schema_contract_rejects_negative_counts():
    payload = {
        "EVENTS": {
            "TIME": {
                "id": "TIME",
                "count": -1,
                "min_value": 0.0,
                "max_value": 2.0,
            },
        },
    }

    with pytest.raises(AssertionError, match="count must be non-negative"):
        assert_success_response_contract("get_dataset_schema", payload)


def test_hdu_column_schema_contract_rejects_unexpected_column_schema_fields():
    payload = {
        "EVENTS": {
            "TIME": {
                "id": "TIME",
                "count": 3,
                "min_value": 0.0,
                "max_value": 2.0,
                "unit": "s",
            },
        },
    }

    with pytest.raises(AssertionError, match="schema has unexpected fields"):
        assert_success_response_contract("get_dataset_schema", payload)


def test_hdu_column_schema_contract_rejects_non_string_header_metadata_values():
    payload = {
        "EVENTS": {
            "HEADER": {"EXTNAME": 1},
            "HEADER_COMMENTS": {"EXTNAME": "extension name"},
            "TIME": {
                "id": "TIME",
                "count": 3,
                "min_value": 0.0,
                "max_value": 2.0,
            },
        },
    }

    with pytest.raises(AssertionError, match="header value must be a string"):
        assert_success_response_contract("get_dataset_schema", payload)


def test_hdu_column_schema_contract_rejects_blank_header_metadata_names():
    payload = {
        "EVENTS": {
            "HEADER": {"   ": "EVENTS"},
            "HEADER_COMMENTS": {"EXTNAME": "extension name"},
            "TIME": {
                "id": "TIME",
                "count": 3,
                "min_value": 0.0,
                "max_value": 2.0,
            },
        },
    }

    with pytest.raises(AssertionError, match="header name must not be blank"):
        assert_success_response_contract("get_dataset_schema", payload)


def test_hdu_column_schema_contract_allows_header_metadata_maps():
    payload = {
        "EVENTS": {
            "HEADER": {"EXTNAME": "EVENTS"},
            "HEADER_COMMENTS": {"EXTNAME": "extension name"},
            "TIME": {
                "id": "TIME",
                "count": 3,
                "min_value": 0.0,
                "max_value": 2.0,
            },
        },
    }

    assert_success_response_contract("get_dataset_schema", payload)


def test_hdu_header_map_contract_rejects_non_string_hdu_names():
    payload = {
        "EVENTS": {},
        "GTI": {},
        1: {},
    }

    with pytest.raises(AssertionError, match="HDU name must be a string"):
        assert_success_response_contract("get_dataset_header", payload)


def test_hdu_header_map_contract_rejects_blank_hdu_names():
    payload = {
        "EVENTS": {},
        "GTI": {},
        "   ": {},
    }

    with pytest.raises(AssertionError, match="HDU name must not be blank"):
        assert_success_response_contract("get_dataset_header", payload)


def test_hdu_header_map_contract_rejects_non_string_header_names():
    payload = {
        "EVENTS": {
            1: "value",
        },
        "GTI": {},
    }

    with pytest.raises(AssertionError, match="header name must be a string"):
        assert_success_response_contract("get_dataset_header", payload)


def test_hdu_header_map_contract_rejects_blank_header_names():
    payload = {
        "EVENTS": {
            "   ": "value",
        },
        "GTI": {},
    }

    with pytest.raises(AssertionError, match="header name must not be blank"):
        assert_success_response_contract("get_dataset_header", payload)


def test_hdu_header_map_contract_rejects_non_string_header_values():
    payload = {
        "EVENTS": {
            "EXTNAME": 1,
        },
        "GTI": {},
    }

    with pytest.raises(AssertionError, match="header value must be a string"):
        assert_success_response_contract("get_dataset_header", payload)


def test_error_response_contract_accepts_structured_validation_errors():
    payload = {
        "error": "Invalid numeric field 'dt': expected float",
        "code": "invalid_numeric_field",
        "location": "json",
        "fields": ["dt"],
        "expected_type": "float",
    }

    assert_error_response_contract(
        "invalid_numeric_field",
        400,
        payload,
        expected_fields=["dt"],
        expected_type="float",
    )


def test_error_response_contract_rejects_wrong_status():
    payload = {
        "error": "Invalid file or cache key",
        "code": "endpoint_error",
        "location": "endpoint",
        "fields": [],
    }

    with pytest.raises(AssertionError):
        assert_error_response_contract("endpoint_error", 200, payload)


def test_error_response_contract_rejects_unexpected_payload_keys():
    payload = {
        "error": "Invalid file or cache key",
        "code": "endpoint_error",
        "location": "endpoint",
        "fields": [],
        "traceback": "hidden",
    }

    with pytest.raises(AssertionError):
        assert_error_response_contract("endpoint_error", 400, payload)


def test_error_response_contract_rejects_non_string_fields():
    payload = {
        "error": "Invalid numeric field 'dt': expected float",
        "code": "invalid_numeric_field",
        "location": "json",
        "fields": ["dt", 1],
        "expected_type": "float",
    }

    with pytest.raises(AssertionError, match="error fields must be strings"):
        assert_error_response_contract("invalid_numeric_field", 400, payload)


def test_error_response_contract_rejects_blank_error_messages():
    payload = {
        "error": "   ",
        "code": "invalid_numeric_field",
        "location": "json",
        "fields": ["dt"],
        "expected_type": "float",
    }

    with pytest.raises(AssertionError, match="error message must not be blank"):
        assert_error_response_contract("invalid_numeric_field", 400, payload)


def test_error_response_contract_rejects_blank_fields():
    payload = {
        "error": "Invalid numeric field 'dt': expected float",
        "code": "invalid_numeric_field",
        "location": "json",
        "fields": ["dt", "   "],
        "expected_type": "float",
    }

    with pytest.raises(AssertionError, match="error fields must not be blank"):
        assert_error_response_contract("invalid_numeric_field", 400, payload)


def test_error_response_contract_rejects_non_string_expected_type():
    payload = {
        "error": "Invalid numeric field 'dt': expected float",
        "code": "invalid_numeric_field",
        "location": "json",
        "fields": ["dt"],
        "expected_type": 1,
    }

    with pytest.raises(AssertionError, match="expected_type must be a string"):
        assert_error_response_contract("invalid_numeric_field", 400, payload)


def test_error_response_contract_rejects_blank_expected_type():
    payload = {
        "error": "Invalid numeric field 'dt': expected float",
        "code": "invalid_numeric_field",
        "location": "json",
        "fields": ["dt"],
        "expected_type": "   ",
    }

    with pytest.raises(AssertionError, match="expected_type must not be blank"):
        assert_error_response_contract("invalid_numeric_field", 400, payload)
