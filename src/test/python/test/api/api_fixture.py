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
