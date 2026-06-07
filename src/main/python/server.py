#!/usr/bin/python
# -*- coding: utf-8 -*-
from flask import Flask, render_template, request, session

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
from utils.request_validation import require_json_keys, require_query_args, parse_float, parse_int
from config import CONFIG

APP_ROOT = os.path.dirname(os.path.abspath(__file__))

logsdir = "."
if __name__ == '__main__' and len(sys.argv) > 1 and sys.argv[1] != "":
    logsdir = sys.argv[1]

scriptdir = APP_ROOT
if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[2] != "":
    scriptdir = sys.argv[2]

server_port = 5000
if __name__ == '__main__' and len(sys.argv) > 3 and sys.argv[3] != "":
    server_port = int(sys.argv[3])

build_version = "0"
if __name__ == '__main__' and len(sys.argv) > 4 and sys.argv[4] != "":
    build_version = sys.argv[4]

logging.basicConfig(filename=logsdir + '/flaskserver.log', level=logging.DEBUG)
logging.info("Logs file is " + logsdir + "/flaskserver.log")
logging.info("Templates dir is " + scriptdir + "/../resources/templates")

app = Flask("dave_srv",
            template_folder=scriptdir + "/../resources/templates",
            static_folder=scriptdir + "/../resources/static")

UPLOADS_TARGET = os.path.join(APP_ROOT, 'uploadeddataset')

app.secret_key = os.urandom(24)

app.json_encoder = NPEncoder
app.config['JSONIFY_PRETTYPRINT_REGULAR'] = False


def create_app(testing=False, config=None):
    app.config["TESTING"] = testing
    if config:
        app.config.update(config)
    return app


def json_response(payload, status=200):
    return app.response_class(
        json.dumps(payload, cls=NPEncoder),
        status=status,
        mimetype='application/json')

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
    return DaveEndpoint.upload(request.files.getlist("file"), UPLOADS_TARGET)


@app.route('/set_config', methods=['POST'])
def set_config():
    payload = require_json_keys(request, 'CONFIG')
    DsCache.clear()
    return CONFIG.set_config(payload['CONFIG'])

@app.route('/clear_cache', methods=['POST'])
def clear_cache():
    DsCache.clear()
    return ""


@app.route('/get_dataset_schema', methods=['GET'])
def get_dataset_schema():
    args = require_query_args(request, 'filename')
    return DaveEndpoint.get_dataset_schema(args['filename'], UPLOADS_TARGET)


@app.route('/get_dataset_header', methods=['GET'])
def get_dataset_header():
    args = require_query_args(request, 'filename')
    return DaveEndpoint.get_dataset_header(args['filename'], UPLOADS_TARGET)


@app.route('/append_file_to_dataset', methods=['POST'])
def append_file_to_dataset():
    payload = require_json_keys(request, 'filename', 'nextfile')
    return DaveEndpoint.append_file_to_dataset(payload['filename'], payload['nextfile'], UPLOADS_TARGET)


@app.route('/apply_rmf_file_to_dataset', methods=['GET'])
def apply_rmf_file_to_dataset():
    args = require_query_args(request, 'filename', 'rmf_filename', 'column')
    return DaveEndpoint.apply_rmf_file_to_dataset(
        args['filename'], args['rmf_filename'], args['column'], UPLOADS_TARGET)


@app.route('/get_plot_data', methods=['POST'])
def get_plot_data():
    payload = require_json_keys(request, 'filename', 'bck_filename', 'gti_filename',
                                'filters', 'styles', 'axis')
    return DaveEndpoint.get_plot_data(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['styles'], payload['axis'])


@app.route('/get_lightcurve', methods=['POST'])
def get_lightcurve():
    payload = require_json_keys(request, 'filename', 'bck_filename', 'gti_filename',
                                'filters', 'axis', 'dt', 'baseline_opts', 'meanflux_opts')
    variance_opts = None
    if "variance_opts" in payload:
        variance_opts = payload['variance_opts']

    return DaveEndpoint.get_lightcurve(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'),
            payload['baseline_opts'], payload['meanflux_opts'], variance_opts)


@app.route('/get_joined_lightcurves', methods=['POST'])
def get_joined_lightcurves():
    payload = require_json_keys(request, 'lc0_filename', 'lc1_filename',
                                'lc0_bck_filename', 'lc1_bck_filename',
                                'filters', 'axis', 'dt')
    return DaveEndpoint.get_joined_lightcurves(payload['lc0_filename'],
            payload['lc1_filename'], payload['lc0_bck_filename'],
            payload['lc1_bck_filename'], UPLOADS_TARGET, payload['filters'],
            payload['axis'], parse_float(payload['dt'], 'dt'))


@app.route('/get_divided_lightcurves_from_colors', methods=['POST'])
def get_divided_lightcurves_from_colors():
    payload = require_json_keys(request, 'filename', 'bck_filename', 'gti_filename',
                                'filters', 'axis', 'dt')
    return DaveEndpoint.get_divided_lightcurves_from_colors(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'))


@app.route('/get_divided_lightcurve_ds', methods=['POST'])
def get_divided_lightcurve_ds():
    payload = require_json_keys(request, 'lc0_filename', 'lc1_filename',
                                'lc0_bck_filename', 'lc1_bck_filename')
    return DaveEndpoint.get_divided_lightcurve_ds(payload['lc0_filename'],
            payload['lc1_filename'], payload['lc0_bck_filename'],
            payload['lc1_bck_filename'], UPLOADS_TARGET)


@app.route('/get_power_density_spectrum', methods=['POST'])
def get_power_density_spectrum():
    payload = require_json_keys(request, 'filename', 'bck_filename', 'gti_filename',
                                'filters', 'axis', 'dt', 'nsegm', 'segment_size',
                                'norm', 'type', 'df')
    return DaveEndpoint.get_power_density_spectrum(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'),
            parse_float(payload['nsegm'], 'nsegm'), parse_float(payload['segment_size'], 'segment_size'),
            payload['norm'], payload['type'], parse_float(payload['df'], 'df'))


@app.route('/get_dynamical_spectrum', methods=['POST'])
def get_dynamical_spectrum():
    payload = require_json_keys(request, 'filename', 'bck_filename', 'gti_filename',
                                'filters', 'axis', 'dt', 'nsegm', 'segment_size',
                                'norm', 'freq_range', 'df')
    return DaveEndpoint.get_dynamical_spectrum(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'),
            parse_float(payload['nsegm'], 'nsegm'), parse_float(payload['segment_size'], 'segment_size'),
            payload['norm'], payload['freq_range'], parse_float(payload['df'], 'df'))


@app.route('/get_cross_spectrum', methods=['POST'])
def get_cross_spectrum():
    payload = require_json_keys(request, 'filename1', 'bck_filename1', 'gti_filename1',
                                'filters1', 'axis1', 'dt1', 'filename2', 'bck_filename2',
                                'gti_filename2', 'filters2', 'axis2', 'dt2',
                                'nsegm', 'segment_size', 'norm', 'type')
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
    payload = require_json_keys(request, 'filename', 'bck_filename', 'gti_filename',
                                'filters', 'dt', 'ref_band_interest', 'energy_range',
                                'n_bands', 'std')
    return DaveEndpoint.get_covariance_spectrum(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], payload['filters'],
            UPLOADS_TARGET, parse_float(payload['dt'], 'dt'), payload['ref_band_interest'],
            payload['energy_range'], parse_int(payload['n_bands'], 'n_bands'),
            parse_float(payload['std'], 'std'))


@app.route('/get_phase_lag_spectrum', methods=['POST'])
def get_phase_lag_spectrum():
    payload = require_json_keys(request, 'filename', 'bck_filename', 'gti_filename',
                                'filters', 'axis', 'dt', 'nsegm', 'segment_size',
                                'norm', 'type', 'df', 'freq_range', 'energy_range',
                                'n_bands')
    return DaveEndpoint.get_phase_lag_spectrum(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'),
            parse_float(payload['nsegm'], 'nsegm'), parse_float(payload['segment_size'], 'segment_size'),
            payload['norm'], payload['type'], parse_float(payload['df'], 'df'),
            payload['freq_range'], payload['energy_range'], parse_int(payload['n_bands'], 'n_bands'))


@app.route('/get_rms_spectrum', methods=['POST'])
def get_rms_spectrum():
    payload = require_json_keys(request, 'filename', 'bck_filename', 'gti_filename',
                                'filters', 'axis', 'dt', 'nsegm', 'segment_size',
                                'norm', 'type', 'df', 'freq_range', 'energy_range',
                                'n_bands', 'white_noise')
    return DaveEndpoint.get_rms_spectrum(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'),
            parse_float(payload['nsegm'], 'nsegm'), parse_float(payload['segment_size'], 'segment_size'),
            payload['norm'], payload['type'], parse_float(payload['df'], 'df'),
            payload['freq_range'], payload['energy_range'], parse_int(payload['n_bands'], 'n_bands'),
            parse_float(payload['white_noise'], 'white_noise'))


@app.route('/get_rms_vs_countrate', methods=['POST'])
def get_rms_vs_countrate():
    payload = require_json_keys(request, 'filename', 'bck_filename', 'gti_filename',
                                'filters', 'axis', 'dt', 'n_bands', 'df',
                                'freq_range', 'energy_range', 'white_noise')
    return DaveEndpoint.get_rms_vs_countrate(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'),
            parse_int(payload['n_bands'], 'n_bands'), parse_float(payload['df'], 'df'),
            payload['freq_range'], payload['energy_range'],
            parse_float(payload['white_noise'], 'white_noise'))


@app.route('/get_plot_data_from_models', methods=['POST'])
def get_plot_data_from_models():
    payload = require_json_keys(request, 'models', 'x_values')
    return DaveEndpoint.get_plot_data_from_models(payload['models'], payload['x_values'])


@app.route('/get_fit_powerspectrum_result', methods=['POST'])
def get_fit_powerspectrum_result():
    payload = require_json_keys(request, 'filename', 'bck_filename', 'gti_filename',
                                'filters', 'axis', 'dt', 'nsegm', 'segment_size',
                                'norm', 'type', 'df', 'models')
    priors = None
    if "priors" in payload:
        priors = payload['priors']

    sampling_params = None
    if "sampling_params" in payload:
        sampling_params = payload['sampling_params']

    return DaveEndpoint.get_fit_powerspectrum_result(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'),
            parse_float(payload['nsegm'], 'nsegm'), parse_float(payload['segment_size'], 'segment_size'),
            payload['norm'], payload['type'], parse_float(payload['df'], 'df'),
            payload['models'], priors, sampling_params)


@app.route('/get_bootstrap_results', methods=['POST'])
def get_bootstrap_results():
    payload = require_json_keys(request, 'filename', 'bck_filename', 'gti_filename',
                                'filters', 'axis', 'dt', 'nsegm', 'segment_size',
                                'norm', 'type', 'df', 'models', 'n_iter', 'mean',
                                'red_noise', 'seed')
    return DaveEndpoint.get_bootstrap_results(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'),
            parse_float(payload['nsegm'], 'nsegm'), parse_float(payload['segment_size'], 'segment_size'),
            payload['norm'], payload['type'], parse_float(payload['df'], 'df'),
            payload['models'], parse_int(payload['n_iter'], 'n_iter'),
            parse_float(payload['mean'], 'mean'), parse_int(payload['red_noise'], 'red_noise'),
            parse_int(payload['seed'], 'seed'))


@app.route('/get_intermediate_files', methods=['POST'])
def get_intermediate_files():
    payload = require_json_keys(request, 'filepaths')
    return DaveEndpoint.get_intermediate_files(payload['filepaths'], UPLOADS_TARGET)


@app.route('/bulk_analisys', methods=['POST'])
def bulk_analisys():
    payload = require_json_keys(request, 'filenames', 'plotConfigs', 'outdir')
    return DaveEndpoint.bulk_analisys(payload['filenames'], payload['plotConfigs'],
            payload['outdir'], UPLOADS_TARGET)


@app.route('/get_lomb_scargle_results', methods=['POST'])
def get_lomb_scargle_results():
    payload = require_json_keys(request, 'filename', 'bck_filename', 'gti_filename',
                                'filters', 'axis', 'dt', 'freq_range',
                                'nyquist_factor', 'ls_norm', 'samples_per_peak')
    return DaveEndpoint.get_lomb_scargle_results(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'),
            payload['freq_range'], parse_int(payload['nyquist_factor'], 'nyquist_factor'),
            payload['ls_norm'], parse_int(payload['samples_per_peak'], 'samples_per_peak'))


@app.route('/get_fit_lomb_scargle_result', methods=['POST'])
def get_fit_lomb_scargle_result():
    payload = require_json_keys(request, 'filename', 'bck_filename', 'gti_filename',
                                'filters', 'axis', 'dt', 'freq_range',
                                'nyquist_factor', 'ls_norm', 'samples_per_peak',
                                'models')
    priors = None
    if "priors" in payload:
        priors = payload['priors']

    sampling_params = None
    if "sampling_params" in payload:
        sampling_params = payload['sampling_params']

    return DaveEndpoint.get_fit_lomb_scargle_result(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'),
            payload['freq_range'], parse_int(payload['nyquist_factor'], 'nyquist_factor'),
            payload['ls_norm'], parse_int(payload['samples_per_peak'], 'samples_per_peak'),
            payload['models'], priors, sampling_params)


@app.route('/get_pulse_search', methods=['POST'])
def get_pulse_search():
    payload = require_json_keys(request, 'filename', 'bck_filename', 'gti_filename',
                                'filters', 'axis', 'dt', 'freq_range', 'mode',
                                'oversampling', 'nharm', 'nbin', 'segment_size')
    return DaveEndpoint.get_pulse_search(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'),
            payload['freq_range'], payload['mode'], parse_int(payload['oversampling'], 'oversampling'),
            parse_int(payload['nharm'], 'nharm'), parse_int(payload['nbin'], 'nbin'),
            parse_float(payload['segment_size'], 'segment_size'))


@app.route('/get_phaseogram', methods=['POST'])
def get_phaseogram():
    payload = require_json_keys(request, 'filename', 'bck_filename', 'gti_filename',
                                'filters', 'axis', 'dt', 'f', 'nph', 'nt',
                                'fdot', 'fddot')

    binary_params = None
    if "binary_params" in payload:
        binary_params = payload['binary_params']

    return DaveEndpoint.get_phaseogram(payload['filename'],
            payload['bck_filename'], payload['gti_filename'], UPLOADS_TARGET,
            payload['filters'], payload['axis'], parse_float(payload['dt'], 'dt'),
            parse_float(payload['f'], 'f'), parse_int(payload['nph'], 'nph'),
            parse_int(payload['nt'], 'nt'), parse_float(payload['fdot'], 'fdot'),
            parse_float(payload['fddot'], 'fddot'), binary_params)


# Receives a message from client and send it to all subscribers
@app.route("/publish", methods=['POST'])
def publish():
    payload = require_json_keys(request, 'message')
    return GeHelper.publish(payload['message'])


@app.route("/subscribe")
def subscribe():
    return GeHelper.subscribe()


@app.route('/')
def root():
    return render_template("master_page.html", get_version=get_version)


@app.route('/shutdown')
def shutdown():
    logging.info('Server shutting down...')
    shutdown_server()
    return 'Server shutting down...'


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
        exit()
    func()


# Setting error handler
def http_error_handler(error):
    try:
        logging.error('ERROR: http_error_handler ' + str(error))
        status = error.code if isinstance(error, HTTPException) else 500
        message = error.description if isinstance(error, HTTPException) else str(error)
        return json_response(dict(error=message), status)
    except:
        logging.error('ERROR: http_error_handler --> EXCEPT ')

for error in (400, 401, 403, 404, 500):  # or with other http code you consider as error
    app.register_error_handler(error, http_error_handler)

if __name__ == '__main__':
    GeHelper.start(server_port, app)
    app.run(debug=CONFIG.DEBUG_MODE, threaded=True)  # Use app.run(host='0.0.0.0') for listen on all interfaces
