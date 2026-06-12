import json
import math
import os
from io import BytesIO

import pytest

import server
import utils.dataset_cache as DsCache
from test.api.api_fixture import (
    append_file_payload,
    bootstrap_results_payload,
    bulk_analysis_payload,
    covariance_spectrum_payload,
    cross_spectrum_payload,
    divided_lightcurves_from_colors_payload,
    divided_lightcurve_dataset_payload,
    dynamical_spectrum_payload,
    fit_lomb_scargle_payload,
    fit_powerspectrum_payload,
    get_test_client,
    intermediate_files_payload,
    joined_lightcurves_payload,
    lightcurve_payload,
    local_event_file,
    local_lightcurve_file,
    lomb_scargle_payload,
    phase_lag_spectrum_payload,
    phaseogram_payload,
    plot_data_payload,
    plot_data_from_models_payload,
    power_density_spectrum_payload,
    pulse_search_payload,
    rms_spectrum_payload,
    rms_vs_countrate_payload,
    server_config_payload,
    write_minimal_rmf_file,
)
from test.api.contract_assertions import assert_error_response_contract, assert_success_response_contract
from config import CONFIG
from server import create_app


def assert_endpoint_error(response, message):
    body = json.loads(response.get_data(as_text=True))

    assert_error_response_contract(
        "endpoint_error",
        response.status_code,
        body,
        expected_error=message,
        expected_fields=[],
    )


def assert_engine_error(response, message):
    body = json.loads(response.get_data(as_text=True))

    assert_error_response_contract(
        "engine_error",
        response.status_code,
        body,
        expected_error=message,
        expected_fields=[],
    )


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


def apply_minimal_rmf_to_events(client, tmp_path, monkeypatch):
    DsCache.clear()
    monkeypatch.setattr(server, "UPLOADS_TARGET", str(tmp_path))
    rmf_path = write_minimal_rmf_file(tmp_path / "minimal.rmf")

    response = client.get(
        "/apply_rmf_file_to_dataset",
        query_string={
            "filename": local_event_file(),
            "rmf_filename": rmf_path.name,
            "column": "PHA",
        },
    )

    assert response.status_code == 200
    body = json.loads(response.get_data(as_text=True))
    assert_success_response_contract("apply_rmf_file_to_dataset", body)
    return body


def test_create_app_returns_flask_app():
    app = create_app()
    assert app.name == "dave_srv"


def test_make_flask_app_uses_configured_script_directory():
    app = server.make_flask_app(scripts_directory="/tmp/dave-script")

    assert app.template_folder == "/tmp/dave-script/../resources/templates"
    assert app.static_folder == "/tmp/dave-script/../resources/static"


def test_resolve_resource_paths_uses_configured_script_directory():
    assert server.resolve_resource_paths("/tmp/dave-script") == (
        "/tmp/dave-script/../resources/templates",
        "/tmp/dave-script/../resources/static",
    )


def test_resolve_resource_paths_uses_default_script_directory():
    assert server.resolve_resource_paths() == (
        os.path.join(server.scriptdir, "../resources/templates"),
        os.path.join(server.scriptdir, "../resources/static"),
    )


def test_create_app_accepts_configured_script_directory():
    app = create_app(testing=True, scripts_directory="/tmp/dave-script")
    client = app.test_client()

    assert app.template_folder == "/tmp/dave-script/../resources/templates"
    assert app.static_folder == "/tmp/dave-script/../resources/static"
    response = client.get("/get_dataset_schema")

    assert_request_validation_error(
        response,
        "missing_query_parameter",
        "Missing query parameter(s): filename",
        expected_fields=["filename"],
    )


def test_create_app_returns_isolated_flask_instances():
    first_app = create_app(testing=True, config={"DAVE_TEST_MARKER": "first"})
    second_app = create_app(testing=False, config={"DAVE_TEST_MARKER": "second"})

    assert first_app is not second_app
    assert first_app is not server.app
    assert second_app is not server.app
    assert first_app.name == "dave_srv"
    assert second_app.name == "dave_srv"
    assert first_app.config["TESTING"] is True
    assert second_app.config["TESTING"] is False
    assert first_app.config["DAVE_TEST_MARKER"] == "first"
    assert second_app.config["DAVE_TEST_MARKER"] == "second"
    assert "DAVE_TEST_MARKER" not in server.app.config


def test_create_app_isolated_instance_registers_routes_and_json_errors():
    app = create_app(testing=True)
    client = app.test_client()

    response = client.get("/get_dataset_schema")

    assert_request_validation_error(
        response,
        "missing_query_parameter",
        "Missing query parameter(s): filename",
        expected_fields=["filename"],
    )


def test_parse_server_args_returns_import_safe_defaults():
    assert server.parse_server_args(()) == (".", server.APP_ROOT, 5000, "0")
    assert server.parse_server_args(["server.py"]) == (".", server.APP_ROOT, 5000, "0")


def test_parse_server_args_reads_script_entrypoint_values():
    assert server.parse_server_args([
        "server.py",
        "/tmp/dave-logs",
        "/tmp/dave-script",
        "6789",
        "build-42",
    ]) == ("/tmp/dave-logs", "/tmp/dave-script", 6789, "build-42")


def test_parse_server_args_ignores_empty_legacy_values():
    assert server.parse_server_args([
        "server.py",
        "",
        "",
        "",
        "",
    ]) == (".", server.APP_ROOT, 5000, "0")


def test_parse_server_port_accepts_valid_port_strings():
    assert server.parse_server_port("1") == 1
    assert server.parse_server_port("5000") == 5000
    assert server.parse_server_port("65535") == 65535


@pytest.mark.parametrize("port_value", ("not-a-port", "0", "65536", None))
def test_parse_server_port_rejects_invalid_ports(port_value):
    with pytest.raises(ValueError) as exc_info:
        server.parse_server_port(port_value)

    assert str(exc_info.value) == "Invalid server port: %s" % port_value


def test_parse_server_args_rejects_invalid_port_values():
    with pytest.raises(ValueError) as exc_info:
        server.parse_server_args(["server.py", "", "", "not-a-port"])

    assert str(exc_info.value) == "Invalid server port: not-a-port"


def test_configure_server_logging_uses_log_and_template_paths(monkeypatch):
    calls = []

    def basic_config(**kwargs):
        calls.append(("basicConfig", kwargs))

    def info(message):
        calls.append(("info", message))

    monkeypatch.setattr(server.logging, "basicConfig", basic_config)
    monkeypatch.setattr(server.logging, "info", info)

    logs_path, templates_path = server.configure_server_logging(
        "/tmp/dave-logs",
        "/tmp/dave-script",
    )

    assert logs_path == "/tmp/dave-logs/flaskserver.log"
    assert templates_path == "/tmp/dave-script/../resources/templates"
    assert calls == [
        ("basicConfig", {"filename": logs_path, "level": server.logging.DEBUG}),
        ("info", "Logs file is " + logs_path),
        ("info", "Templates dir is " + templates_path),
    ]


def test_resolve_uploads_target_uses_default_app_root():
    assert server.resolve_uploads_target() == os.path.join(
        server.APP_ROOT,
        "uploadeddataset",
    )
    assert server.UPLOADS_TARGET == server.resolve_uploads_target()


def test_resolve_uploads_target_accepts_custom_app_root():
    assert server.resolve_uploads_target("/tmp/dave-app") == os.path.join(
        "/tmp/dave-app",
        "uploadeddataset",
    )


def test_run_server_starts_gevent_and_flask_app(monkeypatch):
    calls = []

    class FakeApp(object):
        def run(self, **kwargs):
            calls.append(("run", kwargs))
            return "ran"

    fake_app = FakeApp()

    def start(port, flask_app):
        calls.append(("start", port, flask_app))

    monkeypatch.setattr(server.GeHelper, "start", start)
    monkeypatch.setattr(server, "server_port", 6789)
    monkeypatch.setattr(CONFIG, "DEBUG_MODE", True)

    result = server.run_server(fake_app)

    assert result == "ran"
    assert calls == [
        ("start", 6789, fake_app),
        ("run", {"debug": True, "threaded": True}),
    ]


def test_run_server_accepts_explicit_port_and_debug(monkeypatch):
    calls = []

    class FakeApp(object):
        def run(self, **kwargs):
            calls.append(("run", kwargs))
            return "ran"

    fake_app = FakeApp()

    def start(port, flask_app):
        calls.append(("start", port, flask_app))

    monkeypatch.setattr(server.GeHelper, "start", start)
    monkeypatch.setattr(server, "server_port", 6789)
    monkeypatch.setattr(CONFIG, "DEBUG_MODE", True)

    result = server.run_server(fake_app, port=4321, debug=False)

    assert result == "ran"
    assert calls == [
        ("start", 4321, fake_app),
        ("run", {"debug": False, "threaded": True}),
    ]


def test_http_error_handler_returns_json_when_primary_response_fails(monkeypatch):
    app = create_app(testing=True)

    def failing_json_response(payload, status=200):
        raise RuntimeError("response serialization failed")

    monkeypatch.setattr(server, "json_response", failing_json_response)

    with app.app_context():
        response = server.http_error_handler(RuntimeError("original failure"))

    assert response.status_code == 500
    assert response.mimetype == "application/json"
    assert json.loads(response.get_data(as_text=True)) == {
        "error": "Internal server error",
    }


def test_clear_cache_route():
    client = get_test_client()

    response = client.post("/clear_cache")
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert_success_response_contract("clear_cache", body)
    assert body == ""


def test_clear_cache_route_accepts_frontend_json_null_body():
    client = get_test_client()

    response = client.post("/clear_cache", data="null", content_type="application/json")
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert_success_response_contract("clear_cache", body)
    assert body == ""


def test_clear_cache_route_rejects_non_null_json_body():
    client = get_test_client()

    response = client.post("/clear_cache", json={})

    assert_request_validation_error(
        response,
        "expected_json_null",
        "Expected JSON null request body",
    )


def test_upload_route_stores_file_and_returns_uploaded_filenames(tmp_path, monkeypatch):
    client = get_test_client()
    monkeypatch.setattr(server, "UPLOADS_TARGET", str(tmp_path))

    response = client.post(
        "/upload",
        data={"file": (BytesIO(b"TIME RATE\n1 2\n"), "uploaded.txt")},
        content_type="multipart/form-data",
    )
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("upload", body)
    assert body == ["uploaded.txt"]
    assert (tmp_path / "uploaded.txt").read_text() == "TIME RATE\n1 2\n"
    with client.session_transaction() as session:
        assert session["uploaded_filenames"] == ["uploaded.txt"]


def test_upload_route_uses_validated_form_files(monkeypatch):
    client = get_test_client()
    uploaded_files = object()
    calls = []

    class ValidatedFiles(object):
        def getlist(self, key):
            calls.append(("getlist", key))
            return uploaded_files

    def require_form_files(endpoint_name):
        calls.append(("require", endpoint_name))
        return ValidatedFiles()

    def upload(files, uploads_target):
        calls.append(("upload", files, uploads_target))
        return '["validated.txt"]'

    monkeypatch.setattr(server, "require_route_form_files", require_form_files)
    monkeypatch.setattr(server.DaveEndpoint, "upload", upload)
    monkeypatch.setattr(server, "UPLOADS_TARGET", "validated-target")

    response = client.post(
        "/upload",
        data={"file": (BytesIO(b"TIME RATE\n1 2\n"), "request-file.txt")},
        content_type="multipart/form-data",
    )

    assert response.status_code == 200
    assert json.loads(response.get_data(as_text=True)) == ["validated.txt"]
    assert calls == [
        ("require", "upload"),
        ("getlist", "file"),
        ("upload", uploaded_files, "validated-target"),
    ]


def test_set_config_route_updates_server_config_and_returns_summary(monkeypatch):
    client = get_test_client()
    config_attrs = (
        "IS_LOCAL_SERVER",
        "LOG_TO_SERVER_ENABLED",
        "LOG_LEVEL",
        "MAX_PLOT_POINTS",
        "TIME_COLUMN",
        "EVENTS_STRING",
        "GTI_STRING",
        "FRACEXP_LIMIT",
        "PRECISION",
    )
    for attr in config_attrs:
        monkeypatch.setattr(CONFIG, attr, getattr(CONFIG, attr))

    response = client.post(
        "/set_config",
        json=server_config_payload(
            IS_LOCAL_SERVER=False,
            LOG_TO_SERVER_ENABLED=False,
            LOG_LEVEL="2",
            MAX_PLOT_POINTS="321",
            TIME_COLUMN="MET",
            EVENTS_STRING="EVENTS,CUSTOM_EVENTS",
            GTI_STRING="GTI,CUSTOM_GTI",
            FRACEXP_LIMIT="0.25",
            SERVER_DATA_PRECISION="5",
        ),
    )
    body = response.get_data(as_text=True)

    assert response.status_code == 200
    assert_success_response_contract("set_config", body)
    assert "IS_LOCAL_SERVER: False" in body
    assert "MAX_PLOT_POINTS: 321" in body
    assert "PRECISION: 5" in body
    assert "TIME_COLUMN: MET" in body
    assert CONFIG.IS_LOCAL_SERVER is False
    assert CONFIG.LOG_TO_SERVER_ENABLED is False
    assert CONFIG.LOG_LEVEL == 2
    assert CONFIG.MAX_PLOT_POINTS == 321
    assert CONFIG.TIME_COLUMN == "MET"
    assert CONFIG.EVENTS_STRING == "EVENTS,CUSTOM_EVENTS"
    assert CONFIG.GTI_STRING == "GTI,CUSTOM_GTI"
    assert CONFIG.FRACEXP_LIMIT == 0.25
    assert CONFIG.PRECISION == 5


def test_root_route_renders_application_shell():
    client = get_test_client()

    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.content_type


def test_shutdown_route_reports_unavailable_server_shutdown_hook():
    client = get_test_client()

    response = client.get("/shutdown")

    assert response.status_code == 503
    assert response.get_data(as_text=True) == "Server shutdown unavailable"


def test_shutdown_server_calls_werkzeug_shutdown_hook():
    app = create_app(testing=True)
    calls = []

    with app.test_request_context(
            "/shutdown",
            environ_base={"werkzeug.server.shutdown": lambda: calls.append("shutdown")}):
        assert server.shutdown_server() is True

    assert calls == ["shutdown"]


def test_get_dataset_schema_for_local_events_file():
    client = get_test_client()

    response = client.get("/get_dataset_schema", query_string={"filename": local_event_file()})
    payload = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("get_dataset_schema", payload)
    assert "EVENTS" in payload
    assert payload["EVENTS"]["TIME"]["count"] > 0
    assert payload["EVENTS"]["PHA"]["count"] > 0


def test_get_dataset_schema_reports_invalid_file():
    client = get_test_client()

    response = client.get("/get_dataset_schema", query_string={"filename": "/no/such/file.evt"})

    assert_endpoint_error(response, "Invalid file or cache key, filename: /no/such/file.evt")


def test_get_dataset_header_for_local_events_file():
    client = get_test_client()

    response = client.get("/get_dataset_header", query_string={"filename": local_event_file()})
    payload = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("get_dataset_header", payload)
    assert "EVENTS" in payload
    assert "GTI" in payload
    assert payload["EVENTS"]["EXTNAME"] == "EVENTS"
    assert payload["EVENTS"]["TTYPE1"] == "TIME"
    assert payload["EVENTS"]["TTYPE2"] == "PHA"
    assert isinstance(payload["GTI"], dict)


def test_get_dataset_header_reports_invalid_file():
    client = get_test_client()

    response = client.get("/get_dataset_header", query_string={"filename": "/no/such/file.evt"})

    assert_endpoint_error(response, "Invalid file or cache key, filename: /no/such/file.evt")


def test_apply_rmf_file_to_dataset_returns_energy_channel_map(tmp_path, monkeypatch):
    client = get_test_client()
    body = apply_minimal_rmf_to_events(client, tmp_path, monkeypatch)

    assert len(body) == 1024
    assert_success_response_contract("apply_rmf_file_to_dataset", body)
    assert body[:5] == [0.5, 1.5, 2.5, 3.5, 4.5]
    assert body[-1] == 1023.5

    DsCache.clear()


def test_get_plot_data_for_local_events_file():
    client = get_test_client()

    response = client.post("/get_plot_data", json=plot_data_payload())
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("get_plot_data", body)
    assert len(body) == 5
    assert [sorted(item.keys()) for item in body] == [
        ["error_values", "values"],
        ["error_values", "values"],
        ["error_values", "values"],
        ["error_values", "values"],
        ["values"],
    ]
    assert len(body[0]["values"]) == 999
    assert len(body[1]["values"]) == 999
    assert len(body[2]["values"]) == 1
    assert len(body[3]["values"]) == 1
    assert len(body[4]["values"]) == 999
    assert body[0]["values"][0] == 0.0
    assert isinstance(body[1]["values"][0], int)
    assert body[2]["values"][0] < body[3]["values"][0]


def test_append_file_to_dataset_returns_cached_dataset_key():
    client = get_test_client()
    DsCache.clear()

    response = client.post("/append_file_to_dataset", json=append_file_payload())
    cache_key = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("append_file_to_dataset", cache_key)
    assert isinstance(cache_key, str)
    assert cache_key
    assert DsCache.contains(cache_key)

    DsCache.remove(cache_key)


def test_append_file_to_dataset_reports_incompatible_inputs():
    client = get_test_client()
    DsCache.clear()

    response = client.post(
        "/append_file_to_dataset",
        json=append_file_payload(filename=local_event_file(), nextfile=local_lightcurve_file()),
    )

    assert_endpoint_error(response, "Could not append file to dataset")


def test_get_plot_data_reports_invalid_source_file():
    client = get_test_client()

    response = client.post("/get_plot_data", json=plot_data_payload(filename="/no/such/file.evt"))

    assert_endpoint_error(response, "Invalid file or cache key for source data")


def test_get_plot_data_reports_engine_configuration_error():
    client = get_test_client()
    payload = plot_data_payload()
    payload["axis"] = payload["axis"][:1]

    response = client.post("/get_plot_data", json=payload)

    assert_engine_error(response, "Wrong number of axis")


def test_get_lightcurve_for_local_events_file():
    client = get_test_client()

    response = client.post("/get_lightcurve", json=lightcurve_payload())
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("get_lightcurve", body)
    assert len(body) == 23
    assert [sorted(item.keys()) for item in body] == [["values"]] * 23
    assert [len(item["values"]) for item in body[:7]] == [64, 64, 64, 1, 1, 64, 64]
    assert [len(item["values"]) for item in body[7:]] == [0] * 16
    assert body[0]["values"][:3] == [7.763644, 23.763644, 39.763644]
    assert body[1]["values"][:3] == [1.125, 0.9375, 0.625]
    assert body[2]["values"][:3] == [0.297622, 0.274629, 0.230489]
    assert body[3]["values"][0] < body[4]["values"][0]


def test_get_lightcurve_reports_invalid_source_file():
    client = get_test_client()

    response = client.post("/get_lightcurve", json=lightcurve_payload(filename="/no/such/file.evt"))

    assert_endpoint_error(response, "Invalid file or cache key for source data")


def test_get_power_density_spectrum_for_local_events_file():
    client = get_test_client()

    response = client.post("/get_power_density_spectrum", json=power_density_spectrum_payload())
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("get_power_density_spectrum", body)
    assert len(body) == 4
    assert [sorted(item.keys()) for item in body] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
    ]
    assert len(body[0]["values"]) == 31
    assert len(body[1]["values"]) == 31
    assert len(body[1]["error_values"]) == 31
    assert body[0]["values"][:5] == [0.000977, 0.001953, 0.00293, 0.003906, 0.004883]
    assert body[1]["values"][:5] == [0.085039, 3.642005, 1.243192, 0.046123, 0.601292]
    assert body[1]["error_values"][:5] == body[1]["values"][:5]
    assert body[2]["values"] == [1024.0]
    assert body[3]["values"] == [""]


def test_get_power_density_spectrum_reports_invalid_source_file():
    client = get_test_client()

    response = client.post(
        "/get_power_density_spectrum",
        json=power_density_spectrum_payload(filename="/no/such/file.evt"))

    assert_endpoint_error(response, "Invalid file or cache key for source data")


def test_get_fit_powerspectrum_result_for_local_events_file():
    client = get_test_client()

    response = client.post(
        "/get_fit_powerspectrum_result",
        json=fit_powerspectrum_payload(),
    )
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("get_fit_powerspectrum_result", body)
    assert len(body) == 2
    assert [sorted(item.keys()) for item in body] == [["values"], ["values"]]
    fit_parameter = body[0]["values"][0]
    assert fit_parameter["index"] == 0
    assert fit_parameter["name"] == "amplitude"
    assert fit_parameter["opt"] == pytest.approx(1.4444766, rel=1e-6)
    assert fit_parameter["err"] == pytest.approx(0.2594, rel=1e-3)
    assert body[1]["values"]["dof"] == 30.0
    assert body[1]["values"]["deviance"] == pytest.approx(84.800322, rel=1e-6)
    assert body[1]["values"]["aic"] == pytest.approx(44.400161, rel=1e-6)
    assert body[1]["values"]["bic"] == pytest.approx(45.834148, rel=1e-6)
    assert body[1]["values"]["merit"] == pytest.approx(36.669592, rel=1e-6)
    assert body[1]["values"]["dof_ratio"] == pytest.approx(1.22232, rel=1e-6)


def test_get_fit_powerspectrum_result_passes_missing_optional_values_as_none(monkeypatch):
    client = get_test_client()
    captured = []

    def get_fit_powerspectrum_result(*args):
        captured.append(args)
        return '{"ok": true}'

    monkeypatch.setattr(
        server.DaveEndpoint,
        "get_fit_powerspectrum_result",
        get_fit_powerspectrum_result,
    )

    response = client.post(
        "/get_fit_powerspectrum_result",
        json=fit_powerspectrum_payload(),
    )

    assert response.status_code == 200
    assert json.loads(response.get_data(as_text=True)) == {"ok": True}
    assert captured
    assert captured[0][-2:] == (None, None)


def test_get_bootstrap_results_for_local_events_file():
    client = get_test_client()

    with pytest.warns(UserWarning):
        response = client.post(
            "/get_bootstrap_results",
            json=bootstrap_results_payload(),
        )
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("get_bootstrap_results", body)
    assert len(body) == 3
    assert [sorted(item.keys()) for item in body] == [["values"], ["values"], ["values"]]

    param_errors = body[0]["values"]
    assert param_errors[0]["index"] == 0
    assert param_errors[0]["name"] == "amplitude"
    assert len(param_errors[0]["err"]) == 1
    assert math.isfinite(param_errors[0]["err"][0])
    assert param_errors[0]["err"][0] >= 0

    assert len(body[1]["values"]) == 511
    assert len(body[2]["values"]) == 511
    assert all(math.isfinite(value) for value in body[1]["values"])
    assert all(math.isfinite(value) for value in body[2]["values"])


def test_get_dynamical_spectrum_for_local_events_file():
    client = get_test_client()

    response = client.post("/get_dynamical_spectrum", json=dynamical_spectrum_payload())
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("get_dynamical_spectrum", body)
    assert len(body) == 5
    assert [sorted(item.keys()) for item in body] == [["values"]] * 5
    assert body[0]["values"] == [0.007812, 0.015625]
    assert len(body[1]["values"]) == 8
    assert [len(power["values"]) for power in body[1]["values"]] == [2] * 8
    assert body[1]["values"][0]["values"] == [7.505854, 1.041041]
    assert body[1]["values"][1]["values"] == [0.230192, 2.002002]
    assert body[2]["values"][:3] == [63.763644, 191.763644, 319.763644]
    assert len(body[2]["values"]) == 8
    assert body[3]["values"] == [1024.0]
    assert body[4]["values"] == ["@WARN@GTIs obtained by splitting with segment length"]


def test_get_dynamical_spectrum_reports_invalid_source_file():
    client = get_test_client()

    response = client.post(
        "/get_dynamical_spectrum",
        json=dynamical_spectrum_payload(filename="/no/such/file.evt"))

    assert_endpoint_error(response, "Invalid file or cache key for source data")


def test_get_cross_spectrum_for_local_events_file():
    client = get_test_client()

    with pytest.warns(UserWarning, match="n_ave is below 30"):
        with pytest.warns(RuntimeWarning, match="invalid value encountered in sqrt"):
            response = client.post("/get_cross_spectrum", json=cross_spectrum_payload())
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("get_cross_spectrum", body)
    assert len(body) == 6
    assert [sorted(item.keys()) for item in body] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    assert len(body[0]["values"]) == 31
    assert len(body[1]["values"]) == 31
    assert len(body[1]["error_values"]) == 31
    assert body[0]["values"][:5] == [0.000977, 0.001953, 0.00293, 0.003906, 0.004883]
    assert body[1]["values"][:5] == [0.085039, 3.642005, 1.243192, 0.046123, 0.601292]
    assert body[2]["values"] == [[0.0] * 31, []]
    assert body[3]["values"] == [[1.0] * 31, []]
    assert body[4]["values"] == [1024.0, 1024.0]
    assert body[5]["values"] == []


def test_get_cross_spectrum_reports_invalid_source_file_1():
    client = get_test_client()

    response = client.post(
        "/get_cross_spectrum",
        json=cross_spectrum_payload(filename1="/no/such/file.evt"))

    assert_endpoint_error(response, "Invalid file or cache key for source data 1")


def test_get_cross_spectrum_reports_invalid_source_file_2():
    client = get_test_client()

    response = client.post(
        "/get_cross_spectrum",
        json=cross_spectrum_payload(filename2="/no/such/file.evt"))

    assert_endpoint_error(response, "Invalid file or cache key for source data 2")


def test_get_covariance_spectrum_for_rmf_enriched_events_file(tmp_path, monkeypatch):
    client = get_test_client()
    apply_minimal_rmf_to_events(client, tmp_path, monkeypatch)

    response = client.post(
        "/get_covariance_spectrum",
        json=covariance_spectrum_payload(),
    )
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("get_covariance_spectrum", body)
    assert len(body) == 2
    assert [sorted(item.keys()) for item in body] == [
        ["values"],
        ["error_values", "values"],
    ]
    assert body[0]["values"] == [128.0, 384.0, 640.0, 896.0]
    assert body[1]["values"] == [-8.161568, -6.386417, -6.321365, -6.514097]
    assert body[1]["error_values"] == [0.376363, 0.334059, 0.323344, 0.356999]

    DsCache.clear()


def test_get_phase_lag_spectrum_for_rmf_enriched_events_file(tmp_path, monkeypatch):
    client = get_test_client()
    apply_minimal_rmf_to_events(client, tmp_path, monkeypatch)

    with pytest.warns(UserWarning, match="n_ave is below 30"):
        response = client.post(
            "/get_phase_lag_spectrum",
            json=phase_lag_spectrum_payload(),
        )
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("get_phase_lag_spectrum", body)
    assert len(body) == 5
    assert [sorted(item.keys()) for item in body] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    assert body[0]["values"] == [128.0, 384.0, 640.0, 896.0]
    assert body[1]["values"] == [-2.34479, 5.243186, 10.434092, -11.959425]
    assert body[1]["error_values"] == [5.499072, 8.552146, 7.531247, 8.706442]
    assert body[2]["values"] == [1023.351532]
    assert body[3]["values"] == []
    assert body[4]["values"] == [0.001, 0.02]

    DsCache.clear()


def test_get_rms_spectrum_for_rmf_enriched_events_file(tmp_path, monkeypatch):
    client = get_test_client()
    apply_minimal_rmf_to_events(client, tmp_path, monkeypatch)

    with pytest.warns(UserWarning, match="All power spectral bins have M<30"):
        response = client.post(
            "/get_rms_spectrum",
            json=rms_spectrum_payload(),
        )
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("get_rms_spectrum", body)
    assert len(body) == 6
    assert [sorted(item.keys()) for item in body] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    assert body[0]["values"] == [128.0, 384.0, 640.0, 896.0]
    assert body[1]["values"] == [0.326721, 0.456392, 0.386634, 0.39303]
    assert body[1]["error_values"] == [0.046023, 0.073734, 0.05607, 0.061023]
    assert body[2]["values"] == [1023.351532]
    assert body[3]["values"] == []
    assert body[4]["values"] == [0.001, 0.02]
    assert math.isfinite(body[5]["values"])
    assert body[5]["values"] > 0

    DsCache.clear()


def test_get_rms_vs_countrate_for_rmf_enriched_events_file(tmp_path, monkeypatch):
    client = get_test_client()
    apply_minimal_rmf_to_events(client, tmp_path, monkeypatch)

    with pytest.warns(UserWarning, match="All power spectral bins have M<30"):
        response = client.post(
            "/get_rms_vs_countrate",
            json=rms_vs_countrate_payload(),
        )
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("get_rms_vs_countrate", body)
    assert len(body) == 6
    assert [sorted(item.keys()) for item in body] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    assert body[0]["values"] == [0.908333, 0.9625, 1.016667, 1.033333]
    assert body[1]["values"] == [0.102159, 0.213864, 0.098627, 0.120429]
    assert body[1]["error_values"] == [0.031693, 0.054498, 0.032516, 0.036003]
    assert body[2]["values"] == [1023.351532]
    assert body[3]["values"] == []
    assert body[4]["values"] == [0.001, 0.02]
    assert math.isfinite(body[5]["values"])
    assert body[5]["values"] > 0

    DsCache.clear()


def test_get_lomb_scargle_results_for_local_events_file():
    client = get_test_client()

    response = client.post("/get_lomb_scargle_results", json=lomb_scargle_payload())
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("get_lomb_scargle_results", body)
    assert len(body) == 4
    assert [sorted(item.keys()) for item in body] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
    ]
    assert len(body[0]["values"]) == 20
    assert len(body[1]["values"]) == 20
    assert body[1]["error_values"] == []
    assert body[0]["values"][:5] == [0.001, 0.001992, 0.002984, 0.003976, 0.004968]
    assert body[1]["values"][:5] == [0.002348, 0.078206, 0.029882, 0.003212, 0.01129]
    assert body[2]["values"] == [1024.0]
    assert body[3]["values"] == [""]


def test_get_fit_lomb_scargle_result_for_local_events_file():
    client = get_test_client()

    response = client.post(
        "/get_fit_lomb_scargle_result",
        json=fit_lomb_scargle_payload(),
    )
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("get_fit_lomb_scargle_result", body)
    assert len(body) == 2
    assert [sorted(item.keys()) for item in body] == [["values"], ["values"]]
    fit_parameter = body[0]["values"][0]
    assert fit_parameter["index"] == 0
    assert fit_parameter["name"] == "amplitude"
    assert math.isfinite(fit_parameter["opt"])
    assert math.isfinite(fit_parameter["err"])

    statistics = body[1]["values"]
    assert set(statistics) == {
        "deviance",
        "aic",
        "bic",
        "merit",
        "dof",
        "dof_ratio",
        "sobs",
        "sexp",
        "ssd",
    }
    assert statistics["dof"] == 4.0
    assert statistics["sexp"] == 10.0
    assert statistics["ssd"] == pytest.approx(4.472136, rel=1e-6)
    for value in statistics.values():
        assert math.isfinite(value)


def test_get_pulse_search_for_local_events_file():
    client = get_test_client()

    response = client.post("/get_pulse_search", json=pulse_search_payload())
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("get_pulse_search", body)
    assert len(body) == 4
    assert [sorted(item.keys()) for item in body] == [["values"]] * 4
    assert len(body[0]["values"]) == 20
    assert len(body[1]["values"]) == 20
    assert body[0]["values"][:5] == [0.001, 0.001977, 0.002954, 0.003932, 0.004909]
    assert body[1]["values"][:5] == [2.751628, 2.080633, 2.802835, 1.970652, 1.71717]
    assert body[2]["values"] == []
    assert body[3]["values"] == []


def test_get_phaseogram_for_local_events_file():
    client = get_test_client()

    response = client.post("/get_phaseogram", json=phaseogram_payload())
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("get_phaseogram", body)
    assert len(body) == 6
    assert [sorted(item.keys()) for item in body] == [["values"]] * 6
    assert len(body[0]["values"]) == 8
    assert [len(row) for row in body[0]["values"]] == [32] * 8
    assert body[0]["values"][0][:5] == [12.0, 13.0, 13.0, 17.0, 10.0]
    assert body[1]["values"][:5] == [0.0, 0.0625, 0.125, 0.1875, 0.25]
    assert body[2]["values"][:3] == [0.0, 127.918941, 255.837883]
    assert body[3]["values"][:5] == [0.03125, 0.09375, 0.15625, 0.21875, 0.28125]
    assert body[4]["values"][:5] == [246.0, 250.0, 270.0, 244.0, 224.0]
    assert body[5]["values"] == [233.957096, 266.574591]


def test_get_divided_lightcurves_from_colors_for_local_events_file():
    client = get_test_client()

    response = client.post(
        "/get_divided_lightcurves_from_colors",
        json=divided_lightcurves_from_colors_payload(),
    )
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("get_divided_lightcurves_from_colors", body)
    assert len(body) == 5
    assert [sorted(item.keys()) for item in body] == [
        ["error_values", "values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    assert [len(item["values"]) for item in body] == [64, 64, 64, 1, 1]
    assert [len(item["error_values"]) for item in body[:2]] == [64, 64]
    assert body[0]["values"][:5] == [1.125, 0.9375, 0.625, 0.5625, 0.75]
    assert body[0]["error_values"][:5] == [0.297622, 0.274629, 0.230489, 0.220427, 0.249221]
    assert body[1]["values"][:5] == [1.2, 0.666667, 0.2, 3.0, 0.0]
    assert body[1]["error_values"][:5] == [1.261417, 0.754401, 0.423521, 6.965604, 0.115064]
    assert body[2]["values"][:3] == [7.763644, 23.763644, 39.763644]
    assert body[3]["values"][0] < body[4]["values"][0]


def test_get_plot_data_from_models_for_const_model():
    client = get_test_client()

    response = client.post("/get_plot_data_from_models", json=plot_data_from_models_payload())
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("get_plot_data_from_models", body)
    assert len(body) == 2
    assert [sorted(item.keys()) for item in body] == [["values"], ["values"]]
    assert body[0]["values"] == [2.5, 2.5, 2.5]
    assert body[1]["values"] == [2.5, 2.5, 2.5]


def test_get_intermediate_files_with_empty_file_list():
    client = get_test_client()

    response = client.post("/get_intermediate_files", json=intermediate_files_payload())
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("get_intermediate_files", body)
    assert body == []


def test_bulk_analisys_for_intermediate_lightcurve_file(tmp_path, monkeypatch):
    client = get_test_client()
    monkeypatch.setattr(server, "UPLOADS_TARGET", str(tmp_path))

    response = client.post("/bulk_analisys", json=bulk_analysis_payload())
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("bulk_analisys", body)
    assert body["outdir"] == str(tmp_path / "bulk_out")
    assert body["plot_configs"] == [
        {
            "plotId": "bulk_lc",
            "filenames": ["PN_source_lightcurve_raw_lc.p"],
        }
    ]
    assert (tmp_path / "bulk_out" / "bulk_lc" / "PN_source_lightcurve_raw_lc.p").is_file()


def test_get_divided_lightcurve_ds_returns_cached_dataset_key():
    client = get_test_client()
    DsCache.clear()

    response = client.post(
        "/get_divided_lightcurve_ds",
        json=divided_lightcurve_dataset_payload(),
    )
    cache_key = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("get_divided_lightcurve_ds", cache_key)
    assert isinstance(cache_key, str)
    assert cache_key
    assert DsCache.contains(cache_key)

    DsCache.remove(cache_key)


def test_get_joined_lightcurves_for_local_lightcurve_file():
    client = get_test_client()

    response = client.post("/get_joined_lightcurves", json=joined_lightcurves_payload())
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert_success_response_contract("get_joined_lightcurves", body)
    assert len(body) == 2
    assert [sorted(item.keys()) for item in body] == [
        ["error_values", "values"],
        ["error_values", "values"],
    ]
    assert [len(item["values"]) for item in body] == [10451, 10451]
    assert [len(item["error_values"]) for item in body] == [10451, 10451]
    assert body[0]["values"][:3] == [3830.0, 3791.0, 3681.0]
    assert body[1]["values"][:3] == [3830.0, 3791.0, 3681.0]


def test_publish_route_sends_message_and_returns_empty_response(monkeypatch):
    client = get_test_client()
    published = []

    def fake_publish(message):
        published.append(message)

    monkeypatch.setattr(server.GeHelper, "publish", fake_publish)

    response = client.post("/publish", json={"message": "ping"})

    assert response.status_code == 200
    body = response.get_data(as_text=True)
    assert_success_response_contract("publish", body)
    assert body == ""
    assert published == ["ping"]


def test_subscribe_route_opens_event_stream_and_sends_initial_comment():
    client = get_test_client()

    response = client.get("/subscribe", buffered=False)

    try:
        assert response.status_code == 200
        assert response.content_type == "text/event-stream; charset=utf-8"
        initial_event = next(response.response)
        assert_success_response_contract("subscribe", initial_event)
        assert initial_event == b": connected\n\n"
    finally:
        response.close()


def test_get_dataset_schema_requires_filename_query_parameter():
    client = get_test_client()

    response = client.get("/get_dataset_schema")

    assert_request_validation_error(
        response,
        "missing_query_parameter",
        "Missing query parameter(s): filename",
        expected_fields=["filename"],
    )


def test_get_plot_data_requires_json_body():
    client = get_test_client()

    response = client.post("/get_plot_data")

    assert_request_validation_error(
        response,
        "expected_json_body",
        "Expected JSON request body",
    )


def test_get_plot_data_requires_json_object_body():
    client = get_test_client()

    response = client.post("/get_plot_data", json=[])

    assert_request_validation_error(
        response,
        "expected_json_object",
        "Expected JSON object request body",
    )


def test_get_plot_data_reports_missing_json_fields():
    client = get_test_client()

    response = client.post("/get_plot_data", json={"filename": "test.evt"})
    expected_fields = ["bck_filename", "gti_filename", "filters", "styles", "axis"]

    assert_request_validation_error(
        response,
        "missing_json_field",
        "Missing JSON field(s): %s" % ", ".join(expected_fields),
        expected_fields=expected_fields,
    )


def test_get_lightcurve_reports_invalid_numeric_field():
    client = get_test_client()
    payload = lightcurve_payload(dt="not-a-number")

    response = client.post("/get_lightcurve", json=payload)

    assert_request_validation_error(
        response,
        "invalid_numeric_field",
        "Invalid numeric field 'dt': expected float",
        expected_fields=["dt"],
        expected_type="float",
    )


def test_get_lightcurve_casts_payload_before_endpoint_call(monkeypatch):
    client = get_test_client()
    captured = {}

    def fake_get_lightcurve(*args):
        captured["args"] = args
        return json.dumps({"ok": True})

    monkeypatch.setattr(server.DaveEndpoint, "get_lightcurve", fake_get_lightcurve)
    payload = lightcurve_payload(filename="test.evt", dt="0.5")

    response = client.post("/get_lightcurve", json=payload)
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert body == {"ok": True}
    assert captured["args"][0] == "test.evt"
    assert captured["args"][3] == server.UPLOADS_TARGET
    assert captured["args"][6] == 0.5
    assert captured["args"][9] is None
