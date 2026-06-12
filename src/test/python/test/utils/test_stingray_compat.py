import ast
import os
import re

import numpy as np
import pytest
from astropy.io import fits
from astropy.modeling import models

import utils.file_utils as FileUtils
from config import CONFIG
from test.fixture import MAIN_PYTHON, TEST_RESOURCES
from utils.stingray_compat import (
    calculate_epoch_folding_search,
    calculate_excess_variance,
    calculate_lomb_scargle_periodogram,
    calculate_phaseogram,
    calculate_poisson_confidence_interval,
    calculate_z2_detection_level,
    calculate_z_n_search,
    cross_gti_intervals,
    find_best_pulse_peaks,
    fit_psd_log_likelihood,
    get_gti_length,
    get_header_maps,
    get_intermediate_file_extension,
    is_cross_spectrum,
    is_event_list,
    is_lightcurve,
    join_gti_intervals,
    load_lightcurve_from_fits,
    load_intermediate_object,
    make_averaged_cross_spectrum,
    make_covariance_spectrum,
    make_cross_spectrum,
    make_dynamical_power_spectrum,
    make_event_list,
    make_lag_energy_spectrum,
    make_lightcurve,
    make_averaged_power_spectrum,
    make_power_spectrum,
    make_psd_log_likelihood,
    make_psd_parameter_estimator,
    make_psd_posterior,
    save_intermediate_object,
    simulate_lightcurve_from_model,
)


DIRECT_STINGRAY_IMPORT_PATTERN = re.compile(
    r"^\s*(?:from|import)\s+(?:stingray|hendrics)(?:[\s.]|$)",
    re.MULTILINE,
)


def production_python_files():
    for root, _dirs, filenames in os.walk(MAIN_PYTHON):
        for filename in filenames:
            if filename.endswith(".py"):
                yield os.path.join(root, filename)


def test_stingray_and_hendrics_imports_stay_behind_adapter():
    allowed_path = os.path.join(MAIN_PYTHON, "utils", "stingray_compat.py")
    violations = []

    for python_file in production_python_files():
        if os.path.abspath(python_file) == os.path.abspath(allowed_path):
            continue
        with open(python_file) as source_file:
            if DIRECT_STINGRAY_IMPORT_PATTERN.search(source_file.read()):
                violations.append(os.path.relpath(python_file, MAIN_PYTHON))

    assert not violations


def test_stingray_compat_imports_external_symbols_as_private_aliases():
    compat_path = os.path.join(MAIN_PYTHON, "utils", "stingray_compat.py")
    with open(compat_path) as source_file:
        syntax_tree = ast.parse(source_file.read(), filename=compat_path)

    violations = []
    for node in ast.walk(syntax_tree):
        if isinstance(node, ast.ImportFrom):
            module_name = node.module or ""
            if module_name.split(".")[0] not in {"stingray", "hendrics"}:
                continue
            for alias in node.names:
                if alias.name == "*":
                    violations.append("wildcard import from {0}".format(module_name))
                elif not alias.asname or not alias.asname.startswith("_"):
                    violations.append("{0}.{1}".format(module_name, alias.name))
        elif isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.split(".")[0] in {"stingray", "hendrics"}:
                    if not alias.asname or not alias.asname.startswith("_"):
                        violations.append(alias.name)

    assert not violations


def test_make_event_list_preserves_time_pi_and_gti():
    gti = np.array([[0.0, 2.0]])

    event_list = make_event_list([0.5, 1.5], gti=gti, pi=[10, 20], energy=[1.0, 2.0])

    assert event_list.time.tolist() == [0.5, 1.5]
    assert event_list.pi.tolist() == [10, 20]
    assert event_list.energy.tolist() == [1.0, 2.0]
    assert event_list.gti.tolist() == [[0.0, 2.0]]


def test_make_lightcurve_preserves_counts_errors_and_gti():
    gti = np.array([[0.0, 2.0]])

    lightcurve = make_lightcurve(
        [0.5, 1.5],
        [4.0, 5.0],
        err=[0.4, 0.5],
        input_counts=True,
        gti=gti,
        mjdref=55000.0,
    )

    assert lightcurve.time.tolist() == [0.5, 1.5]
    assert lightcurve.counts.tolist() == [4.0, 5.0]
    assert lightcurve.counts_err.tolist() == [0.4, 0.5]
    assert lightcurve.gti.tolist() == [[0.0, 2.0]]
    assert lightcurve.mjdref == 55000.0


@pytest.mark.filterwarnings("ignore:n_ave is below 30:UserWarning")
@pytest.mark.filterwarnings("ignore:divide by zero encountered in scalar divide:RuntimeWarning")
@pytest.mark.filterwarnings("ignore:divide by zero encountered in _raw_coherence:RuntimeWarning")
@pytest.mark.filterwarnings("ignore:invalid value encountered in divide:RuntimeWarning")
def test_stingray_type_helpers_classify_adapter_objects():
    event_list = make_event_list([0.5, 1.5], pi=[10, 20])
    time = np.arange(0.5, 256.5)
    lightcurve = make_lightcurve(time, np.full(len(time), 4.0))
    cross_spectrum = make_cross_spectrum(lightcurve, lightcurve, norm="none", gti=lightcurve.gti)

    assert is_event_list(event_list)
    assert not is_event_list(lightcurve)
    assert is_lightcurve(lightcurve)
    assert not is_lightcurve(event_list)
    assert is_cross_spectrum(cross_spectrum)
    assert not is_cross_spectrum(lightcurve)


def test_intermediate_object_helpers_save_and_load_lightcurve(tmp_path):
    filename = str(tmp_path / "adapter_lc.p")
    lightcurve = make_lightcurve(np.arange(0.5, 8.5), np.full(8, 4.0))

    assert save_intermediate_object(lightcurve, filename)

    loaded = load_intermediate_object(filename)

    assert is_lightcurve(loaded)
    np.testing.assert_allclose(loaded.time, lightcurve.time)
    np.testing.assert_allclose(loaded.counts, lightcurve.counts)


def test_get_intermediate_file_extension_returns_hendrics_extension():
    assert get_intermediate_file_extension() in {".p", ".nc"}


def test_get_header_maps_converts_astropy_string_and_dict_headers():
    header = fits.Header()
    header["TELESCOP"] = ("XMM", "Mission")

    header_values, header_comments = get_header_maps(header.tostring())

    assert header_values["TELESCOP"] == "XMM"
    assert header_comments["TELESCOP"] == "Mission"

    dict_values, dict_comments = get_header_maps({"MISSION": "NICER"})

    assert dict_values == {"MISSION": "NICER"}
    assert dict_comments == {"MISSION": ""}


def test_intermediate_object_save_rejects_unknown_objects(tmp_path):
    path = tmp_path / "unknown.p"

    assert not save_intermediate_object(object(), str(path))
    assert not path.exists()


def test_load_lightcurve_from_fits_returns_lightcurve():
    destination = FileUtils.get_destination(TEST_RESOURCES, "PN_source_lightcurve_raw.lc")

    lightcurve = load_lightcurve_from_fits(
        destination,
        gtistring="GTI,STDGTI",
        timecolumn="TIME",
        ratecolumn="RATE",
        ratehdu=1,
        fracexp_limit=CONFIG.FRACEXP_LIMIT,
    )

    assert lightcurve["__sr__class__type__"] == "Lightcurve"
    assert len(lightcurve["time"]) > 0
    assert len(lightcurve["counts"]) > 0


def test_gti_adapter_operations():
    joined = join_gti_intervals(
        np.array([[0.0, 2.0]]),
        np.array([[1.0, 3.0]]),
    )

    assert joined.tolist() == [[0.0, 3.0]]
    assert get_gti_length(joined) == 3.0

    crossed = cross_gti_intervals(
        np.array([[0.0, 2.0]]),
        np.array([[1.0, 3.0]]),
    )

    assert crossed.tolist() == [[1.0, 2.0]]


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


def test_calculate_excess_variance_returns_metric_and_error():
    counts = np.array([5, 20, 4, 22, 6, 19, 5, 21, 4, 20, 6, 23, 5, 19, 4, 22])
    lightcurve = make_lightcurve(
        np.arange(0.5, 16.5),
        counts,
        err=np.sqrt(counts),
    )

    absolute_value, absolute_error = calculate_excess_variance(lightcurve, normalization="none")
    fractional_value, fractional_error = calculate_excess_variance(lightcurve, normalization="fvar")

    assert np.isfinite(absolute_value)
    assert np.isfinite(absolute_error)
    assert np.isfinite(fractional_value)
    assert np.isfinite(fractional_error)


def test_pulse_search_adapters_preserve_frequency_grid():
    times = np.linspace(0.0, 99.0, 100)
    frequencies = np.array([0.05, 0.1])

    z_freq, z_stat = calculate_z_n_search(
        times,
        frequencies,
        nbin=8,
        nharm=1,
        segment_size=np.inf,
        weights=1,
    )
    ef_freq, ef_stat = calculate_epoch_folding_search(
        times,
        frequencies,
        nbin=8,
        segment_size=np.inf,
        weights=1,
    )

    np.testing.assert_allclose(z_freq, frequencies)
    np.testing.assert_allclose(ef_freq, frequencies)
    assert np.all(np.isfinite(z_stat))
    assert np.all(np.isfinite(ef_stat))


def test_find_best_pulse_peaks_returns_matching_arrays():
    candidate_freqs, candidate_stats = find_best_pulse_peaks(
        np.array([1.0, 2.0, 3.0]),
        np.array([0.0, 5.0, 0.0]),
        threshold=1.0,
    )

    assert len(candidate_freqs) == len(candidate_stats)
    assert np.all(candidate_stats > 1.0)


def test_find_best_pulse_peaks_includes_threshold_equal_peak():
    candidate_freqs, candidate_stats = find_best_pulse_peaks(
        np.array([1.0, 2.0, 3.0]),
        np.array([0.0, 1.0, 0.0]),
        threshold=1.0,
    )

    np.testing.assert_allclose(candidate_freqs, [2.0])
    np.testing.assert_allclose(candidate_stats, [1.0])


def test_find_best_pulse_peaks_returns_empty_arrays_below_threshold():
    candidate_freqs, candidate_stats = find_best_pulse_peaks(
        np.array([1.0, 2.0, 3.0]),
        np.array([0.0, 0.5, 0.0]),
        threshold=1.0,
    )

    assert len(candidate_freqs) == 0
    assert len(candidate_stats) == 0


def test_find_best_pulse_peaks_orders_candidates_by_statistic():
    candidate_freqs, candidate_stats = find_best_pulse_peaks(
        np.array([1.0, 2.0, 3.0, 4.0, 5.0]),
        np.array([0.0, 3.0, 1.0, 4.0, 0.0]),
        threshold=2.0,
    )

    np.testing.assert_allclose(candidate_freqs, [4.0, 2.0])
    np.testing.assert_allclose(candidate_stats, [4.0, 3.0])


def test_calculate_phaseogram_returns_expected_bins():
    phaseogr, phases, times, additional_info = calculate_phaseogram(
        np.linspace(0.0, 31.0, 32),
        0.1,
        nph=8,
        nt=4,
        fdot=0,
        fddot=0,
        pepoch=0.0,
        weights=None,
    )

    assert phaseogr.shape == (len(phases) - 1, len(times) - 1)
    assert len(phases) == 17
    assert len(times) == 5
    assert isinstance(additional_info, dict)


@pytest.mark.filterwarnings("ignore:n_ave is below 30:UserWarning")
@pytest.mark.filterwarnings("ignore:divide by zero encountered in divide:RuntimeWarning")
@pytest.mark.filterwarnings("ignore:invalid value encountered in sqrt:RuntimeWarning")
def test_cross_spectrum_adapters_create_stingray_objects():
    rng = np.random.default_rng(1)
    time = np.arange(0.5, 256.5)
    lc_0 = make_lightcurve(time, rng.poisson(20, len(time)))
    lc_1 = make_lightcurve(time, rng.poisson(21, len(time)))

    spectrum = make_cross_spectrum(lc_0, lc_1, norm="none", gti=lc_0.gti)
    with np.errstate(divide="ignore", invalid="ignore"):
        averaged_spectrum = make_averaged_cross_spectrum(
            lc_0,
            lc_1,
            segment_size=4,
            norm="none",
            gti=lc_0.gti,
        )

    assert hasattr(spectrum, "pds1")
    assert hasattr(spectrum, "pds2")
    assert len(spectrum.freq) == len(spectrum.power)
    assert np.all(np.isfinite(spectrum.freq))

    assert hasattr(averaged_spectrum, "pds1")
    assert hasattr(averaged_spectrum, "pds2")
    assert len(averaged_spectrum.freq) == len(averaged_spectrum.power)
    assert np.all(np.isfinite(averaged_spectrum.freq))


def test_make_dynamical_power_spectrum_returns_grids():
    rng = np.random.default_rng(2)
    time = np.arange(0.5, 128.5)
    lightcurve = make_lightcurve(time, rng.poisson(10, len(time)))

    spectrum = make_dynamical_power_spectrum(
        lightcurve,
        segment_size=16,
        norm="leahy",
        gti=lightcurve.gti,
    )

    assert len(spectrum.freq) > 0
    assert len(spectrum.time) > 0
    assert spectrum.dyn_ps.shape == (len(spectrum.freq), len(spectrum.time))
    assert np.all(np.isfinite(spectrum.freq))
    assert np.all(np.isfinite(spectrum.time))


def test_power_spectrum_adapters_create_spectrum_objects():
    rng = np.random.default_rng(4)
    time = np.arange(0.5, 128.5)
    lightcurve = make_lightcurve(time, rng.poisson(12, len(time)))

    spectrum = make_power_spectrum(lightcurve, norm="leahy", gti=lightcurve.gti)
    averaged_spectrum = make_averaged_power_spectrum(
        lightcurve,
        segment_size=16,
        norm="leahy",
        gti=lightcurve.gti,
    )
    empty_spectrum = make_power_spectrum()
    empty_spectrum.freq = np.array([1.0])
    empty_spectrum.power = np.array([2.0])

    assert len(spectrum.freq) == len(spectrum.power)
    assert len(averaged_spectrum.freq) == len(averaged_spectrum.power)
    assert np.all(np.isfinite(spectrum.freq))
    assert np.all(np.isfinite(averaged_spectrum.freq))
    assert empty_spectrum.freq.tolist() == [1.0]
    assert empty_spectrum.power.tolist() == [2.0]


@pytest.mark.filterwarnings("ignore:.*Stingray only uses poisson err_dist.*:UserWarning")
def test_simulate_lightcurve_from_model_returns_lightcurve():
    lightcurve = simulate_lightcurve_from_model(
        models.Const1D(amplitude=1.0),
        n_bins=128,
        dt=1.0,
        mean=10.0,
        rms=0.1,
        red_noise=1,
        random_state=1,
    )

    assert len(lightcurve.time) == 128
    assert len(lightcurve.counts) == 128
    assert np.all(np.isfinite(lightcurve.counts))


@pytest.mark.filterwarnings("ignore:.*Stingray only uses poisson err_dist.*:UserWarning")
def test_simulate_lightcurve_from_model_is_deterministic_for_seed():
    first_lightcurve = simulate_lightcurve_from_model(
        models.Const1D(amplitude=1.0),
        n_bins=128,
        dt=1.0,
        mean=10.0,
        rms=0.1,
        red_noise=1,
        random_state=1,
    )
    second_lightcurve = simulate_lightcurve_from_model(
        models.Const1D(amplitude=1.0),
        n_bins=128,
        dt=1.0,
        mean=10.0,
        rms=0.1,
        red_noise=1,
        random_state=1,
    )

    np.testing.assert_allclose(first_lightcurve.counts, second_lightcurve.counts, rtol=0, atol=0)


@pytest.mark.filterwarnings("ignore:.*Stingray only uses poisson err_dist.*:UserWarning")
def test_simulate_lightcurve_from_model_preserves_global_random_state_for_seed():
    np.random.seed(12345)
    state_before = np.random.get_state()

    simulate_lightcurve_from_model(
        models.Const1D(amplitude=1.0),
        n_bins=128,
        dt=1.0,
        mean=10.0,
        rms=0.1,
        red_noise=1,
        random_state=1,
    )

    state_after = np.random.get_state()

    assert state_after[0] == state_before[0]
    np.testing.assert_array_equal(state_after[1], state_before[1])
    assert state_after[2:] == state_before[2:]


def test_psd_modeling_adapters_fit_constant_model():
    power_spectrum = make_power_spectrum()
    power_spectrum.freq = np.array([1.0, 2.0, 3.0, 4.0])
    power_spectrum.power = np.array([2.0, 2.1, 1.9, 2.05])
    power_spectrum.m = 1
    model = models.Const1D(amplitude=2.0)

    likelihood = make_psd_log_likelihood(
        power_spectrum.freq,
        power_spectrum.power,
        model,
        m=power_spectrum.m,
    )
    posterior = make_psd_posterior(
        power_spectrum.freq,
        power_spectrum.power,
        model,
        priors={},
        m=power_spectrum.m,
    )
    estimator = make_psd_parameter_estimator(
        power_spectrum,
        fitmethod="L-BFGS-B",
        max_post=False,
    )
    result = estimator.fit(likelihood, [2.0], neg=True)

    assert posterior is not None
    assert len(result.p_opt) == 1
    assert np.isfinite(result.p_opt[0])
    assert np.isfinite(result.err[0])


def test_psd_log_likelihood_fit_adapter_returns_fit_result():
    frequency = np.array([1.0, 2.0, 3.0, 4.0])
    power = np.array([2.0, 2.1, 1.9, 2.05])
    model = models.Const1D(amplitude=2.0)

    result = fit_psd_log_likelihood(frequency, power, model, [2.0])

    assert len(result.p_opt) == 1
    assert np.isfinite(result.p_opt[0])
    assert np.isfinite(result.err[0])


def test_make_covariance_spectrum_returns_covariance_arrays():
    times = np.repeat(np.arange(0.0, 128.0), 4)
    energies = np.tile(np.array([1.0, 3.0, 5.0, 7.0]), 128)
    events = np.column_stack((times, energies))
    band_interest = [[0.0, 2.0], [2.0, 4.0], [4.0, 6.0], [6.0, 8.0]]

    spectrum = make_covariance_spectrum(
        events,
        dt=8,
        band_interest=band_interest,
        ref_band_interest=[0.0, 8.0],
        std=None,
    )

    assert len(spectrum.covar) == len(band_interest)
    assert len(spectrum.covar_error) == len(band_interest)
    assert np.all(np.isfinite(spectrum.covar))
    assert np.all(np.isfinite(spectrum.covar_error))


@pytest.mark.filterwarnings("ignore:invalid value encountered in sqrt:RuntimeWarning")
def test_make_lag_energy_spectrum_returns_energy_bins():
    rng = np.random.default_rng(3)
    event_list = make_event_list(
        time=np.sort(rng.uniform(0.0, 1024.0, 2000)),
        energy=rng.uniform(0.0, 8.0, 2000),
        gti=np.array([[0.0, 1024.0]]),
    )

    spectrum = make_lag_energy_spectrum(
        event_list,
        [0.01, 0.1],
        (0.0, 8.0, 4, "lin"),
        [0.0, 8.0],
        bin_time=8,
        segment_size=128,
    )

    assert spectrum.energy_intervals == [(0.0, 2.0), (2.0, 4.0), (4.0, 6.0), (6.0, 8.0)]
    assert len(spectrum.spectrum) == 4
    assert len(spectrum.spectrum_error) == 4
