from test.fixture import APP_ROOT

import os
import re

from server import create_app


SERVICE_JS = os.path.abspath(os.path.join(
    APP_ROOT, "../../../main/resources/static/scripts/service.js"))


def test_frontend_service_endpoints_are_registered_flask_routes():
    frontend_endpoints = set()
    with open(SERVICE_JS) as service_file:
        service_source = service_file.read()

    frontend_endpoints.update(re.findall(r'make_ajax_call\("([^"]+)"', service_source))
    frontend_endpoints.update(re.findall(
        r'\$\.get\(\s*thisService\.base_url\s*\+\s*"\/([^"]+)"',
        service_source))
    frontend_endpoints.update(re.findall(
        r'url:\s*thisService\.base_url\s*\+\s*"\/([^"]+)"',
        service_source))
    frontend_endpoints.update(
        endpoint.lstrip("/")
        for endpoint in re.findall(r'new EventSource\("([^"]+)"', service_source)
    )

    app = create_app(testing=True)
    flask_routes = {rule.rule.lstrip("/") for rule in app.url_map.iter_rules()}

    assert frontend_endpoints
    assert not sorted(frontend_endpoints - flask_routes)
