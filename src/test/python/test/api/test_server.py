from test.fixture import *

from server import create_app


def test_create_app_returns_flask_app():
    app = create_app()
    assert app.name == "dave_srv"


def test_clear_cache_route():
    app = create_app()
    app.config["TESTING"] = True
    client = app.test_client()

    response = client.post("/clear_cache")

    assert response.status_code == 200
    assert response.get_data(as_text=True) == ""
