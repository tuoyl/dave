from test.fixture import *

import json
import os

import server
from server import create_app


def get_test_client():
    app = create_app(testing=True)
    return app.test_client()


def test_create_app_returns_flask_app():
    app = create_app()
    assert app.name == "dave_srv"


def test_clear_cache_route():
    client = get_test_client()

    response = client.post("/clear_cache")

    assert response.status_code == 200
    assert response.get_data(as_text=True) == ""


def test_root_route_renders_application_shell():
    client = get_test_client()

    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.content_type


def test_get_dataset_schema_for_local_events_file():
    client = get_test_client()
    filename = os.path.abspath(os.path.join(TEST_RESOURCES, "test.evt"))

    response = client.get("/get_dataset_schema", query_string={"filename": filename})
    payload = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert "EVENTS" in payload
    assert payload["EVENTS"]["TIME"]["count"] > 0
    assert payload["EVENTS"]["PHA"]["count"] > 0


def test_get_dataset_schema_reports_invalid_file():
    client = get_test_client()

    response = client.get("/get_dataset_schema", query_string={"filename": "/no/such/file.evt"})
    payload = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert payload["error"].startswith("Invalid file or cache key")


def test_get_dataset_header_for_local_events_file():
    client = get_test_client()
    filename = os.path.abspath(os.path.join(TEST_RESOURCES, "test.evt"))

    response = client.get("/get_dataset_header", query_string={"filename": filename})
    payload = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert "EVENTS" in payload
    assert "GTI" in payload
    assert payload["EVENTS"]["EXTNAME"] == "EVENTS"
    assert payload["EVENTS"]["TTYPE1"] == "TIME"
    assert payload["EVENTS"]["TTYPE2"] == "PHA"
    assert isinstance(payload["GTI"], dict)


def test_get_dataset_header_reports_invalid_file():
    client = get_test_client()

    response = client.get("/get_dataset_header", query_string={"filename": "/no/such/file.evt"})
    payload = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert payload["error"].startswith("Invalid file or cache key")


def test_get_plot_data_for_local_events_file():
    client = get_test_client()
    filename = os.path.abspath(os.path.join(TEST_RESOURCES, "test.evt"))
    payload = {
        "filename": filename,
        "bck_filename": "",
        "gti_filename": "",
        "filters": [],
        "styles": {"type": "scatter"},
        "axis": [
            {"table": "EVENTS", "column": "TIME"},
            {"table": "EVENTS", "column": "PHA"},
        ],
    }

    response = client.post("/get_plot_data", json=payload)
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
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


def test_get_plot_data_reports_invalid_source_file():
    client = get_test_client()
    payload = {
        "filename": "/no/such/file.evt",
        "bck_filename": "",
        "gti_filename": "",
        "filters": [],
        "styles": {"type": "scatter"},
        "axis": [
            {"table": "EVENTS", "column": "TIME"},
            {"table": "EVENTS", "column": "PHA"},
        ],
    }

    response = client.post("/get_plot_data", json=payload)
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert body == {"error": "Invalid file or cache key for source data"}


def test_get_dataset_schema_requires_filename_query_parameter():
    client = get_test_client()

    response = client.get("/get_dataset_schema")
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {"error": "Missing query parameter(s): filename"}


def test_get_plot_data_requires_json_body():
    client = get_test_client()

    response = client.post("/get_plot_data")
    payload = response.get_json()

    assert response.status_code == 400
    assert payload == {"error": "Expected JSON request body"}


def test_get_plot_data_reports_missing_json_fields():
    client = get_test_client()

    response = client.post("/get_plot_data", json={"filename": "test.evt"})
    payload = response.get_json()

    assert response.status_code == 400
    assert payload["error"].startswith("Missing JSON field(s):")
    assert "bck_filename" in payload["error"]
    assert "axis" in payload["error"]


def test_get_lightcurve_reports_invalid_numeric_field():
    client = get_test_client()
    payload = {
        "filename": "test.evt",
        "bck_filename": "",
        "gti_filename": "",
        "filters": [],
        "axis": {},
        "dt": "not-a-number",
        "baseline_opts": {},
        "meanflux_opts": {},
    }

    response = client.post("/get_lightcurve", json=payload)
    body = response.get_json()

    assert response.status_code == 400
    assert body == {"error": "Invalid numeric field 'dt': expected float"}


def test_get_lightcurve_casts_payload_before_endpoint_call(monkeypatch):
    client = get_test_client()
    captured = {}

    def fake_get_lightcurve(*args):
        captured["args"] = args
        return json.dumps({"ok": True})

    monkeypatch.setattr(server.DaveEndpoint, "get_lightcurve", fake_get_lightcurve)
    payload = {
        "filename": "test.evt",
        "bck_filename": "",
        "gti_filename": "",
        "filters": [],
        "axis": {"x": "TIME", "y": "RATE"},
        "dt": "0.5",
        "baseline_opts": {"enabled": False},
        "meanflux_opts": {"enabled": False},
    }

    response = client.post("/get_lightcurve", json=payload)
    body = json.loads(response.get_data(as_text=True))

    assert response.status_code == 200
    assert body == {"ok": True}
    assert captured["args"][0] == "test.evt"
    assert captured["args"][3] == server.UPLOADS_TARGET
    assert captured["args"][6] == 0.5
    assert captured["args"][9] is None
