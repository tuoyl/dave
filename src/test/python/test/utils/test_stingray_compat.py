import numpy as np

from utils.stingray_compat import (
    get_gti_length,
    join_gti_intervals,
    make_event_list,
    make_lightcurve,
)


def test_make_event_list_preserves_time_pi_and_gti():
    gti = np.array([[0.0, 2.0]])

    event_list = make_event_list([0.5, 1.5], gti=gti, pi=[10, 20])

    assert event_list.time.tolist() == [0.5, 1.5]
    assert event_list.pi.tolist() == [10, 20]
    assert event_list.gti.tolist() == [[0.0, 2.0]]


def test_make_lightcurve_preserves_counts_errors_and_gti():
    gti = np.array([[0.0, 2.0]])

    lightcurve = make_lightcurve(
        [0.5, 1.5],
        [4.0, 5.0],
        err=[0.4, 0.5],
        input_counts=True,
        gti=gti,
    )

    assert lightcurve.time.tolist() == [0.5, 1.5]
    assert lightcurve.counts.tolist() == [4.0, 5.0]
    assert lightcurve.counts_err.tolist() == [0.4, 0.5]
    assert lightcurve.gti.tolist() == [[0.0, 2.0]]


def test_gti_adapter_operations():
    joined = join_gti_intervals(
        np.array([[0.0, 2.0]]),
        np.array([[1.0, 3.0]]),
    )

    assert joined.tolist() == [[0.0, 3.0]]
    assert get_gti_length(joined) == 3.0
