from test.fixture import *

import json
import os

from server import create_app


def get_test_client():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_create_app_returns_flask_app():
    app = create_app()
    assert app.name == "dave_srv"


def test_clear_cache_route():
    client = get_test_client()

    response = client.post("/clear_cache")

    assert response.status_code == 200
    assert response.get_data(as_text=True) == ""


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
