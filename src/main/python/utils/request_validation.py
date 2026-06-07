from werkzeug.exceptions import BadRequest


class RequestValidationError(BadRequest):
    def __init__(self, message, error_code, location, fields=None, expected_type=None):
        super().__init__(description=message)
        self.error_code = error_code
        self.location = location
        self.fields = list(fields) if fields else []
        self.expected_type = expected_type

    def to_payload(self):
        payload = {
            "error": self.description,
            "code": self.error_code,
            "location": self.location,
            "fields": self.fields,
        }
        if self.expected_type is not None:
            payload["expected_type"] = self.expected_type
        return payload


def require_query_args(request, *keys):
    missing = [key for key in keys if key not in request.args]
    if missing:
        raise RequestValidationError(
            "Missing query parameter(s): %s" % ", ".join(missing),
            "missing_query_parameter",
            "query",
            missing,
        )
    return request.args


def require_form_files(request, *keys):
    missing = [key for key in keys if not request.files.getlist(key)]
    if missing:
        raise RequestValidationError(
            "Missing form file field(s): %s" % ", ".join(missing),
            "missing_form_file",
            "form",
            missing,
        )
    return request.files


def require_json_keys(request, *keys):
    payload = request.get_json(silent=True)
    if payload is None:
        raise RequestValidationError(
            "Expected JSON request body",
            "expected_json_body",
            "body",
        )
    if not isinstance(payload, dict):
        raise RequestValidationError(
            "Expected JSON object request body",
            "expected_json_object",
            "body",
        )

    missing = [key for key in keys if key not in payload]
    if missing:
        raise RequestValidationError(
            "Missing JSON field(s): %s" % ", ".join(missing),
            "missing_json_field",
            "json",
            missing,
        )
    return payload


def require_json_field_types(payload, field_types):
    expected_types = {
        "list": list,
        "object": dict,
    }
    for type_name, field_names in field_types.items():
        expected_type = expected_types[type_name]
        for field_name in field_names:
            if not isinstance(payload[field_name], expected_type):
                raise RequestValidationError(
                    "Invalid JSON field '%s': expected %s" % (field_name, type_name),
                    "invalid_json_field_type",
                    "json",
                    [field_name],
                    type_name,
                )
    return payload


def parse_float(value, field_name):
    return _parse_number(value, field_name, float, "float")


def parse_int(value, field_name):
    return _parse_number(value, field_name, int, "integer")


def _parse_number(value, field_name, number_type, type_name):
    try:
        return number_type(value)
    except (TypeError, ValueError):
        raise RequestValidationError(
            "Invalid numeric field '%s': expected %s" % (field_name, type_name),
            "invalid_numeric_field",
            "json",
            [field_name],
            type_name,
        )
