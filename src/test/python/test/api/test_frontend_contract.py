from test.fixture import APP_ROOT

from collections import Counter
import os
import re

from utils.endpoint_contracts import (
    declared_contract_endpoints,
    FORM_REQUIRED_FIELDS,
    JSON_REQUIRED_FIELDS,
    NO_REQUEST_FIELD_ENDPOINTS,
    QUERY_REQUIRED_FIELDS,
)
from server import create_app


SERVICE_JS = os.path.abspath(os.path.join(
    APP_ROOT, "../../../main/resources/static/scripts/service.js"))


def get_frontend_service_endpoints():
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
    return frontend_endpoints


def get_frontend_service_methods():
    with open(SERVICE_JS) as service_file:
        service_source = service_file.read()
    return re.findall(r'this\.([A-Za-z0-9_]+)\s*=\s*function', service_source)


def get_flask_routes():
    app = create_app(testing=True)
    return {rule.rule.lstrip("/") for rule in app.url_map.iter_rules()}


def test_frontend_service_method_names_are_unique():
    method_counts = Counter(get_frontend_service_methods())
    duplicates = sorted(method for method, count in method_counts.items() if count > 1)

    assert not duplicates


def test_frontend_service_endpoints_are_registered_flask_routes():
    frontend_endpoints = get_frontend_service_endpoints()
    flask_routes = get_flask_routes()

    assert frontend_endpoints
    assert not sorted(frontend_endpoints - flask_routes)


def test_frontend_service_endpoints_have_declared_request_contracts():
    frontend_endpoints = get_frontend_service_endpoints()
    declared_endpoints = declared_contract_endpoints()

    assert not sorted(frontend_endpoints - declared_endpoints)


def test_declared_contract_endpoints_are_registered_flask_routes():
    declared_endpoints = declared_contract_endpoints()
    flask_routes = get_flask_routes()

    assert not sorted(declared_endpoints - flask_routes)


def test_contract_groups_do_not_overlap():
    contract_groups = [
        set(FORM_REQUIRED_FIELDS),
        set(JSON_REQUIRED_FIELDS),
        NO_REQUEST_FIELD_ENDPOINTS,
        set(QUERY_REQUIRED_FIELDS),
    ]
    seen = set()

    for group in contract_groups:
        assert not seen.intersection(group)
        seen.update(group)
