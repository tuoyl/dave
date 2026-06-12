#!/usr/bin/python
# -*- coding: utf-8 -*-
from flask import Flask, current_app, render_template, request, session

import json
import sys
import os
import logging
from werkzeug.exceptions import HTTPException

import matplotlib
matplotlib.use(os.environ.get('DAVE_SERVER_MPL_BACKEND', 'Agg'), force=True)

import utils.dave_endpoint as DaveEndpoint
import utils.dataset_cache as DsCache
import utils.gevent_helper as GeHelper
import random
from utils.np_encoder import NPEncoder
from utils.endpoint_contracts import (
    FORM_REQUIRED_FIELDS,
    JSON_CROSS_FIELD_SCHEMAS,
    JSON_FIELD_SCHEMAS,
    JSON_FIELD_TYPES,
    JSON_REQUIRED_FIELDS,
    QUERY_REQUIRED_FIELDS,
)
from utils.request_validation import (
    RequestValidationError,
    ROUTE_PARAM_LIMITS,
    optional_json_value,
    require_form_files,
    require_json_cross_field_schemas,
    require_json_field_schemas,
    require_json_field_types,
    require_json_keys,
    require_json_null,
    require_query_args,
    parse_bounded_positive_float,
    parse_bounded_positive_int,
    parse_float,
    parse_int,
    parse_positive_float,
    parse_positive_int,
)
from config import CONFIG

APP_ROOT = os.path.dirname(os.path.abspath(__file__))


def parse_server_port(port_value):
    try:
        port = int(port_value)
    except (TypeError, ValueError):
        raise ValueError("Invalid server port: %s" % port_value)

    if port < 1 or port > 65535:
        raise ValueError("Invalid server port: %s" % port_value)
    return port


def parse_server_args(argv):
    parsed_logsdir = "."
    parsed_scriptdir = APP_ROOT
    parsed_server_port = 5000
    parsed_build_version = "0"

    if len(argv) > 1 and argv[1] != "":
        parsed_logsdir = argv[1]
    if len(argv) > 2 and argv[2] != "":
        parsed_scriptdir = argv[2]
    if len(argv) > 3 and argv[3] != "":
        parsed_server_port = parse_server_port(argv[3])
    if len(argv) > 4 and argv[4] != "":
        parsed_build_version = argv[4]

    return parsed_logsdir, parsed_scriptdir, parsed_server_port, parsed_build_version


if __name__ == '__main__':
    logsdir, scriptdir, server_port, build_version = parse_server_args(sys.argv)
else:
    logsdir, scriptdir, server_port, build_version = parse_server_args(())

def resolve_resource_paths(scripts_directory=None):
    scripts_directory = scripts_directory or scriptdir
    return (
        os.path.join(scripts_directory, "../resources/templates"),
        os.path.join(scripts_directory, "../resources/static"),
    )


def configure_server_logging(logs_directory, scripts_directory):
    logs_path = os.path.join(logs_directory, 'flaskserver.log')
    templates_path, _ = resolve_resource_paths(scripts_directory)
    logging.basicConfig(filename=logs_path, level=logging.DEBUG)
    logging.info("Logs file is " + logs_path)
    logging.info("Templates dir is " + templates_path)
    return logs_path, templates_path


configure_server_logging(logsdir, scriptdir)


def resolve_uploads_target(app_root=None):
    app_root = app_root or APP_ROOT
    return os.path.join(app_root, 'uploadeddataset')


UPLOADS_TARGET = resolve_uploads_target()


def make_flask_app(scripts_directory=None):
    templates_path, static_path = resolve_resource_paths(scripts_directory)
    return Flask("dave_srv",
            template_folder=templates_path,
            static_folder=static_path)


def configure_app(flask_app, testing=False, config=None):
    flask_app.secret_key = os.urandom(24)
    flask_app.json_encoder = NPEncoder
    flask_app.config['JSONIFY_PRETTYPRINT_REGULAR'] = False
    flask_app.config["TESTING"] = testing
    if config:
        flask_app.config.update(config)
    return flask_app


app = configure_app(make_flask_app())


def create_app(testing=False, config=None, scripts_directory=None):
    isolated_app = configure_app(
        make_flask_app(scripts_directory=scripts_directory),
        testing=testing,
        config=config,
    )
    for rule in app.url_map.iter_rules():
        if rule.endpoint == "static":
            continue
        isolated_app.add_url_rule(
            rule.rule,
            endpoint=rule.endpoint,
            view_func=app.view_functions[rule.endpoint],
            methods=rule.methods,
            defaults=rule.defaults,
            strict_slashes=rule.strict_slashes,
        )
    register_error_handlers(isolated_app)
    return isolated_app


def json_response(payload, status=200):
    return current_app.response_class(
        json.dumps(payload, cls=NPEncoder),
        status=status,
        mimetype='application/json')


def require_route_json(endpoint_name):
    payload = require_json_keys(request, *JSON_REQUIRED_FIELDS[endpoint_name])
    payload = require_json_field_types(payload, JSON_FIELD_TYPES.get(endpoint_name, {}))
    payload = require_json_field_schemas(payload, JSON_FIELD_SCHEMAS.get(endpoint_name, {}))
    return require_json_cross_field_schemas(
        payload,
        JSON_CROSS_FIELD_SCHEMAS.get(endpoint_name, ()),
    )


def require_route_query(endpoint_name):
    return require_query_args(request, *QUERY_REQUIRED_FIELDS[endpoint_name])


def require_route_form_files(endpoint_name):
    return require_form_files(request, *FORM_REQUIRED_FIELDS[endpoint_name])


def require_route_json_null():
    return require_json_null(request)

# ------ Flask Server Profiler -----
# from werkzeug.contrib.profiler import ProfilerMiddleware
# app.config['PROFILE'] = True
# app.wsgi_app = ProfilerMiddleware(app.wsgi_app, restrictions=[10])
# ------ END Flask Server Profiler -----

# ------ Configure HTTP Compression -----
# Tested on DAVE but the doesn't improves performance,
# sure is a good choice for improving DAVE if runs on a remote server
# Change environment.yml to add to pip: "- flask-compress==1.4.0"
# Add import: "from flask_compress import Compress",
# Uncomment following code:
# COMPRESS_MIMETYPES = ['text/html', 'text/css', 'text/xml', 'application/json', 'application/javascript']
# COMPRESS_LEVEL = 6
# COMPRESS_MIN_SIZE = 500
# Compress(app)
# ------ END Configure HTTP Compression -----

# Routes methods
@app.route('/upload', methods=['GET', 'POST'])
def upload():
    files = require_route_form_files('upload')
    return DaveEndpoint.upload(files.getlist("file"), UPLOADS_TARGET)


@app.route('/set_config', methods=['POST'])
def set_config():
    payload = require_route_json('set_config')
    DsCache.clear()
    return CONFIG.set_config(payload['CONFIG'])

@app.route('/clear_cache', methods=['POST'])
def clear_cache():
    require_route_json_null()
    DsCache.clear()
    return ""


@app.route('/get_dataset_schema', methods=['GET'])
def get_dataset_schema():
    args = require_route_query('get_dataset_schema')
    return DaveEndpoint.get_dataset_schema(args['filename'], UPLOADS_TARGET)


@app.route('/get_dataset_header', methods=['GET'])
def get_dataset_header():
    args = require_route_query('get_dataset_header')
    return DaveEndpoint.get_dataset_header(args['filename'], UPLOADS_TARGET)


@app.route('/append_file_to_dataset', methods=['POST'])
def append_file_to_dataset():
    payload = require_route_json('append_file_to_dataset')
    return DaveEndpoint.append_file_to_dataset(payload['filename'], payload['nextfile'], UPLOADS_TARGET)


@app.route('/apply_rmf_file_to_dataset', methods=['GET'])
def apply_rmf_file_to_dataset():
    args = require_route_query('apply_rmf_file_to_dataset')
    return DaveEndpoint.apply_rmf_file_to_dataset(
        args['filename'], args['rmf_filename'], args['column'], UPLOADS_TARGET)


@app.route('/get_plot_data', methods=['POST'])
def get_plot_data():
    payload = require_route_json('get_plot_data')
    return DaveEndpoint.get_plot_data(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['styles'], payload['axis'])


@app.route('/get_lightcurve', methods=['POST'])
def get_lightcurve():
    payload = require_route_json('get_lightcurve')
    return DaveEndpoint.get_lightcurve(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'),
            payload['baseline_opts'], payload['meanflux_opts'],
            optional_json_value(payload, 'variance_opts'))


@app.route('/get_joined_lightcurves', methods=['POST'])
def get_joined_lightcurves():
    payload = require_route_json('get_joined_lightcurves')
    return DaveEndpoint.get_joined_lightcurves(payload['lc0_filename'],
            payload['lc1_filename'], payload['lc0_bck_filename'],
            payload['lc1_bck_filename'], UPLOADS_TARGET, payload['filters'],
            payload['axis'], parse_float(payload['dt'], 'dt'))


@app.route('/get_divided_lightcurves_from_colors', methods=['POST'])
def get_divided_lightcurves_from_colors():
    payload = require_route_json('get_divided_lightcurves_from_colors')
    return DaveEndpoint.get_divided_lightcurves_from_colors(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'))


@app.route('/get_divided_lightcurve_ds', methods=['POST'])
def get_divided_lightcurve_ds():
    payload = require_route_json('get_divided_lightcurve_ds')
    return DaveEndpoint.get_divided_lightcurve_ds(payload['lc0_filename'],
            payload['lc1_filename'], payload['lc0_bck_filename'],
            payload['lc1_bck_filename'], UPLOADS_TARGET)


@app.route('/get_power_density_spectrum', methods=['POST'])
def get_power_density_spectrum():
    payload = require_route_json('get_power_density_spectrum')
    return DaveEndpoint.get_power_density_spectrum(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'),
            parse_float(payload['nsegm'], 'nsegm'), parse_float(payload['segment_size'], 'segment_size'),
            payload['norm'], payload['type'], parse_float(payload['df'], 'df'))


@app.route('/get_dynamical_spectrum', methods=['POST'])
def get_dynamical_spectrum():
    payload = require_route_json('get_dynamical_spectrum')
    return DaveEndpoint.get_dynamical_spectrum(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'),
            parse_float(payload['nsegm'], 'nsegm'), parse_float(payload['segment_size'], 'segment_size'),
            payload['norm'], payload['freq_range'], parse_float(payload['df'], 'df'))


@app.route('/get_cross_spectrum', methods=['POST'])
def get_cross_spectrum():
    payload = require_route_json('get_cross_spectrum')
    return DaveEndpoint.get_cross_spectrum(payload['filename1'],
            payload['bck_filename1'], payload['gti_filename1'],
            payload['filters1'], payload['axis1'], parse_float(payload['dt1'], 'dt1'),
            payload['filename2'], payload['bck_filename2'], payload['gti_filename2'],
            payload['filters2'], payload['axis2'], parse_float(payload['dt2'], 'dt2'),
            UPLOADS_TARGET, parse_float(payload['nsegm'], 'nsegm'),
            parse_float(payload['segment_size'], 'segment_size'),
            payload['norm'], payload['type'])


@app.route('/get_covariance_spectrum', methods=['POST'])
def get_covariance_spectrum():
    payload = require_route_json('get_covariance_spectrum')
    return DaveEndpoint.get_covariance_spectrum(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], payload['filters'],
            UPLOADS_TARGET, parse_float(payload['dt'], 'dt'), payload['ref_band_interest'],
            payload['energy_range'],
            parse_bounded_positive_int(payload['n_bands'], 'n_bands', CONFIG.MAX_PLOT_POINTS),
            parse_float(payload['std'], 'std'))


@app.route('/get_phase_lag_spectrum', methods=['POST'])
def get_phase_lag_spectrum():
    payload = require_route_json('get_phase_lag_spectrum')
    return DaveEndpoint.get_phase_lag_spectrum(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'),
            parse_float(payload['nsegm'], 'nsegm'), parse_float(payload['segment_size'], 'segment_size'),
            payload['norm'], payload['type'], parse_float(payload['df'], 'df'),
            payload['freq_range'], payload['energy_range'],
            parse_bounded_positive_int(payload['n_bands'], 'n_bands', CONFIG.MAX_PLOT_POINTS))


@app.route('/get_rms_spectrum', methods=['POST'])
def get_rms_spectrum():
    payload = require_route_json('get_rms_spectrum')
    return DaveEndpoint.get_rms_spectrum(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'),
            parse_float(payload['nsegm'], 'nsegm'), parse_float(payload['segment_size'], 'segment_size'),
            payload['norm'], payload['type'], parse_float(payload['df'], 'df'),
            payload['freq_range'], payload['energy_range'],
            parse_bounded_positive_int(payload['n_bands'], 'n_bands', CONFIG.MAX_PLOT_POINTS),
            parse_float(payload['white_noise'], 'white_noise'))


@app.route('/get_rms_vs_countrate', methods=['POST'])
def get_rms_vs_countrate():
    payload = require_route_json('get_rms_vs_countrate')
    return DaveEndpoint.get_rms_vs_countrate(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'),
            parse_bounded_positive_int(payload['n_bands'], 'n_bands', CONFIG.MAX_PLOT_POINTS),
            parse_float(payload['df'], 'df'),
            payload['freq_range'], payload['energy_range'],
            parse_float(payload['white_noise'], 'white_noise'))


@app.route('/get_plot_data_from_models', methods=['POST'])
def get_plot_data_from_models():
    payload = require_route_json('get_plot_data_from_models')
    return DaveEndpoint.get_plot_data_from_models(payload['models'], payload['x_values'])


@app.route('/get_fit_powerspectrum_result', methods=['POST'])
def get_fit_powerspectrum_result():
    payload = require_route_json('get_fit_powerspectrum_result')
    return DaveEndpoint.get_fit_powerspectrum_result(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'),
            parse_float(payload['nsegm'], 'nsegm'), parse_float(payload['segment_size'], 'segment_size'),
            payload['norm'], payload['type'], parse_float(payload['df'], 'df'),
            payload['models'], optional_json_value(payload, 'priors'),
            optional_json_value(payload, 'sampling_params'))


@app.route('/get_bootstrap_results', methods=['POST'])
def get_bootstrap_results():
    payload = require_route_json('get_bootstrap_results')
    return DaveEndpoint.get_bootstrap_results(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'),
            parse_float(payload['nsegm'], 'nsegm'), parse_float(payload['segment_size'], 'segment_size'),
            payload['norm'], payload['type'], parse_float(payload['df'], 'df'),
            payload['models'], parse_bounded_positive_int(
                payload['n_iter'], 'n_iter', ROUTE_PARAM_LIMITS["bootstrap_n_iter"]),
            parse_float(payload['mean'], 'mean'), parse_int(payload['red_noise'], 'red_noise'),
            parse_int(payload['seed'], 'seed'))


@app.route('/get_intermediate_files', methods=['POST'])
def get_intermediate_files():
    payload = require_route_json('get_intermediate_files')
    return DaveEndpoint.get_intermediate_files(payload['filepaths'], UPLOADS_TARGET)


@app.route('/bulk_analisys', methods=['POST'])
def bulk_analisys():
    payload = require_route_json('bulk_analisys')
    return DaveEndpoint.bulk_analisys(payload['filenames'], payload['plotConfigs'],
            payload['outdir'], UPLOADS_TARGET)


@app.route('/get_lomb_scargle_results', methods=['POST'])
def get_lomb_scargle_results():
    payload = require_route_json('get_lomb_scargle_results')
    return DaveEndpoint.get_lomb_scargle_results(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'),
            payload['freq_range'],
            parse_bounded_positive_int(
                payload['nyquist_factor'], 'nyquist_factor',
                ROUTE_PARAM_LIMITS["lomb_scargle_control"]),
            payload['ls_norm'],
            parse_bounded_positive_int(
                payload['samples_per_peak'], 'samples_per_peak',
                ROUTE_PARAM_LIMITS["lomb_scargle_control"]))


@app.route('/get_fit_lomb_scargle_result', methods=['POST'])
def get_fit_lomb_scargle_result():
    payload = require_route_json('get_fit_lomb_scargle_result')
    return DaveEndpoint.get_fit_lomb_scargle_result(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'),
            payload['freq_range'],
            parse_bounded_positive_int(
                payload['nyquist_factor'], 'nyquist_factor',
                ROUTE_PARAM_LIMITS["lomb_scargle_control"]),
            payload['ls_norm'],
            parse_bounded_positive_int(
                payload['samples_per_peak'], 'samples_per_peak',
                ROUTE_PARAM_LIMITS["lomb_scargle_control"]),
            payload['models'], optional_json_value(payload, 'priors'),
            optional_json_value(payload, 'sampling_params'))


@app.route('/get_pulse_search', methods=['POST'])
def get_pulse_search():
    payload = require_route_json('get_pulse_search')
    return DaveEndpoint.get_pulse_search(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'),
            payload['freq_range'], payload['mode'], parse_positive_int(payload['oversampling'], 'oversampling'),
            parse_positive_int(payload['nharm'], 'nharm'), parse_positive_int(payload['nbin'], 'nbin'),
            parse_bounded_positive_float(
                payload['segment_size'], 'segment_size',
                ROUTE_PARAM_LIMITS["pulse_search_segment_size"]))


@app.route('/get_phaseogram', methods=['POST'])
def get_phaseogram():
    payload = require_route_json('get_phaseogram')
    return DaveEndpoint.get_phaseogram(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'),
            parse_float(payload['f'], 'f'),
            parse_bounded_positive_int(
                payload['nph'], 'nph', ROUTE_PARAM_LIMITS["phaseogram_nph"]),
            parse_bounded_positive_int(
                payload['nt'], 'nt', ROUTE_PARAM_LIMITS["phaseogram_nt"]),
            parse_float(payload['fdot'], 'fdot'),
            parse_float(payload['fddot'], 'fddot'),
            optional_json_value(payload, 'binary_params'))


# Receives a message from client and send it to all subscribers
@app.route("/publish", methods=['POST'])
def publish():
    payload = require_route_json('publish')
    GeHelper.publish(payload['message'])
    return ""


@app.route("/subscribe")
def subscribe():
    return GeHelper.subscribe()


@app.route('/')
def root():
    return render_template("master_page.html", get_version=get_version)


@app.route('/shutdown')
def shutdown():
    logging.info('Server shutting down...')
    if shutdown_server():
        return 'Server shutting down...'
    return 'Server shutdown unavailable', 503


def get_version():
    if CONFIG.USE_JAVASCRIPT_CACHE:
        return build_version
    else:
        return str(random.randint(0, CONFIG.BIG_NUMBER))


# Shutdown flask server
def shutdown_server():
    func = request.environ.get('werkzeug.server.shutdown')
    if func is None:
        logging.warning('shutdown_server: Not running with the Werkzeug Server')
        return False
    func()
    return True


# Setting error handler
def http_error_handler(error):
    try:
        logging.error('ERROR: http_error_handler ' + str(error))
        if isinstance(error, RequestValidationError):
            return json_response(error.to_payload(), error.code)
        status = error.code if isinstance(error, HTTPException) else 500
        message = error.description if isinstance(error, HTTPException) else str(error)
        return json_response(dict(error=message), status)
    except Exception as handler_error:
        logging.exception('ERROR: http_error_handler failed: %s' % handler_error)
        return current_app.response_class(
            '{"error": "Internal server error"}',
            status=500,
            mimetype='application/json')


def register_error_handlers(flask_app):
    for error in (400, 401, 403, 404, 500):
        flask_app.register_error_handler(error, http_error_handler)


def run_server(flask_app=app, port=None, debug=None):
    selected_port = server_port if port is None else port
    selected_debug = CONFIG.DEBUG_MODE if debug is None else debug

    GeHelper.start(selected_port, flask_app)
    return flask_app.run(debug=selected_debug, threaded=True)


register_error_handlers(app)

if __name__ == '__main__':
    run_server(app)
