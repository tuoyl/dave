import numpy as np

from utils.stingray_compat import (
    calculate_lomb_scargle_periodogram,
    calculate_poisson_confidence_interval,
    calculate_z2_detection_level,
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


def test_calculate_lomb_scargle_periodogram():
    frequency, power = calculate_lomb_scargle_periodogram(
        np.array([0.0, 1.0, 2.0, 3.0]),
        np.array([1.0, 0.0, 1.0, 0.0]),
        minimum_frequency=0.1,
        maximum_frequency=0.5,
        nyquist_factor=1,
        normalization="standard",
        samples_per_peak=1,
    )

    assert len(frequency) == len(power)
    assert len(frequency) > 0
    assert np.all(np.isfinite(frequency))
    assert np.all(np.isfinite(power))
    assert frequency[0] >= 0.1
    assert frequency[-1] <= 0.5


def test_calculate_z2_detection_level():
    detection_level = calculate_z2_detection_level(n=1, epsilon=0.001, ntrial=10)

    assert np.isfinite(detection_level)
    assert detection_level > 0


def test_calculate_poisson_confidence_interval():
    err_low, err_high = calculate_poisson_confidence_interval(
        4.0,
        interval="frequentist-confidence",
        sigma=1,
    )

    assert np.isfinite(err_low)
    assert np.isfinite(err_high)
    assert err_low < 4.0 < err_high
