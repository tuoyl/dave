from werkzeug.exceptions import BadRequest


MODEL_PARAMETERS = {
    "Const": ("amplitude",),
    "Gaussian": ("amplitude", "mean", "stddev"),
    "Lorentz": ("amplitude", "x_0", "fwhm"),
    "PowerLaw": ("amplitude", "x_0", "alpha"),
    "BrokenPowerLaw": ("amplitude", "x_break", "alpha_1", "alpha_2"),
}

SAMPLING_PARAM_LIMITS = {
    "nwalkers": 2500,
    "niter": 500,
    "burnin": 500,
    "threads": 100,
    "nsamples": 5000,
}

ROUTE_PARAM_LIMITS = {
    "bootstrap_n_iter": 100000,
    "lomb_scargle_control": 100,
    "phaseogram_nph": 256,
    "phaseogram_nt": 512,
    "pulse_search_segment_size": 100000,
}

PLOT_STYLE_TYPES = (
    "2d",
    "3d",
    "colors_ligthcurve",
    "scatter",
    "scatter_colored",
    "scatter_with_errors",
)


class RequestValidationError(BadRequest):
    def __init__(self, message, error_code, location, fields=None, expected_type=None):
        super().__init__(description=message)
        self.error_code = error_code
        self.location = location
        self.fields = [
            field.strip()
            for field in fields or []
            if isinstance(field, str) and field.strip()
        ]
        if isinstance(expected_type, str):
            expected_type = expected_type.strip()
        self.expected_type = expected_type or None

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


def require_json_null(request, allow_missing=True):
    raw_body = request.get_data(cache=True)
    payload = request.get_json(silent=True)
    is_empty_body = not raw_body.strip()
    is_json_null_body = raw_body.strip() == b"null"
    if payload is None and (is_json_null_body or (allow_missing and is_empty_body)):
        return None

    raise RequestValidationError(
        "Expected JSON null request body",
        "expected_json_null",
        "body",
    )


def optional_json_value(payload, field_name, default=None):
    return payload[field_name] if field_name in payload else default


def require_json_field_types(payload, field_types):
    expected_types = {
        "list": list,
        "object": dict,
        "string": str,
    }
    for type_name, field_names in field_types.items():
        expected_type = _get_json_field_type(expected_types, type_name)
        for field_name in field_names:
            if field_name not in payload:
                continue
            if not isinstance(payload[field_name], expected_type):
                raise RequestValidationError(
                    "Invalid JSON field '%s': expected %s" % (field_name, type_name),
                    "invalid_json_field_type",
                    "json",
                    [field_name],
                    type_name,
                )
    return payload


def _get_json_field_type(expected_types, type_name):
    try:
        return expected_types[type_name]
    except KeyError:
        raise ValueError("Unknown JSON field type: %s" % type_name)


def require_json_field_schemas(payload, field_schemas):
    validators = {
        "axis_list": _validate_axis_list,
        "axis_pair": _validate_axis_pair,
        "filter_list": _validate_filter_list,
        "lightcurve_stat_options": _validate_lightcurve_stat_options,
        "lightcurve_variance_options": _validate_lightcurve_variance_options,
        "model_list": _validate_model_list,
        "non_empty_model_list": _validate_non_empty_model_list,
        "non_empty_string": _validate_non_empty_string,
        "non_empty_numeric_list": _validate_non_empty_numeric_list,
        "numeric_list": _validate_numeric_list,
        "numeric_pair": _validate_numeric_pair,
        "numeric_triple": _validate_numeric_triple,
        "pds_norm": _validate_pds_norm,
        "pds_type": _validate_pds_type,
        "lomb_scargle_norm": _validate_lomb_scargle_norm,
        "plot_style": _validate_plot_style,
        "plot_config_list": _validate_plot_config_list,
        "pulse_search_mode": _validate_pulse_search_mode,
        "prior_list": _validate_prior_list,
        "rms_norm": _validate_rms_norm,
        "sampling_params": _validate_sampling_params,
        "server_config": _validate_server_config,
        "string_list": _validate_string_list,
        "strictly_increasing_numeric_list": _validate_strictly_increasing_numeric_list,
    }
    for schema_name, field_names in field_schemas.items():
        validator = _get_schema_validator(validators, schema_name, "json field")
        for field_name in field_names:
            if field_name not in payload:
                continue
            validator(payload[field_name], field_name)
    return payload


def require_json_cross_field_schemas(payload, cross_field_schemas):
    validators = {
        "model_prior_alignment": _validate_model_prior_alignment,
    }
    for schema_name in cross_field_schemas:
        validator = _get_schema_validator(validators, schema_name, "json cross-field")
        validator(payload)
    return payload


def _get_schema_validator(validators, schema_name, schema_kind):
    try:
        return validators[schema_name]
    except KeyError:
        raise ValueError("Unknown %s schema: %s" % (schema_kind, schema_name))


def _validate_axis_pair(value, field_name):
    _validate_axis_list(value, field_name)
    if len(value) != 2:
        _raise_invalid_json_field_schema(field_name, "axis_pair")


def _validate_axis_list(value, field_name):
    if not value:
        _raise_invalid_json_field_schema(field_name, "axis_list")

    for index, axis_item in enumerate(value):
        item_path = "%s[%s]" % (field_name, index)
        if not isinstance(axis_item, dict):
            _raise_invalid_json_field_schema(item_path, "object")

        for item_key in ("table", "column"):
            item_key_path = "%s.%s" % (item_path, item_key)
            if item_key not in axis_item:
                _raise_invalid_json_field_schema(item_key_path, "axis_item")
            if not _is_non_blank_string(axis_item[item_key]):
                _raise_invalid_json_field_schema(item_key_path, "string")


def _validate_numeric_pair(value, field_name):
    if len(value) != 2:
        _raise_invalid_json_field_schema(field_name, "numeric_pair")

    for index, item in enumerate(value):
        _parse_schema_float(item, "%s[%s]" % (field_name, index))


def _validate_numeric_triple(value, field_name):
    if len(value) != 3:
        _raise_invalid_json_field_schema(field_name, "numeric_triple")

    for index, item in enumerate(value):
        _parse_schema_float(item, "%s[%s]" % (field_name, index))


def _validate_numeric_list(value, field_name):
    for index, item in enumerate(value):
        _parse_schema_float(item, "%s[%s]" % (field_name, index))


def _validate_non_empty_numeric_list(value, field_name):
    if not value:
        _raise_invalid_json_field_schema(field_name, "non_empty_numeric_list")
    _validate_numeric_list(value, field_name)


def _validate_strictly_increasing_numeric_list(value, field_name):
    if not value:
        _raise_invalid_json_field_schema(field_name, "strictly_increasing_numeric_list")

    previous_value = None
    for index, item in enumerate(value):
        field_path = "%s[%s]" % (field_name, index)
        parsed = _parse_schema_float(item, field_path)
        if previous_value is not None and parsed <= previous_value:
            _raise_invalid_json_field_schema(field_path, "strictly_increasing_numeric_list")
        previous_value = parsed


def _validate_string_list(value, field_name):
    for index, item in enumerate(value):
        if not isinstance(item, str) or not item.strip():
            _raise_invalid_json_field_schema("%s[%s]" % (field_name, index), "string")


def _validate_non_empty_string(value, field_name):
    if not isinstance(value, str) or not value.strip():
        _raise_invalid_json_field_schema(field_name, "non_empty_string")


def _validate_choice(value, field_name, valid_values, expected_type):
    if value not in valid_values:
        _raise_invalid_json_field_schema(field_name, expected_type)


def _validate_pds_norm(value, field_name):
    _validate_choice(value, field_name, ("frac", "abs", "leahy", "none"), "pds_norm")


def _validate_rms_norm(value, field_name):
    _validate_choice(value, field_name, ("frac", "leahy"), "rms_norm")


def _validate_pds_type(value, field_name):
    _validate_choice(value, field_name, ("Sng", "Avg"), "pds_type")


def _validate_lomb_scargle_norm(value, field_name):
    _validate_choice(
        value,
        field_name,
        ("standard", "model", "log", "psd"),
        "lomb_scargle_norm",
    )


def _validate_pulse_search_mode(value, field_name):
    _validate_choice(value, field_name, ("z_n_search", "epoch_folding"), "pulse_search_mode")


def _validate_filter_list(value, field_name):
    for index, filter_item in enumerate(value):
        item_path = "%s[%s]" % (field_name, index)
        if not isinstance(filter_item, dict):
            _raise_invalid_json_field_schema(item_path, "object")

        for item_key in ("table", "column", "from", "to"):
            item_key_path = "%s.%s" % (item_path, item_key)
            if item_key not in filter_item:
                _raise_invalid_json_field_schema(item_key_path, "filter_item")

        for item_key in ("table", "column"):
            item_key_path = "%s.%s" % (item_path, item_key)
            if not _is_non_blank_string(filter_item[item_key]):
                _raise_invalid_json_field_schema(item_key_path, "string")

        for optional_key in ("source", "replaceColumn"):
            item_key_path = "%s.%s" % (item_path, optional_key)
            if optional_key in filter_item and not _is_non_blank_string(filter_item[optional_key]):
                _raise_invalid_json_field_schema(item_key_path, "string")

        from_value = _parse_schema_float(filter_item["from"], "%s.from" % item_path)
        to_value = _parse_schema_float(filter_item["to"], "%s.to" % item_path)
        if from_value > to_value:
            _raise_invalid_json_field_schema("%s.to" % item_path, "filter_range")


def _validate_plot_config_list(value, field_name):
    supported_plot_classes = ("LcPlot",)

    if not value:
        _raise_invalid_json_field_schema(field_name, "plot_config_list")

    for index, plot_config in enumerate(value):
        item_path = "%s[%s]" % (field_name, index)
        if not isinstance(plot_config, dict):
            _raise_invalid_json_field_schema(item_path, "object")

        for item_key in ("id", "class", "dt", "filters", "styles"):
            item_key_path = "%s.%s" % (item_path, item_key)
            if item_key not in plot_config:
                _raise_invalid_json_field_schema(item_key_path, "plot_config")

        for item_key in ("id", "class"):
            item_key_path = "%s.%s" % (item_path, item_key)
            if not _is_non_blank_string(plot_config[item_key]):
                _raise_invalid_json_field_schema(item_key_path, "string")

        class_path = "%s.class" % item_path
        if plot_config["class"] not in supported_plot_classes:
            _raise_invalid_json_field_schema(class_path, "plot_config_class")

        _parse_schema_float(plot_config["dt"], "%s.dt" % item_path)

        if not isinstance(plot_config["filters"], list):
            _raise_invalid_json_field_schema("%s.filters" % item_path, "list")
        _validate_filter_list(plot_config["filters"], "%s.filters" % item_path)

        styles_path = "%s.styles" % item_path
        if not isinstance(plot_config["styles"], dict):
            _raise_invalid_json_field_schema(styles_path, "object")
        title_path = "%s.title" % styles_path
        if "title" not in plot_config["styles"]:
            _raise_invalid_json_field_schema(title_path, "plot_config_style")
        if not _is_non_blank_string(plot_config["styles"]["title"]):
            _raise_invalid_json_field_schema(title_path, "string")


def _validate_plot_style(value, field_name):
    type_path = "%s.type" % field_name
    if "type" not in value:
        _raise_invalid_json_field_schema(type_path, "style_item")
    if not _is_non_blank_string(value["type"]):
        _raise_invalid_json_field_schema(type_path, "string")
    if value["type"] not in PLOT_STYLE_TYPES:
        _raise_invalid_json_field_schema(type_path, "plot_style_type")

    labels_path = "%s.labels" % field_name
    if "labels" not in value:
        _raise_invalid_json_field_schema(labels_path, "style_item")
    if not isinstance(value["labels"], list):
        _raise_invalid_json_field_schema(labels_path, "list")

    minimum_labels = 3 if value["type"] in (
        "3d",
        "colors_ligthcurve",
        "scatter_colored",
    ) else 2
    if len(value["labels"]) < minimum_labels:
        _raise_invalid_json_field_schema(labels_path, "plot_style_labels")

    for index, label in enumerate(value["labels"]):
        if not _is_non_blank_string(label):
            _raise_invalid_json_field_schema("%s[%s]" % (labels_path, index), "string")


def _validate_model_list(value, field_name):
    for index, model_item in enumerate(value):
        item_path = "%s[%s]" % (field_name, index)
        if not isinstance(model_item, dict):
            _raise_invalid_json_field_schema(item_path, "object")

        type_path = "%s.type" % item_path
        if "type" not in model_item:
            _raise_invalid_json_field_schema(type_path, "model_item")
        if not _is_non_blank_string(model_item["type"]):
            _raise_invalid_json_field_schema(type_path, "string")

        model_params = MODEL_PARAMETERS.get(model_item["type"])
        if model_params is None:
            _raise_invalid_json_field_schema(type_path, "model_type")

        if "color" in model_item and not _is_non_blank_string(model_item["color"]):
            _raise_invalid_json_field_schema("%s.color" % item_path, "string")

        for param_name in model_params:
            param_path = "%s.%s" % (item_path, param_name)
            if param_name not in model_item:
                _raise_invalid_json_field_schema(param_path, "model_item")
            _parse_schema_float(model_item[param_name], param_path)

        if "fixed" in model_item:
            fixed_path = "%s.fixed" % item_path
            if not isinstance(model_item["fixed"], list):
                _raise_invalid_json_field_schema(fixed_path, "list")
            for fixed_index, fixed_param in enumerate(model_item["fixed"]):
                fixed_param_path = "%s[%s]" % (fixed_path, fixed_index)
                if not _is_non_blank_string(fixed_param):
                    _raise_invalid_json_field_schema(fixed_param_path, "string")
                if fixed_param not in model_params:
                    _raise_invalid_json_field_schema(fixed_param_path, "model_param")


def _validate_non_empty_model_list(value, field_name):
    if not value:
        _raise_invalid_json_field_schema(field_name, "non_empty_model_list")
    _validate_model_list(value, field_name)


def _validate_lightcurve_stat_options(value, field_name):
    niter_path = "%s.niter" % field_name
    if "niter" not in value:
        _raise_invalid_json_field_schema(niter_path, "option_item")
    niter = _parse_schema_int(value["niter"], niter_path)

    if niter <= 0:
        return

    for param_name in ("lam", "p"):
        param_path = "%s.%s" % (field_name, param_name)
        if param_name not in value:
            _raise_invalid_json_field_schema(param_path, "option_item")
        _parse_schema_float(value[param_name], param_path)


def _validate_lightcurve_variance_options(value, field_name):
    if not value:
        return

    min_counts_path = "%s.min_counts" % field_name
    if "min_counts" not in value:
        _raise_invalid_json_field_schema(min_counts_path, "option_item")
    min_counts = _parse_schema_int(value["min_counts"], min_counts_path)

    if min_counts <= 0:
        return

    for param_name in ("min_bins", "mean_count"):
        param_path = "%s.%s" % (field_name, param_name)
        if param_name not in value:
            _raise_invalid_json_field_schema(param_path, "option_item")
        _parse_schema_int(value[param_name], param_path)


def _validate_prior_list(value, field_name):
    required_prior_fields = {
        "uniform": ("min", "max"),
        "normal": ("mean", "sigma"),
        "lognormal": ("mean", "sigma"),
    }

    if not value:
        _raise_invalid_json_field_schema(field_name, "prior_list")

    for model_index, model_priors in enumerate(value):
        model_path = "%s[%s]" % (field_name, model_index)
        if not isinstance(model_priors, dict):
            _raise_invalid_json_field_schema(model_path, "object")
        if not model_priors:
            _raise_invalid_json_field_schema(model_path, "prior_map")

        for param_name, prior in model_priors.items():
            param_path = "%s.%s" % (model_path, param_name)
            if not isinstance(prior, dict):
                _raise_invalid_json_field_schema(param_path, "object")

            type_path = "%s.type" % param_path
            if "type" not in prior:
                _raise_invalid_json_field_schema(type_path, "prior_item")
            if not _is_non_blank_string(prior["type"]):
                _raise_invalid_json_field_schema(type_path, "string")

            required_fields = required_prior_fields.get(prior["type"])
            if required_fields is None:
                _raise_invalid_json_field_schema(type_path, "prior_type")

            for required_field in required_fields:
                required_path = "%s.%s" % (param_path, required_field)
                if required_field not in prior:
                    _raise_invalid_json_field_schema(required_path, "prior_item")
                _parse_schema_float(prior[required_field], required_path)

            if prior["type"] == "uniform":
                minimum = _parse_schema_float(prior["min"], "%s.min" % param_path)
                maximum = _parse_schema_float(prior["max"], "%s.max" % param_path)
                if minimum > maximum:
                    _raise_invalid_json_field_schema("%s.max" % param_path, "prior_range")
            elif prior["type"] in {"normal", "lognormal"}:
                _parse_positive_schema_float(prior["sigma"], "%s.sigma" % param_path)


def _validate_model_prior_alignment(payload):
    if "priors" not in payload:
        return

    priors = payload["priors"]
    models = payload["models"]
    if len(priors) != len(models):
        _raise_invalid_json_field_schema("priors", "model_prior_alignment")

    for model_index, model_item in enumerate(models):
        model_params = set(MODEL_PARAMETERS[model_item["type"]])
        fixed_params = set(model_item.get("fixed", ()))
        allowed_prior_params = model_params - fixed_params
        submitted_prior_params = set(priors[model_index])

        for param_name in priors[model_index]:
            param_path = "priors[%s].%s" % (model_index, param_name)
            if param_name not in allowed_prior_params:
                _raise_invalid_json_field_schema(param_path, "model_prior_alignment")

        missing_prior_params = allowed_prior_params - submitted_prior_params
        if missing_prior_params:
            missing_param = sorted(missing_prior_params)[0]
            _raise_invalid_json_field_schema(
                "priors[%s].%s" % (model_index, missing_param),
                "model_prior_alignment",
            )


def _validate_sampling_params(value, field_name):
    parsed_params = {}
    for param_name, max_value in SAMPLING_PARAM_LIMITS.items():
        param_path = "%s.%s" % (field_name, param_name)
        if param_name not in value:
            _raise_invalid_json_field_schema(param_path, "sampling_param")
        parsed_params[param_name] = _parse_bounded_positive_schema_int(
            value[param_name],
            param_path,
            max_value,
        )

    if parsed_params["burnin"] >= parsed_params["niter"]:
        _raise_invalid_json_field_schema("%s.burnin" % field_name, "sampling_burnin")


def _validate_server_config(value, field_name):
    boolean_fields = ("IS_LOCAL_SERVER", "LOG_TO_SERVER_ENABLED")
    integer_fields = ("LOG_LEVEL", "MAX_PLOT_POINTS", "SERVER_DATA_PRECISION")
    float_fields = ("FRACEXP_LIMIT",)
    string_fields = ("TIME_COLUMN", "EVENTS_STRING", "GTI_STRING")

    for param_name in boolean_fields:
        param_path = "%s.%s" % (field_name, param_name)
        if param_name not in value:
            _raise_invalid_json_field_schema(param_path, "config_item")
        if not isinstance(value[param_name], bool):
            _raise_invalid_json_field_schema(param_path, "boolean")

    for param_name in integer_fields:
        param_path = "%s.%s" % (field_name, param_name)
        if param_name not in value:
            _raise_invalid_json_field_schema(param_path, "config_item")
        _parse_schema_int(value[param_name], param_path)

    for param_name in float_fields:
        param_path = "%s.%s" % (field_name, param_name)
        if param_name not in value:
            _raise_invalid_json_field_schema(param_path, "config_item")
        _parse_schema_float(value[param_name], param_path)

    for param_name in string_fields:
        param_path = "%s.%s" % (field_name, param_name)
        if param_name not in value:
            _raise_invalid_json_field_schema(param_path, "config_item")
        if not _is_non_blank_string(value[param_name]):
            _raise_invalid_json_field_schema(param_path, "string")


def _raise_invalid_json_field_schema(field_path, expected_type):
    raise RequestValidationError(
        "Invalid JSON field '%s': expected %s" % (field_path, expected_type),
        "invalid_json_field_schema",
        "json",
        [field_path],
        expected_type,
    )


def _parse_schema_float(value, field_path):
    try:
        return _parse_number(value, field_path, float, "float")
    except RequestValidationError:
        _raise_invalid_json_field_schema(field_path, "float")


def _parse_positive_schema_float(value, field_path):
    parsed = _parse_schema_float(value, field_path)
    if parsed <= 0:
        _raise_invalid_json_field_schema(field_path, "positive_float")
    return parsed


def _parse_schema_int(value, field_path):
    try:
        return _parse_number(value, field_path, int, "integer")
    except RequestValidationError:
        _raise_invalid_json_field_schema(field_path, "integer")


def _parse_positive_schema_int(value, field_path):
    parsed = _parse_schema_int(value, field_path)
    if parsed <= 0:
        _raise_invalid_json_field_schema(field_path, "positive_integer")
    return parsed


def _parse_bounded_positive_schema_int(value, field_path, max_value):
    parsed = _parse_positive_schema_int(value, field_path)
    if parsed > max_value:
        _raise_invalid_json_field_schema(field_path, "positive_integer_range")
    return parsed


def _is_non_blank_string(value):
    return isinstance(value, str) and bool(value.strip())


def parse_float(value, field_name):
    return _parse_number(value, field_name, float, "float")


def parse_positive_float(value, field_name):
    parsed = parse_float(value, field_name)
    if parsed <= 0:
        raise RequestValidationError(
            "Invalid numeric field '%s': expected positive_float" % field_name,
            "invalid_numeric_field",
            "json",
            [field_name],
            "positive_float",
        )
    return parsed


def parse_bounded_positive_float(value, field_name, max_value):
    parsed = parse_positive_float(value, field_name)
    if parsed > max_value:
        raise RequestValidationError(
            "Invalid numeric field '%s': expected positive_float_range" % field_name,
            "invalid_numeric_field",
            "json",
            [field_name],
            "positive_float_range",
        )
    return parsed


def parse_int(value, field_name):
    return _parse_number(value, field_name, int, "integer")


def parse_positive_int(value, field_name):
    parsed = parse_int(value, field_name)
    if parsed <= 0:
        raise RequestValidationError(
            "Invalid numeric field '%s': expected positive_integer" % field_name,
            "invalid_numeric_field",
            "json",
            [field_name],
            "positive_integer",
        )
    return parsed


def parse_bounded_positive_int(value, field_name, max_value):
    parsed = parse_positive_int(value, field_name)
    if parsed > max_value:
        raise RequestValidationError(
            "Invalid numeric field '%s': expected positive_integer_range" % field_name,
            "invalid_numeric_field",
            "json",
            [field_name],
            "positive_integer_range",
        )
    return parsed


def _parse_number(value, field_name, number_type, type_name):
    try:
        if isinstance(value, bool):
            raise ValueError
        return number_type(value)
    except (TypeError, ValueError):
        raise RequestValidationError(
            "Invalid numeric field '%s': expected %s" % (field_name, type_name),
            "invalid_numeric_field",
            "json",
            [field_name],
            type_name,
        )
