from werkzeug.exceptions import BadRequest


def require_query_args(request, *keys):
    missing = [key for key in keys if key not in request.args]
    if missing:
        raise BadRequest("Missing query parameter(s): %s" % ", ".join(missing))
    return request.args


def require_json_keys(request, *keys):
    payload = request.get_json(silent=True)
    if payload is None:
        raise BadRequest("Expected JSON request body")
    if not isinstance(payload, dict):
        raise BadRequest("Expected JSON object request body")

    missing = [key for key in keys if key not in payload]
    if missing:
        raise BadRequest("Missing JSON field(s): %s" % ", ".join(missing))
    return payload


def parse_float(value, field_name):
    return _parse_number(value, field_name, float, "float")


def parse_int(value, field_name):
    return _parse_number(value, field_name, int, "integer")


def _parse_number(value, field_name, number_type, type_name):
    try:
        return number_type(value)
    except (TypeError, ValueError):
        raise BadRequest("Invalid numeric field '%s': expected %s" % (field_name, type_name))
