import os

from server import create_app
from test.fixture import TEST_RESOURCES


def get_test_client():
    app = create_app(testing=True)
    return app.test_client()


def local_event_file(filename="test.evt"):
    return os.path.abspath(os.path.join(TEST_RESOURCES, filename))


def event_axis():
    return [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]


def plot_data_payload(filename=None, plot_type="scatter"):
    return {
        "filename": filename if filename is not None else local_event_file(),
        "bck_filename": "",
        "gti_filename": "",
        "filters": [],
        "styles": {"type": plot_type},
        "axis": event_axis(),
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
