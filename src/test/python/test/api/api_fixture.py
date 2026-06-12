import os

import numpy as np
from astropy.io import fits

from server import create_app
from test.fixture import TEST_RESOURCES


def get_test_client():
    app = create_app(testing=True)
    return app.test_client()


def local_event_file(filename="test.evt"):
    return os.path.abspath(os.path.join(TEST_RESOURCES, filename))


def local_lightcurve_file(filename="Test_Input_2.lc"):
    return os.path.abspath(os.path.join(TEST_RESOURCES, filename))


def local_intermediate_file(filename="PN_source_lightcurve_raw_lc.p"):
    return os.path.abspath(os.path.join(TEST_RESOURCES, filename))


def write_minimal_rmf_file(path, channels=1024):
    channel = np.arange(channels, dtype=np.int16)
    e_min = channel.astype(np.float32)
    e_max = e_min + 1.0
    ebounds = fits.BinTableHDU.from_columns(
        [
            fits.Column(name="CHANNEL", array=channel, format="I"),
            fits.Column(name="E_MIN", array=e_min, format="E"),
            fits.Column(name="E_MAX", array=e_max, format="E"),
        ],
        name="EBOUNDS",
    )
    fits.HDUList([fits.PrimaryHDU(), ebounds]).writeto(path)
    return path


def event_axis():
    return [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]


def lightcurve_axis():
    return [
        {"table": "RATE", "column": "TIME"},
        {"table": "RATE", "column": "RATE"},
    ]


def plot_data_payload(filename=None, plot_type="scatter"):
    return {
        "filename": filename if filename is not None else local_event_file(),
        "bck_filename": "",
        "gti_filename": "",
        "filters": [],
        "styles": {
            "type": plot_type,
            "labels": ["TIME", "PI", "ENERGY"],
            "title": "Events",
        },
        "axis": event_axis(),
    }


def append_file_payload(filename=None, nextfile=None):
    source = filename if filename is not None else local_event_file()
    next_source = nextfile if nextfile is not None else local_event_file()
    return {
        "filename": source,
        "nextfile": next_source,
    }


def lightcurve_payload(filename=None, dt="16"):
    baseline_opts = {"niter": 10, "lam": 1000, "p": 0.01}
    meanflux_opts = {"niter": 10, "lam": 1000, "p": 0.01}
    return {
        "filename": filename if filename is not None else local_event_file(),
        "bck_filename": "",
        "gti_filename": "",
        "filters": [],
        "axis": event_axis(),
        "dt": dt,
        "baseline_opts": baseline_opts,
        "meanflux_opts": meanflux_opts,
    }


def power_density_spectrum_payload(filename=None, dt="16"):
    return {
        "filename": filename if filename is not None else local_event_file(),
        "bck_filename": "",
        "gti_filename": "",
        "filters": [],
        "axis": event_axis(),
        "dt": dt,
        "nsegm": "1",
        "segment_size": "0",
        "norm": "leahy",
        "type": "Sng",
        "df": "0",
    }


def fit_powerspectrum_payload(filename=None, dt="16", models=None):
    payload = power_density_spectrum_payload(filename=filename, dt=dt)
    payload["models"] = models if models is not None else [{"type": "Const", "amplitude": 1.0}]
    return payload


def bootstrap_results_payload(filename=None, dt="16", models=None):
    payload = power_density_spectrum_payload(filename=filename, dt=dt)
    payload["segment_size"] = "128"
    payload["norm"] = "frac"
    payload["models"] = models if models is not None else [{"type": "Const", "amplitude": 1.0}]
    payload["n_iter"] = "1"
    payload["mean"] = "0"
    payload["red_noise"] = "1"
    payload["seed"] = "1"
    return payload


def covariance_spectrum_payload(filename=None, dt="16"):
    return {
        "filename": filename if filename is not None else local_event_file(),
        "bck_filename": "",
        "gti_filename": "",
        "filters": [],
        "dt": dt,
        "ref_band_interest": [0, 1024],
        "energy_range": [0, 1024],
        "n_bands": "4",
        "std": "-1",
    }


def phase_lag_spectrum_payload(filename=None, dt="16"):
    return {
        "filename": filename if filename is not None else local_event_file(),
        "bck_filename": "",
        "gti_filename": "",
        "filters": [],
        "axis": event_axis(),
        "dt": dt,
        "nsegm": "1",
        "segment_size": "128",
        "norm": "leahy",
        "type": "Sng",
        "df": "0",
        "freq_range": [0.001, 0.02],
        "energy_range": [0, 1024],
        "n_bands": "4",
    }


def rms_spectrum_payload(filename=None, dt="16"):
    payload = phase_lag_spectrum_payload(filename=filename, dt=dt)
    payload["norm"] = "frac"
    payload["white_noise"] = "0"
    return payload


def rms_vs_countrate_payload(filename=None, dt="16"):
    return {
        "filename": filename if filename is not None else local_event_file(),
        "bck_filename": "",
        "gti_filename": "",
        "filters": [],
        "axis": event_axis(),
        "dt": dt,
        "n_bands": "4",
        "df": "0",
        "freq_range": [0.001, 0.02],
        "energy_range": [0, 1024],
        "white_noise": "0",
    }


def dynamical_spectrum_payload(filename=None, dt="16"):
    return {
        "filename": filename if filename is not None else local_event_file(),
        "bck_filename": "",
        "gti_filename": "",
        "filters": [],
        "axis": event_axis(),
        "dt": dt,
        "nsegm": "1",
        "segment_size": "128",
        "norm": "leahy",
        "freq_range": [0, 0.02],
        "df": "0",
    }


def lomb_scargle_payload(filename=None, dt="16"):
    return {
        "filename": filename if filename is not None else local_event_file(),
        "bck_filename": "",
        "gti_filename": "",
        "filters": [],
        "axis": event_axis(),
        "dt": dt,
        "freq_range": [0.001, 0.02],
        "nyquist_factor": "1",
        "ls_norm": "standard",
        "samples_per_peak": "1",
    }


def fit_lomb_scargle_payload(filename=None, dt="16", models=None):
    payload = lomb_scargle_payload(filename=filename, dt=dt)
    payload["freq_range"] = [0.001, 0.005]
    payload["models"] = models if models is not None else [{"type": "Const", "amplitude": 0.01}]
    return payload


def pulse_search_payload(filename=None, dt="16"):
    return {
        "filename": filename if filename is not None else local_event_file(),
        "bck_filename": "",
        "gti_filename": "",
        "filters": [],
        "axis": event_axis(),
        "dt": dt,
        "freq_range": [0.001, 0.02],
        "mode": "z_n_search",
        "oversampling": "1",
        "nharm": "2",
        "nbin": "16",
        "segment_size": "5000",
    }


def phaseogram_payload(filename=None, dt="16"):
    return {
        "filename": filename if filename is not None else local_event_file(),
        "bck_filename": "",
        "gti_filename": "",
        "filters": [],
        "axis": event_axis(),
        "dt": dt,
        "f": "0.01",
        "nph": "16",
        "nt": "8",
        "fdot": "0",
        "fddot": "0",
    }


def color_ratio_filters():
    return [
        {
            "source": "ColorSelector",
            "table": "EVENTS",
            "column": "Color_B",
            "replaceColumn": "PHA",
            "from": 257,
            "to": 512,
        },
        {
            "source": "ColorSelector",
            "table": "EVENTS",
            "column": "Color_A",
            "replaceColumn": "PHA",
            "from": 1,
            "to": 256,
        },
    ]


def divided_lightcurves_from_colors_payload(filename=None, dt="16"):
    return {
        "filename": filename if filename is not None else local_event_file(),
        "bck_filename": "",
        "gti_filename": "",
        "filters": color_ratio_filters(),
        "axis": event_axis(),
        "dt": dt,
    }


def cross_spectrum_payload(filename1=None, filename2=None, dt="16"):
    source1 = filename1 if filename1 is not None else local_event_file()
    source2 = filename2 if filename2 is not None else local_event_file()
    return {
        "filename1": source1,
        "bck_filename1": "",
        "gti_filename1": "",
        "filters1": [],
        "axis1": event_axis(),
        "dt1": dt,
        "filename2": source2,
        "bck_filename2": "",
        "gti_filename2": "",
        "filters2": [],
        "axis2": event_axis(),
        "dt2": dt,
        "nsegm": "1",
        "segment_size": "0",
        "norm": "leahy",
        "type": "Sng",
    }


def server_config_payload(**overrides):
    config = {
        "IS_LOCAL_SERVER": True,
        "LOG_TO_SERVER_ENABLED": True,
        "LOG_LEVEL": "1",
        "MAX_PLOT_POINTS": "1000",
        "TIME_COLUMN": "TIME",
        "EVENTS_STRING": "EVENTS,XTE_SE,XTE_SA",
        "GTI_STRING": "GTI,STDGTI,STDGTI04,STDGTI04-1,SRC_GTIS,BKG_GTIS",
        "FRACEXP_LIMIT": "0.5",
        "SERVER_DATA_PRECISION": "6",
    }
    config.update(overrides)
    return {"CONFIG": config}


def publish_payload(message="hello"):
    return {"message": message}


def plot_data_from_models_payload(models=None, x_values=None):
    if models is None:
        models = [{"type": "Const", "amplitude": 2.5}]
    if x_values is None:
        x_values = [0.0, 1.0, 2.0]
    return {
        "models": models,
        "x_values": x_values,
    }


def intermediate_files_payload(filepaths=None):
    if filepaths is None:
        filepaths = []
    return {"filepaths": filepaths}


def bulk_analysis_payload(filenames=None, outdir="bulk_out"):
    if filenames is None:
        filenames = [local_intermediate_file()]
    return {
        "filenames": filenames,
        "plotConfigs": [
            {
                "id": "bulk_lc",
                "class": "LcPlot",
                "dt": 16,
                "filters": [],
                "styles": {"title": "Bulk light curve"},
            }
        ],
        "outdir": outdir,
    }


def divided_lightcurve_dataset_payload(lc0_filename=None, lc1_filename=None):
    lightcurve0 = lc0_filename if lc0_filename is not None else local_lightcurve_file()
    lightcurve1 = lc1_filename if lc1_filename is not None else local_lightcurve_file()
    return {
        "lc0_filename": lightcurve0,
        "lc1_filename": lightcurve1,
        "lc0_bck_filename": "",
        "lc1_bck_filename": "",
    }


def joined_lightcurves_payload(lc0_filename=None, lc1_filename=None, dt="16"):
    lightcurve0 = lc0_filename if lc0_filename is not None else local_lightcurve_file()
    lightcurve1 = lc1_filename if lc1_filename is not None else local_lightcurve_file()
    return {
        "lc0_filename": lightcurve0,
        "lc1_filename": lightcurve1,
        "lc0_bck_filename": "",
        "lc1_bck_filename": "",
        "filters": [],
        "axis": lightcurve_axis(),
        "dt": dt,
    }
