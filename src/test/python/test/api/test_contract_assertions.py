import pytest

from test.api.contract_assertions import assert_success_response_contract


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
        {"values": []},
        {"values": []},
        {"values": []},
        {"values": []},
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


def test_fit_result_contract_allows_statistics_object():
    payload = [
        {"values": [{"name": "amplitude", "opt": 1.0}]},
        {"values": {"merit": 1.0, "dof": 1.0}},
    ]

    assert_success_response_contract("get_fit_powerspectrum_result", payload)
