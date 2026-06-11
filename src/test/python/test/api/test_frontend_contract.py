from test.fixture import APP_ROOT

from collections import Counter
import os
import re

from utils.endpoint_contracts import (
    declared_contract_endpoints,
    FORM_REQUIRED_FIELDS,
    FRONTEND_SERVICE_METHOD_CONTRACTS,
    JSON_REQUIRED_FIELDS,
    NO_REQUEST_FIELD_ENDPOINTS,
    QUERY_REQUIRED_FIELDS,
    SUCCESS_RESPONSE_CONTRACTS,
)
from server import create_app


SERVICE_JS = os.path.abspath(os.path.join(
    APP_ROOT, "../../../main/resources/static/scripts/service.js"))
ELECTRON_MAIN_JS = os.path.abspath(os.path.join(
    APP_ROOT, "../../../main/js/electron/main.js"))
RESOURCES_ROOT = os.path.abspath(os.path.join(APP_ROOT, "../../../main/resources"))


EXPECTED_RENDERER_NODE_API_USAGES = []


def get_service_source():
    with open(SERVICE_JS) as service_file:
        return service_file.read()


def get_frontend_service_endpoints():
    frontend_endpoints = set()
    service_source = get_service_source()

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
    service_source = get_service_source()
    return re.findall(r'this\.([A-Za-z0-9_]+)\s*=\s*function', service_source)


def get_renderer_node_api_usages():
    usages = []
    roots = [
        os.path.join(RESOURCES_ROOT, "templates"),
        os.path.join(RESOURCES_ROOT, "static/scripts"),
    ]

    for root in roots:
        for directory, dirnames, filenames in os.walk(root):
            dirnames.sort()
            if os.path.relpath(directory, RESOURCES_ROOT).startswith("static/scripts/external"):
                continue
            for filename in sorted(filenames):
                if not filename.endswith((".html", ".js")):
                    continue
                path = os.path.join(directory, filename)
                relpath = os.path.relpath(path, RESOURCES_ROOT)
                with open(path) as source_file:
                    for line in source_file:
                        line = line.strip()
                        if re.search(r"require\(['\"]electron['\"]\)|\bipcRenderer\b|\belectron\.", line):
                            usages.append((relpath, line))
    return usages


def get_flask_routes():
    app = create_app(testing=True)
    return {rule.rule.lstrip("/") for rule in app.url_map.iter_rules()}


def assert_service_method_transport(service_source, method, endpoint, transport):
    method_prefix = r'this\.%s\s*=\s*function' % re.escape(method)

    if transport == "internal-json-helper":
        assert re.search(method_prefix, service_source)
    elif transport == "ajax-json":
        pattern = method_prefix + r'[\s\S]*?make_ajax_call\("%s"' % re.escape(endpoint)
        assert re.search(pattern, service_source)
    elif transport == "jquery-get":
        pattern = (
            method_prefix
            + r'[\s\S]*?\$\.get\(\s*thisService\.base_url\s*\+\s*"\/%s"'
            % re.escape(endpoint)
        )
        assert re.search(pattern, service_source)
    elif transport == "ajax-form":
        pattern = (
            method_prefix
            + r'[\s\S]*?url:\s*thisService\.base_url\s*\+\s*"\/%s"'
            % re.escape(endpoint)
        )
        assert re.search(pattern, service_source)
    elif transport == "sse":
        pattern = method_prefix + r'[\s\S]*?new EventSource\("\/%s"\)' % re.escape(endpoint)
        assert re.search(pattern, service_source)
    else:
        raise AssertionError("Unsupported service transport: %s" % transport)


def test_frontend_service_method_names_are_unique():
    method_counts = Counter(get_frontend_service_methods())
    duplicates = sorted(method for method, count in method_counts.items() if count > 1)

    assert not duplicates


def test_frontend_service_methods_match_declared_contracts():
    assert set(get_frontend_service_methods()) == set(FRONTEND_SERVICE_METHOD_CONTRACTS)


def test_frontend_service_method_endpoints_have_request_contracts():
    declared_endpoints = declared_contract_endpoints()

    for method, contract in FRONTEND_SERVICE_METHOD_CONTRACTS.items():
        endpoint = contract["endpoint"]
        if endpoint is None:
            continue
        assert endpoint in declared_endpoints, method


def test_frontend_service_method_endpoints_have_success_response_contracts():
    for method, contract in FRONTEND_SERVICE_METHOD_CONTRACTS.items():
        endpoint = contract["endpoint"]
        if endpoint is None:
            continue
        assert endpoint in SUCCESS_RESPONSE_CONTRACTS, method


def test_frontend_service_methods_route_to_declared_endpoints():
    service_source = get_service_source()

    for method, contract in FRONTEND_SERVICE_METHOD_CONTRACTS.items():
        assert_service_method_transport(
            service_source,
            method,
            contract["endpoint"],
            contract["transport"],
        )


def test_renderer_node_api_usage_is_explicitly_inventoried():
    assert get_renderer_node_api_usages() == EXPECTED_RENDERER_NODE_API_USAGES


def test_electron_browser_window_uses_preload_bridge():
    with open(ELECTRON_MAIN_JS) as main_file:
        main_source = main_file.read()

    assert "nodeIntegration: false" in main_source
    assert 'preload: __dirname + "/preload.js"' in main_source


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
