FORM_REQUIRED_FIELDS = {
    "upload": ("file",),
}


FRONTEND_SERVICE_METHOD_CONTRACTS = {
    "upload_form_data": {
        "endpoint": "upload",
        "request_payload": {
            "argument": "formData",
            "kind": "form-data-argument",
        },
        "transport": "ajax-form",
    },
    "get_dataset_schema": {
        "endpoint": "get_dataset_schema",
        "request_payload": {
            "fields": ("filename",),
            "kind": "query-object",
        },
        "transport": "jquery-get",
    },
    "get_dataset_header": {
        "endpoint": "get_dataset_header",
        "request_payload": {
            "fields": ("filename",),
            "kind": "query-object",
        },
        "transport": "jquery-get",
    },
    "append_file_to_dataset": {
        "endpoint": "append_file_to_dataset",
        "request_payload": {
            "fields": ("filename", "nextfile"),
            "kind": "json-object-wrapper",
        },
        "transport": "ajax-json",
    },
    "apply_rmf_file_to_dataset": {
        "endpoint": "apply_rmf_file_to_dataset",
        "request_payload": {
            "fields": ("filename", "rmf_filename", "column"),
            "kind": "query-object",
        },
        "transport": "jquery-get",
    },
    "make_ajax_call": {
        "endpoint": None,
        "request_payload": {
            "argument": "data",
            "kind": "internal-json-helper",
        },
        "transport": "internal-json-helper",
    },
    "request_plot_data": {
        "endpoint": "get_plot_data",
        "request_payload": {
            "argument": "data",
            "kind": "json-argument",
        },
        "transport": "ajax-json",
    },
    "request_lightcurve": {
        "endpoint": "get_lightcurve",
        "request_payload": {
            "argument": "data",
            "kind": "json-argument",
        },
        "transport": "ajax-json",
    },
    "request_divided_lightcurves_from_colors": {
        "endpoint": "get_divided_lightcurves_from_colors",
        "request_payload": {
            "argument": "data",
            "kind": "json-argument",
        },
        "transport": "ajax-json",
    },
    "request_joined_lightcurves": {
        "endpoint": "get_joined_lightcurves",
        "request_payload": {
            "argument": "data",
            "kind": "json-argument",
        },
        "transport": "ajax-json",
    },
    "request_divided_lightcurve_ds": {
        "endpoint": "get_divided_lightcurve_ds",
        "request_payload": {
            "argument": "data",
            "kind": "json-argument",
        },
        "transport": "ajax-json",
    },
    "request_power_density_spectrum": {
        "endpoint": "get_power_density_spectrum",
        "request_payload": {
            "argument": "data",
            "kind": "json-argument",
        },
        "transport": "ajax-json",
    },
    "request_dynamical_spectrum": {
        "endpoint": "get_dynamical_spectrum",
        "request_payload": {
            "argument": "data",
            "kind": "json-argument",
        },
        "transport": "ajax-json",
    },
    "request_cross_spectrum": {
        "endpoint": "get_cross_spectrum",
        "request_payload": {
            "argument": "data",
            "kind": "json-argument",
        },
        "transport": "ajax-json",
    },
    "request_covariance_spectrum": {
        "endpoint": "get_covariance_spectrum",
        "request_payload": {
            "argument": "data",
            "kind": "json-argument",
        },
        "transport": "ajax-json",
    },
    "request_phase_lag_spectrum": {
        "endpoint": "get_phase_lag_spectrum",
        "request_payload": {
            "argument": "data",
            "kind": "json-argument",
        },
        "transport": "ajax-json",
    },
    "request_rms_spectrum": {
        "endpoint": "get_rms_spectrum",
        "request_payload": {
            "argument": "data",
            "kind": "json-argument",
        },
        "transport": "ajax-json",
    },
    "request_rms_vs_countrate": {
        "endpoint": "get_rms_vs_countrate",
        "request_payload": {
            "argument": "data",
            "kind": "json-argument",
        },
        "transport": "ajax-json",
    },
    "request_plot_data_from_models": {
        "endpoint": "get_plot_data_from_models",
        "request_payload": {
            "argument": "data",
            "kind": "json-argument",
        },
        "transport": "ajax-json",
    },
    "request_fit_powerspectrum_result": {
        "endpoint": "get_fit_powerspectrum_result",
        "request_payload": {
            "argument": "data",
            "kind": "json-argument",
        },
        "transport": "ajax-json",
    },
    "request_bootstrap_results": {
        "endpoint": "get_bootstrap_results",
        "request_payload": {
            "argument": "data",
            "kind": "json-argument",
        },
        "transport": "ajax-json",
    },
    "request_intermediate_files": {
        "endpoint": "get_intermediate_files",
        "request_payload": {
            "fields": ("filepaths",),
            "kind": "json-object-wrapper",
        },
        "transport": "ajax-json",
    },
    "request_bulk_analisys": {
        "endpoint": "bulk_analisys",
        "request_payload": {
            "argument": "data",
            "kind": "json-argument",
        },
        "transport": "ajax-json",
    },
    "set_config": {
        "endpoint": "set_config",
        "request_payload": {
            "argument": "config",
            "kind": "json-argument",
        },
        "transport": "ajax-json",
    },
    "clear_cache": {
        "endpoint": "clear_cache",
        "request_payload": {
            "kind": "json-null",
        },
        "transport": "ajax-json",
    },
    "request_lomb_scargle_results": {
        "endpoint": "get_lomb_scargle_results",
        "request_payload": {
            "argument": "data",
            "kind": "json-argument",
        },
        "transport": "ajax-json",
    },
    "request_fit_lomb_scargle_result": {
        "endpoint": "get_fit_lomb_scargle_result",
        "request_payload": {
            "argument": "data",
            "kind": "json-argument",
        },
        "transport": "ajax-json",
    },
    "request_pulse_search": {
        "endpoint": "get_pulse_search",
        "request_payload": {
            "argument": "data",
            "kind": "json-argument",
        },
        "transport": "ajax-json",
    },
    "request_phaseogram": {
        "endpoint": "get_phaseogram",
        "request_payload": {
            "argument": "data",
            "kind": "json-argument",
        },
        "transport": "ajax-json",
    },
    "subscribe_to_server_messages": {
        "endpoint": "subscribe",
        "request_payload": {
            "kind": "sse-none",
        },
        "transport": "sse",
    },
}


QUERY_REQUIRED_FIELDS = {
    "get_dataset_schema": ("filename",),
    "get_dataset_header": ("filename",),
    "apply_rmf_file_to_dataset": ("filename", "rmf_filename", "column"),
}


JSON_REQUIRED_FIELDS = {
    "set_config": ("CONFIG",),
    "append_file_to_dataset": ("filename", "nextfile"),
    "get_plot_data": ("filename", "bck_filename", "gti_filename", "filters", "styles", "axis"),
    "get_lightcurve": (
        "filename", "bck_filename", "gti_filename", "filters", "axis", "dt",
        "baseline_opts", "meanflux_opts"),
    "get_joined_lightcurves": (
        "lc0_filename", "lc1_filename", "lc0_bck_filename", "lc1_bck_filename",
        "filters", "axis", "dt"),
    "get_divided_lightcurves_from_colors": (
        "filename", "bck_filename", "gti_filename", "filters", "axis", "dt"),
    "get_divided_lightcurve_ds": (
        "lc0_filename", "lc1_filename", "lc0_bck_filename", "lc1_bck_filename"),
    "get_power_density_spectrum": (
        "filename", "bck_filename", "gti_filename", "filters", "axis", "dt",
        "nsegm", "segment_size", "norm", "type", "df"),
    "get_dynamical_spectrum": (
        "filename", "bck_filename", "gti_filename", "filters", "axis", "dt",
        "nsegm", "segment_size", "norm", "freq_range", "df"),
    "get_cross_spectrum": (
        "filename1", "bck_filename1", "gti_filename1", "filters1", "axis1", "dt1",
        "filename2", "bck_filename2", "gti_filename2", "filters2", "axis2", "dt2",
        "nsegm", "segment_size", "norm", "type"),
    "get_covariance_spectrum": (
        "filename", "bck_filename", "gti_filename", "filters", "dt",
        "ref_band_interest", "energy_range", "n_bands", "std"),
    "get_phase_lag_spectrum": (
        "filename", "bck_filename", "gti_filename", "filters", "axis", "dt",
        "nsegm", "segment_size", "norm", "type", "df", "freq_range",
        "energy_range", "n_bands"),
    "get_rms_spectrum": (
        "filename", "bck_filename", "gti_filename", "filters", "axis", "dt",
        "nsegm", "segment_size", "norm", "type", "df", "freq_range",
        "energy_range", "n_bands", "white_noise"),
    "get_rms_vs_countrate": (
        "filename", "bck_filename", "gti_filename", "filters", "axis", "dt",
        "n_bands", "df", "freq_range", "energy_range", "white_noise"),
    "get_plot_data_from_models": ("models", "x_values"),
    "get_fit_powerspectrum_result": (
        "filename", "bck_filename", "gti_filename", "filters", "axis", "dt",
        "nsegm", "segment_size", "norm", "type", "df", "models"),
    "get_bootstrap_results": (
        "filename", "bck_filename", "gti_filename", "filters", "axis", "dt",
        "nsegm", "segment_size", "norm", "type", "df", "models", "n_iter",
        "mean", "red_noise", "seed"),
    "get_intermediate_files": ("filepaths",),
    "bulk_analisys": ("filenames", "plotConfigs", "outdir"),
    "get_lomb_scargle_results": (
        "filename", "bck_filename", "gti_filename", "filters", "axis", "dt",
        "freq_range", "nyquist_factor", "ls_norm", "samples_per_peak"),
    "get_fit_lomb_scargle_result": (
        "filename", "bck_filename", "gti_filename", "filters", "axis", "dt",
        "freq_range", "nyquist_factor", "ls_norm", "samples_per_peak", "models"),
    "get_pulse_search": (
        "filename", "bck_filename", "gti_filename", "filters", "axis", "dt",
        "freq_range", "mode", "oversampling", "nharm", "nbin", "segment_size"),
    "get_phaseogram": (
        "filename", "bck_filename", "gti_filename", "filters", "axis", "dt",
        "f", "nph", "nt", "fdot", "fddot"),
    "publish": ("message",),
}


OPTIONAL_JSON_FIELDS = {
    "get_lightcurve": ("variance_opts",),
    "get_fit_powerspectrum_result": ("priors", "sampling_params"),
    "get_fit_lomb_scargle_result": ("priors", "sampling_params"),
    "get_phaseogram": ("binary_params",),
}


NUMERIC_JSON_FIELDS = {
    "get_lightcurve": {
        "float": ("dt",),
    },
    "get_joined_lightcurves": {
        "float": ("dt",),
    },
    "get_divided_lightcurves_from_colors": {
        "float": ("dt",),
    },
    "get_power_density_spectrum": {
        "float": ("dt", "nsegm", "segment_size", "df"),
    },
    "get_dynamical_spectrum": {
        "float": ("dt", "nsegm", "segment_size", "df"),
    },
    "get_cross_spectrum": {
        "float": ("dt1", "dt2", "nsegm", "segment_size"),
    },
    "get_covariance_spectrum": {
        "float": ("dt", "std"),
        "integer": ("n_bands",),
    },
    "get_phase_lag_spectrum": {
        "float": ("dt", "nsegm", "segment_size", "df"),
        "integer": ("n_bands",),
    },
    "get_rms_spectrum": {
        "float": ("dt", "nsegm", "segment_size", "df", "white_noise"),
        "integer": ("n_bands",),
    },
    "get_rms_vs_countrate": {
        "float": ("dt", "df", "white_noise"),
        "integer": ("n_bands",),
    },
    "get_fit_powerspectrum_result": {
        "float": ("dt", "nsegm", "segment_size", "df"),
    },
    "get_bootstrap_results": {
        "float": ("dt", "nsegm", "segment_size", "df", "mean"),
        "integer": ("n_iter", "red_noise", "seed"),
    },
    "get_lomb_scargle_results": {
        "float": ("dt",),
        "integer": ("nyquist_factor", "samples_per_peak"),
    },
    "get_fit_lomb_scargle_result": {
        "float": ("dt",),
        "integer": ("nyquist_factor", "samples_per_peak"),
    },
    "get_pulse_search": {
        "float": ("dt", "segment_size"),
        "integer": ("oversampling", "nharm", "nbin"),
    },
    "get_phaseogram": {
        "float": ("dt", "f", "fdot", "fddot"),
        "integer": ("nph", "nt"),
    },
}


JSON_FIELD_TYPES = {
    "set_config": {
        "object": ("CONFIG",),
    },
    "append_file_to_dataset": {
        "string": ("filename", "nextfile"),
    },
    "get_plot_data": {
        "list": ("filters", "axis"),
        "object": ("styles",),
        "string": ("filename", "bck_filename", "gti_filename"),
    },
    "get_lightcurve": {
        "list": ("filters", "axis"),
        "object": ("baseline_opts", "meanflux_opts", "variance_opts"),
        "string": ("filename", "bck_filename", "gti_filename"),
    },
    "get_joined_lightcurves": {
        "list": ("filters", "axis"),
        "string": ("lc0_filename", "lc1_filename", "lc0_bck_filename", "lc1_bck_filename"),
    },
    "get_divided_lightcurves_from_colors": {
        "list": ("filters", "axis"),
        "string": ("filename", "bck_filename", "gti_filename"),
    },
    "get_divided_lightcurve_ds": {
        "string": ("lc0_filename", "lc1_filename", "lc0_bck_filename", "lc1_bck_filename"),
    },
    "get_power_density_spectrum": {
        "list": ("filters", "axis"),
        "string": ("filename", "bck_filename", "gti_filename", "norm", "type"),
    },
    "get_dynamical_spectrum": {
        "list": ("filters", "axis", "freq_range"),
        "string": ("filename", "bck_filename", "gti_filename", "norm"),
    },
    "get_cross_spectrum": {
        "list": ("filters1", "axis1", "filters2", "axis2"),
        "string": (
            "filename1", "bck_filename1", "gti_filename1",
            "filename2", "bck_filename2", "gti_filename2",
            "norm", "type"),
    },
    "get_covariance_spectrum": {
        "list": ("filters", "ref_band_interest", "energy_range"),
        "string": ("filename", "bck_filename", "gti_filename"),
    },
    "get_phase_lag_spectrum": {
        "list": ("filters", "axis", "freq_range", "energy_range"),
        "string": ("filename", "bck_filename", "gti_filename", "norm", "type"),
    },
    "get_rms_spectrum": {
        "list": ("filters", "axis", "freq_range", "energy_range"),
        "string": ("filename", "bck_filename", "gti_filename", "norm", "type"),
    },
    "get_rms_vs_countrate": {
        "list": ("filters", "axis", "freq_range", "energy_range"),
        "string": ("filename", "bck_filename", "gti_filename"),
    },
    "get_plot_data_from_models": {
        "list": ("models", "x_values"),
    },
    "get_fit_powerspectrum_result": {
        "list": ("filters", "axis", "models", "priors"),
        "object": ("sampling_params",),
        "string": ("filename", "bck_filename", "gti_filename", "norm", "type"),
    },
    "get_bootstrap_results": {
        "list": ("filters", "axis", "models"),
        "string": ("filename", "bck_filename", "gti_filename", "norm", "type"),
    },
    "get_intermediate_files": {
        "list": ("filepaths",),
    },
    "bulk_analisys": {
        "list": ("filenames", "plotConfigs"),
        "string": ("outdir",),
    },
    "get_lomb_scargle_results": {
        "list": ("filters", "axis", "freq_range"),
        "string": ("filename", "bck_filename", "gti_filename", "ls_norm"),
    },
    "get_fit_lomb_scargle_result": {
        "list": ("filters", "axis", "freq_range", "models", "priors"),
        "object": ("sampling_params",),
        "string": ("filename", "bck_filename", "gti_filename", "ls_norm"),
    },
    "get_pulse_search": {
        "list": ("filters", "axis", "freq_range"),
        "string": ("filename", "bck_filename", "gti_filename", "mode"),
    },
    "get_phaseogram": {
        "list": ("filters", "axis", "binary_params"),
        "string": ("filename", "bck_filename", "gti_filename"),
    },
    "publish": {
        "string": ("message",),
    },
}


JSON_FIELD_SCHEMAS = {
    "set_config": {
        "server_config": ("CONFIG",),
    },
    "append_file_to_dataset": {
        "non_empty_string": ("filename", "nextfile"),
    },
    "get_plot_data": {
        "axis_list": ("axis",),
        "filter_list": ("filters",),
        "plot_style": ("styles",),
    },
    "get_lightcurve": {
        "axis_pair": ("axis",),
        "filter_list": ("filters",),
        "lightcurve_stat_options": ("baseline_opts", "meanflux_opts"),
        "lightcurve_variance_options": ("variance_opts",),
    },
    "get_joined_lightcurves": {
        "axis_pair": ("axis",),
        "filter_list": ("filters",),
    },
    "get_divided_lightcurves_from_colors": {
        "axis_pair": ("axis",),
        "filter_list": ("filters",),
    },
    "get_power_density_spectrum": {
        "axis_pair": ("axis",),
        "filter_list": ("filters",),
        "pds_norm": ("norm",),
        "pds_type": ("type",),
    },
    "get_dynamical_spectrum": {
        "axis_pair": ("axis",),
        "filter_list": ("filters",),
        "numeric_pair": ("freq_range",),
        "pds_norm": ("norm",),
    },
    "get_cross_spectrum": {
        "axis_pair": ("axis1", "axis2"),
        "filter_list": ("filters1", "filters2"),
        "pds_norm": ("norm",),
        "pds_type": ("type",),
    },
    "get_covariance_spectrum": {
        "filter_list": ("filters",),
        "numeric_pair": ("ref_band_interest", "energy_range"),
    },
    "get_phase_lag_spectrum": {
        "axis_pair": ("axis",),
        "filter_list": ("filters",),
        "numeric_pair": ("freq_range", "energy_range"),
        "pds_norm": ("norm",),
        "pds_type": ("type",),
    },
    "get_rms_spectrum": {
        "axis_pair": ("axis",),
        "filter_list": ("filters",),
        "numeric_pair": ("freq_range", "energy_range"),
        "pds_type": ("type",),
        "rms_norm": ("norm",),
    },
    "get_rms_vs_countrate": {
        "axis_pair": ("axis",),
        "filter_list": ("filters",),
        "numeric_pair": ("freq_range", "energy_range"),
    },
    "get_plot_data_from_models": {
        "non_empty_model_list": ("models",),
        "strictly_increasing_numeric_list": ("x_values",),
    },
    "get_fit_powerspectrum_result": {
        "axis_pair": ("axis",),
        "filter_list": ("filters",),
        "non_empty_model_list": ("models",),
        "pds_norm": ("norm",),
        "pds_type": ("type",),
        "prior_list": ("priors",),
        "sampling_params": ("sampling_params",),
    },
    "get_bootstrap_results": {
        "axis_pair": ("axis",),
        "filter_list": ("filters",),
        "non_empty_model_list": ("models",),
        "pds_norm": ("norm",),
        "pds_type": ("type",),
    },
    "get_intermediate_files": {
        "string_list": ("filepaths",),
    },
    "bulk_analisys": {
        "non_empty_string": ("outdir",),
        "plot_config_list": ("plotConfigs",),
        "string_list": ("filenames",),
    },
    "get_lomb_scargle_results": {
        "axis_pair": ("axis",),
        "filter_list": ("filters",),
        "lomb_scargle_norm": ("ls_norm",),
        "numeric_pair": ("freq_range",),
    },
    "get_fit_lomb_scargle_result": {
        "axis_pair": ("axis",),
        "filter_list": ("filters",),
        "lomb_scargle_norm": ("ls_norm",),
        "non_empty_model_list": ("models",),
        "numeric_pair": ("freq_range",),
        "prior_list": ("priors",),
        "sampling_params": ("sampling_params",),
    },
    "get_pulse_search": {
        "axis_pair": ("axis",),
        "filter_list": ("filters",),
        "numeric_pair": ("freq_range",),
        "pulse_search_mode": ("mode",),
    },
    "get_phaseogram": {
        "axis_pair": ("axis",),
        "filter_list": ("filters",),
        "numeric_triple": ("binary_params",),
    },
}


JSON_CROSS_FIELD_SCHEMAS = {
    "get_fit_powerspectrum_result": ("model_prior_alignment",),
    "get_fit_lomb_scargle_result": ("model_prior_alignment",),
}


NO_REQUEST_PAYLOAD_KINDS = {
    "clear_cache": "json-null",
    "subscribe": "sse-none",
}

NO_REQUEST_FIELD_ENDPOINTS = set(NO_REQUEST_PAYLOAD_KINDS)

ENDPOINT_HTTP_METHODS = {
    "upload": ("GET", "POST"),
    "set_config": ("POST",),
    "clear_cache": ("POST",),
    "get_dataset_schema": ("GET",),
    "get_dataset_header": ("GET",),
    "append_file_to_dataset": ("POST",),
    "apply_rmf_file_to_dataset": ("GET",),
    "get_plot_data": ("POST",),
    "get_lightcurve": ("POST",),
    "get_joined_lightcurves": ("POST",),
    "get_divided_lightcurves_from_colors": ("POST",),
    "get_divided_lightcurve_ds": ("POST",),
    "get_power_density_spectrum": ("POST",),
    "get_dynamical_spectrum": ("POST",),
    "get_cross_spectrum": ("POST",),
    "get_covariance_spectrum": ("POST",),
    "get_phase_lag_spectrum": ("POST",),
    "get_rms_spectrum": ("POST",),
    "get_rms_vs_countrate": ("POST",),
    "get_plot_data_from_models": ("POST",),
    "get_fit_powerspectrum_result": ("POST",),
    "get_bootstrap_results": ("POST",),
    "get_intermediate_files": ("POST",),
    "bulk_analisys": ("POST",),
    "get_lomb_scargle_results": ("POST",),
    "get_fit_lomb_scargle_result": ("POST",),
    "get_pulse_search": ("POST",),
    "get_phaseogram": ("POST",),
    "publish": ("POST",),
    "subscribe": ("GET",),
}


REQUEST_VALIDATION_ERROR_CONTRACTS = {
    "expected_json_body": {
        "status": 400,
        "location": "body",
    },
    "expected_json_object": {
        "status": 400,
        "location": "body",
    },
    "expected_json_null": {
        "status": 400,
        "location": "body",
    },
    "missing_json_field": {
        "status": 400,
        "location": "json",
    },
    "missing_form_file": {
        "status": 400,
        "location": "form",
    },
    "missing_query_parameter": {
        "status": 400,
        "location": "query",
    },
    "invalid_numeric_field": {
        "status": 400,
        "location": "json",
    },
    "invalid_json_field_type": {
        "status": 400,
        "location": "json",
    },
    "invalid_json_field_schema": {
        "status": 400,
        "location": "json",
    },
}


ENDPOINT_ERROR_CONTRACTS = {
    "endpoint_error": {
        "status": 400,
        "location": "endpoint",
    },
}


ENGINE_ERROR_CONTRACTS = {
    "engine_error": {
        "status": 200,
        "location": "engine",
    },
}


SUCCESS_RESPONSE_CONTRACTS = {
    "upload": {
        "kind": "filename-list",
    },
    "set_config": {
        "kind": "plain-text",
        "contains": (
            "IS_LOCAL_SERVER",
            "MAX_PLOT_POINTS",
            "PRECISION",
            "TIME_COLUMN",
            "EVENTS_STRING",
            "GTI_STRING",
            "FRACEXP_LIMIT",
        ),
    },
    "clear_cache": {
        "kind": "empty-text",
    },
    "get_dataset_schema": {
        "kind": "hdu-column-schema",
        "required_top_level": ("EVENTS",),
    },
    "get_dataset_header": {
        "kind": "hdu-header-map",
        "required_top_level": ("EVENTS", "GTI"),
    },
    "apply_rmf_file_to_dataset": {
        "kind": "energy-channel-map",
    },
    "get_plot_data": {
        "kind": "series-list",
        "series": ("x", "y", "gti_start", "gti_stop", "amplitude"),
        "numeric_series": ("x", "y", "gti_start", "gti_stop", "amplitude"),
        "series_length_relations": (
            ("y", "x", 0),
            ("amplitude", "x", 0),
            ("gti_stop", "gti_start", 0),
        ),
    },
    "append_file_to_dataset": {
        "kind": "cache-key-string",
    },
    "get_lightcurve": {
        "kind": "series-list",
        "series": (
            "time",
            "count_rate",
            "count_rate_error",
            "gti_start",
            "gti_stop",
            "baseline",
            "meanflux",
            "chunk_times",
            "chunk_lengths",
            "mean",
            "mean_error",
            "excess_variance",
            "excess_variance_error",
            "excess_variance_mean",
            "excess_variance_mean_error",
            "fractional_rms",
            "fractional_rms_error",
            "fractional_rms_mean",
            "fractional_rms_mean_error",
            "chunk_mean_times",
            "chunk_mean_lengths",
            "confidences",
            "warnings",
        ),
        "numeric_series": (
            "time",
            "count_rate",
            "count_rate_error",
            "gti_start",
            "gti_stop",
            "baseline",
            "meanflux",
            "chunk_times",
            "chunk_lengths",
            "mean",
            "mean_error",
            "excess_variance",
            "excess_variance_error",
            "excess_variance_mean",
            "excess_variance_mean_error",
            "fractional_rms",
            "fractional_rms_error",
            "fractional_rms_mean",
            "fractional_rms_mean_error",
            "chunk_mean_times",
            "chunk_mean_lengths",
            "confidences",
        ),
        "strictly_increasing_series": ("time", "gti_start", "gti_stop"),
        "series_length_relations": (
            ("count_rate", "time", 0),
            ("count_rate_error", "time", 0),
            ("baseline", "time", 0),
            ("meanflux", "time", 0),
            ("gti_stop", "gti_start", 0),
            ("chunk_lengths", "chunk_times", 0),
            ("mean_error", "mean", 0),
            ("excess_variance_error", "excess_variance", 0),
            ("excess_variance_mean_error", "excess_variance_mean", 0),
            ("fractional_rms_error", "fractional_rms", 0),
            ("fractional_rms_mean_error", "fractional_rms_mean", 0),
            ("chunk_mean_lengths", "chunk_mean_times", 0),
        ),
        "string_series": ("warnings",),
    },
    "get_power_density_spectrum": {
        "kind": "series-list",
        "series": ("frequency", "power", "duration", "warnings"),
        "numeric_series": ("frequency", "power", "duration"),
        "strictly_increasing_series": ("frequency",),
        "series_length_relations": (("power", "frequency", 0),),
        "string_series": ("warnings",),
    },
    "get_fit_powerspectrum_result": {
        "kind": "fit-result",
        "series": ("parameters", "statistics"),
        "parameter_fields": ("index", "name", "opt", "err"),
        "integer_parameter_fields": ("index",),
        "numeric_parameter_fields": ("opt", "err"),
        "string_parameter_fields": ("name",),
        "boolean_parameter_fields": ("fixed",),
        "statistics_fields": ("deviance", "aic", "bic", "merit", "dof", "dof_ratio"),
        "optional_statistics_fields": ("sobs", "sexp", "ssd"),
    },
    "get_bootstrap_results": {
        "kind": "series-list",
        "series": ("parameter_errors", "power_means", "power_errors"),
        "numeric_series": ("power_means", "power_errors"),
        "series_length_relations": (("power_errors", "power_means", 0),),
        "parameter_error_object_series": ("parameter_errors",),
    },
    "get_dynamical_spectrum": {
        "kind": "series-list",
        "series": ("frequency", "power_by_time", "time", "duration", "warnings"),
        "numeric_series": ("frequency", "time", "duration"),
        "strictly_increasing_series": ("frequency", "time"),
        "series_length_relations": (("power_by_time", "time", 0),),
        "numeric_value_object_series": ("power_by_time",),
        "numeric_value_object_dimensions": {"power_by_time": {"columns": "frequency"}},
        "string_series": ("warnings",),
    },
    "get_lomb_scargle_results": {
        "kind": "series-list",
        "series": ("frequency", "power", "duration", "warnings"),
        "numeric_series": ("frequency", "power", "duration"),
        "strictly_increasing_series": ("frequency",),
        "series_length_relations": (("power", "frequency", 0),),
        "string_series": ("warnings",),
    },
    "get_fit_lomb_scargle_result": {
        "kind": "fit-result",
        "series": ("parameters", "statistics"),
        "parameter_fields": ("index", "name", "opt", "err"),
        "integer_parameter_fields": ("index",),
        "numeric_parameter_fields": ("opt", "err"),
        "string_parameter_fields": ("name",),
        "boolean_parameter_fields": ("fixed",),
        "statistics_fields": (
            "deviance",
            "aic",
            "bic",
            "merit",
            "dof",
            "dof_ratio",
            "sobs",
            "sexp",
            "ssd",
        ),
    },
    "get_pulse_search": {
        "kind": "series-list",
        "series": ("frequency", "statistic", "candidate_frequency", "candidate_statistic"),
        "numeric_series": ("frequency", "statistic", "candidate_frequency", "candidate_statistic"),
        "strictly_increasing_series": ("frequency",),
        "series_length_relations": (
            ("statistic", "frequency", 0),
            ("candidate_statistic", "candidate_frequency", 0),
        ),
    },
    "get_phaseogram": {
        "kind": "series-list",
        "series": ("phaseogram", "phases", "times", "mean_phases", "profile", "error_dist"),
        "numeric_series": ("phases", "times", "mean_phases", "profile", "error_dist"),
        "strictly_increasing_series": ("phases", "times", "mean_phases"),
        "numeric_matrix_series": ("phaseogram",),
        "rectangular_numeric_matrix_series": ("phaseogram",),
        "matrix_row_counts": {"phaseogram": 8},
        "series_length_relations": (
            ("mean_phases", "phases", -1),
            ("profile", "times", -1),
        ),
        "matrix_dimensions": {
            "phaseogram": {"rows": "profile", "columns": "mean_phases"},
        },
    },
    "get_divided_lightcurves_from_colors": {
        "kind": "series-list",
        "series": ("total_count_rate", "color_ratio", "time", "gti_start", "gti_stop"),
        "numeric_series": ("total_count_rate", "color_ratio", "time", "gti_start", "gti_stop"),
        "strictly_increasing_series": ("time", "gti_start", "gti_stop"),
        "series_length_relations": (
            ("total_count_rate", "time", 0),
            ("color_ratio", "time", 0),
            ("gti_stop", "gti_start", 0),
        ),
    },
    "get_cross_spectrum": {
        "kind": "series-list",
        "series": ("frequency", "power", "time_lag", "coherence", "duration", "warnings"),
        "numeric_series": ("frequency", "power", "duration"),
        "strictly_increasing_series": ("frequency",),
        "series_length_relations": (("power", "frequency", 0),),
        "numeric_matrix_series": ("time_lag", "coherence"),
        "matrix_row_counts": {"time_lag": 2, "coherence": 2},
        "matrix_row_dimensions": {
            "time_lag": {"columns": "frequency", "rows": (0, 1), "optional_empty_rows": (1,)},
            "coherence": {"columns": "frequency", "rows": (0, 1), "optional_empty_rows": (1,)},
        },
        "string_series": ("warnings",),
    },
    "get_covariance_spectrum": {
        "kind": "series-list",
        "series": ("energy", "covariance"),
        "numeric_series": ("energy", "covariance"),
        "strictly_increasing_series": ("energy",),
        "series_length_relations": (("covariance", "energy", 0),),
    },
    "get_phase_lag_spectrum": {
        "kind": "series-list",
        "series": ("energy", "phase_lag", "duration", "warnings", "frequency_range"),
        "numeric_series": ("energy", "phase_lag", "duration", "frequency_range"),
        "strictly_increasing_series": ("energy", "frequency_range"),
        "series_length_relations": (("phase_lag", "energy", 0),),
        "string_series": ("warnings",),
    },
    "get_rms_spectrum": {
        "kind": "series-list",
        "series": ("energy", "rms", "duration", "warnings", "frequency_range", "auto_white_noise"),
        "scalar_series": ("auto_white_noise",),
        "numeric_series": ("energy", "rms", "duration", "frequency_range"),
        "strictly_increasing_series": ("energy", "frequency_range"),
        "series_length_relations": (("rms", "energy", 0),),
        "string_series": ("warnings",),
    },
    "get_rms_vs_countrate": {
        "kind": "series-list",
        "series": ("count_rate", "rms", "duration", "warnings", "frequency_range", "auto_white_noise"),
        "scalar_series": ("auto_white_noise",),
        "numeric_series": ("count_rate", "rms", "duration", "frequency_range"),
        "strictly_increasing_series": ("count_rate", "frequency_range"),
        "series_length_relations": (("rms", "count_rate", 0),),
        "string_series": ("warnings",),
    },
    "get_joined_lightcurves": {
        "kind": "series-list",
        "series": ("lightcurve_0", "lightcurve_1"),
        "numeric_series": ("lightcurve_0", "lightcurve_1"),
        "series_length_relations": (("lightcurve_1", "lightcurve_0", 0),),
    },
    "get_plot_data_from_models": {
        "kind": "series-list",
        "series": ("model_values", "summed_values"),
        "numeric_series": ("model_values", "summed_values"),
        "series_length_relations": (("summed_values", "model_values", 0),),
    },
    "get_intermediate_files": {
        "kind": "filename-list",
    },
    "bulk_analisys": {
        "kind": "bulk-analysis-result",
    },
    "get_divided_lightcurve_ds": {
        "kind": "cache-key-string",
    },
    "publish": {
        "kind": "empty-text",
    },
    "subscribe": {
        "kind": "sse-stream",
        "initial_comment": ": connected",
    },
}


def declared_contract_endpoints():
    endpoints = set(FORM_REQUIRED_FIELDS)
    endpoints.update(QUERY_REQUIRED_FIELDS)
    endpoints.update(JSON_REQUIRED_FIELDS)
    endpoints.update(NO_REQUEST_FIELD_ENDPOINTS)
    return endpoints
