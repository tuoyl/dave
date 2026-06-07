FORM_REQUIRED_FIELDS = {
    "upload": ("file",),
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


NO_REQUEST_FIELD_ENDPOINTS = {
    "clear_cache",
    "subscribe",
}


def declared_contract_endpoints():
    endpoints = set(FORM_REQUIRED_FIELDS)
    endpoints.update(QUERY_REQUIRED_FIELDS)
    endpoints.update(JSON_REQUIRED_FIELDS)
    endpoints.update(NO_REQUEST_FIELD_ENDPOINTS)
    return endpoints
