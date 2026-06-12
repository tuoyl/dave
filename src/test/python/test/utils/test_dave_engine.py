from test.fixture import *

from hypothesis import given
from hypothesis import example
from hypothesis.strategies import text
import numpy as np
from astropy.io import fits

import utils.dave_engine as DaveEngine
import utils.dataset_cache as DsCache
import utils.file_utils as FileUtils
import utils.dave_reader as DaveReader
import utils.filters_helper as FltHelper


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
    fits.HDUList([fits.PrimaryHDU(), ebounds]).writeto(str(path))
    return str(path)


def write_decimated_event_background(source_path, path, step=4):
    with fits.open(source_path) as hdulist:
        hdulist["EVENTS"].data = hdulist["EVENTS"].data[::step]
        hdulist.writeto(str(path))
    return str(path)


def write_event_file_with_backscale(source_path, path, backscale, step=None):
    with fits.open(source_path) as hdulist:
        if step:
            hdulist["EVENTS"].data = hdulist["EVENTS"].data[::step]
        hdulist["EVENTS"].header["BACKSCAL"] = backscale
        hdulist.writeto(str(path))
    return str(path)


def write_time_shifted_event_file(source_path, path, shift):
    with fits.open(source_path) as hdulist:
        hdulist["EVENTS"].data["TIME"] += shift
        original_tstart = float(
            hdulist["EVENTS"].header.get("TSTART", hdulist["EVENTS"].data["TIME"][0] - shift)
        )
        original_tstop = float(
            hdulist["EVENTS"].header.get("TSTOP", hdulist["EVENTS"].data["TIME"][-1] - shift)
        )
        hdulist["EVENTS"].header["TSTART"] = original_tstart + shift
        hdulist["EVENTS"].header["TSTOP"] = original_tstop + shift
        gti_name = "GTI" if "GTI" in hdulist else "STDGTI"
        hdulist[gti_name].data["START"] += shift
        hdulist[gti_name].data["STOP"] += shift
        hdulist.writeto(str(path))
    return str(path)


def write_truncated_lightcurve_file(source_path, path, rows):
    with fits.open(source_path) as hdulist:
        hdulist["RATE"].data = hdulist["RATE"].data[:rows]
        hdulist.writeto(str(path))
    return str(path)


def assert_result_sections_allclose(actual, expected):
    assert len(actual) == len(expected)
    assert [sorted(item.keys()) for item in actual] == [
        sorted(item.keys()) for item in expected
    ]
    for actual_section, expected_section in zip(actual, expected):
        np.testing.assert_allclose(
            actual_section["values"],
            expected_section["values"],
        )
        if "error_values" in expected_section:
            np.testing.assert_allclose(
                actual_section["error_values"],
                expected_section["error_values"],
            )


@given(text(min_size=1))
@example("Test_Input_1.txt")
@example("test.evt")
def test_get_dataset_schema(s):
    destination = FileUtils.get_destination(TEST_RESOURCES, s)
    schema = None

    if FileUtils.is_valid_file(destination):
        schema = DaveEngine.get_dataset_schema(destination)
        assert schema is not None


@given(text(min_size=1))
@example("test.evt")
@example("test_Gtis.evt")
def test_get_lightcurve(s):
    destination = FileUtils.get_destination(TEST_RESOURCES, s)
    result = None

    axis = [dict() for i in range(2)]
    axis[0]["table"] = "EVENTS"
    axis[0]["column"] = "TIME"
    axis[1]["table"] = "EVENTS"
    axis[1]["column"] = "PHA"

    baseline_opts = dict()
    baseline_opts["niter"] = 10
    baseline_opts["lam"] = 1000
    baseline_opts["p"] = 0.01

    meanflux_opts = dict()
    meanflux_opts["niter"] = 10
    meanflux_opts["lam"] = 1000
    meanflux_opts["p"] = 0.01

    if FileUtils.is_valid_file(destination):
        result = DaveEngine.get_lightcurve(destination, "", "", [], axis, 16., baseline_opts, meanflux_opts, None)
        assert result is not None


@given(text(min_size=1))
def test_get_divided_lightcurve_ds(s):
    destination = FileUtils.get_destination(TEST_RESOURCES, "Test_Input_2.lc")
    result = ""

    if FileUtils.is_valid_file(destination):
        result = DaveEngine.get_divided_lightcurve_ds(destination, destination, "", "")
        assert len(result) > 0


def test_append_file_to_dataset_joins_shifted_event_file(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    next_destination = write_time_shifted_event_file(
        destination,
        tmp_path / "shifted.evt",
        shift=2048.0,
    )

    cache_key = DaveEngine.append_file_to_dataset(destination, next_destination)
    dataset, _ = DaveReader.get_file_dataset(cache_key)

    assert cache_key
    assert DsCache.contains(cache_key)
    assert dataset is not None
    assert sorted(dataset.tables.keys()) == ["EVENTS", "GTI"]
    event_times = dataset.tables["EVENTS"].columns["TIME"].values
    event_pha = dataset.tables["EVENTS"].columns["PHA"].values
    gti_start = dataset.tables["GTI"].columns["START"].values
    gti_stop = dataset.tables["GTI"].columns["STOP"].values
    assert len(event_times) == 1998
    assert len(event_pha) == 1998
    np.testing.assert_allclose(
        event_times[:5],
        [0.0, 1.238438, 1.548233, 2.553081, 3.192244],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        event_times[-5:],
        [3065.260066, 3065.681443, 3065.721777, 3065.783001, 3071.351532],
        rtol=1e-6,
    )
    np.testing.assert_allclose(gti_start, [-0.236356, 2047.763644], rtol=1e-6, atol=1e-6)
    np.testing.assert_allclose(gti_stop, [1024.763644, 3072.763644], rtol=1e-6, atol=1e-6)

    DsCache.clear()


def test_append_file_to_dataset_rejects_event_lightcurve_mismatch():
    DsCache.clear()
    event_destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    lightcurve_destination = FileUtils.get_destination(TEST_RESOURCES, "Test_Input_2.lc")

    cache_key = DaveEngine.append_file_to_dataset(event_destination, lightcurve_destination)

    assert cache_key == ""

    DsCache.clear()


def test_append_file_to_dataset_rejects_lightcurve_bin_size_mismatch():
    DsCache.clear()
    lightcurve_destination = FileUtils.get_destination(TEST_RESOURCES, "Test_Input_2.lc")
    mismatched_destination = FileUtils.get_destination(TEST_RESOURCES, "PN_source_lightcurve_raw.lc")

    cache_key = DaveEngine.append_file_to_dataset(lightcurve_destination, mismatched_destination)

    assert cache_key == ""

    DsCache.clear()


@given(text(min_size=1))
@example("test.evt")
@example("test_Gtis.evt")
def test_get_power_density_spectrum(s):
    destination = FileUtils.get_destination(TEST_RESOURCES, s)
    result = None

    axis = [dict() for i in range(2)]
    axis[0]["table"] = "EVENTS"
    axis[0]["column"] = "TIME"
    axis[1]["table"] = "EVENTS"
    axis[1]["column"] = "PHA"

    if FileUtils.is_valid_file(destination):
        result = DaveEngine.get_power_density_spectrum(destination, "", "", [], axis, 16., 1, 0, 'leahy', 'Sng')
        assert result is not None


@given(text(min_size=1))
@example("test.evt")
@example("/\x00")
def test_get_cross_spectrum(s):
    destination = FileUtils.get_destination(TEST_RESOURCES, s)
    result = None

    axis = [dict() for i in range(2)]
    axis[0]["table"] = "EVENTS"
    axis[0]["column"] = "TIME"
    axis[1]["table"] = "EVENTS"
    axis[1]["column"] = "PHA"

    if FileUtils.is_valid_file(destination):
        result = DaveEngine.get_cross_spectrum(destination, "", "", [], axis, 16.,
                                               destination, "", "", [], axis, 16.,
                                               1, 0, 'leahy', 'Avg')
        assert result is not None


def test_apply_rmf_file_to_dataset_maps_channels_to_event_energy(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    rmf_destination = write_minimal_rmf_file(tmp_path / "minimal.rmf")
    dataset, cache_key = DaveReader.get_file_dataset(destination)
    pha_values = list(dataset.tables["EVENTS"].columns["PHA"].values)

    DsCache.add("FILTERED_stale", object())
    DsCache.add("LC_stale", object())

    channel_energy = DaveEngine.apply_rmf_file_to_dataset(destination, rmf_destination, "PHA")

    assert channel_energy[:5] == [0.5, 1.5, 2.5, 3.5, 4.5]
    assert channel_energy[-1] == 1023.5
    assert len(channel_energy) == 1024
    assert not DsCache.contains("FILTERED_stale")
    assert not DsCache.contains("LC_stale")

    cached_dataset = DsCache.get(cache_key)
    energy_values = cached_dataset.tables["EVENTS"].columns["E"].values

    assert len(energy_values) == len(pha_values)
    np.testing.assert_allclose(
        energy_values,
        [pha + 0.5 for pha in pha_values],
    )

    DsCache.clear()


def test_apply_rmf_file_to_dataset_zeros_unmapped_channels(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    rmf_destination = write_minimal_rmf_file(tmp_path / "partial.rmf", channels=10)
    dataset, cache_key = DaveReader.get_file_dataset(destination)
    pha_values = np.array(dataset.tables["EVENTS"].columns["PHA"].values)

    channel_energy = DaveEngine.apply_rmf_file_to_dataset(destination, rmf_destination, "PHA")

    assert channel_energy == [channel + 0.5 for channel in range(10)]

    cached_dataset = DsCache.get(cache_key)
    energy_values = np.array(cached_dataset.tables["EVENTS"].columns["E"].values)
    expected_energy_values = np.where(pha_values < 10, pha_values + 0.5, 0)

    assert len(energy_values) == len(pha_values)
    assert np.count_nonzero(energy_values == 0) == np.count_nonzero(pha_values >= 10)
    assert np.count_nonzero(energy_values > 0) == np.count_nonzero(pha_values < 10)
    np.testing.assert_allclose(energy_values, expected_energy_values)

    DsCache.clear()


def test_get_bootstrap_results_returns_finite_parameter_and_power_errors():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_bootstrap_results(
        destination,
        "",
        "",
        [],
        axis,
        16,
        1,
        128,
        "frac",
        "Avg",
        0,
        [{"type": "Const", "amplitude": 1.0}],
        1,
        0,
        1,
        1,
    )

    assert len(result) == 3
    param_errors = result[0]["values"]
    power_means = result[1]["values"]
    power_errors = result[2]["values"]

    assert len(param_errors) == 1
    assert param_errors[0]["index"] == 0
    assert param_errors[0]["name"] == "amplitude"
    assert len(param_errors[0]["err"]) == 1
    assert np.isfinite(param_errors[0]["err"][0])
    assert param_errors[0]["err"][0] >= 0

    assert power_means.shape == power_errors.shape
    assert power_means.shape == (3,)
    np.testing.assert_allclose(power_means, np.zeros(3), atol=0.0)
    assert np.all(np.isfinite(power_errors))
    assert np.all(power_errors >= 0)

    DsCache.clear()


def test_get_rms_spectrum_returns_rmf_enriched_energy_bands(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    rmf_destination = write_minimal_rmf_file(tmp_path / "minimal.rmf")
    DaveEngine.apply_rmf_file_to_dataset(destination, rmf_destination, "PHA")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_rms_spectrum(
        destination,
        "",
        "",
        [],
        axis,
        16,
        1,
        128,
        "frac",
        "Avg",
        0,
        [0.001, 0.02],
        [0, 1024],
        4,
        0,
    )

    assert len(result) == 6
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    np.testing.assert_allclose(result[0]["values"], [128.0, 384.0, 640.0, 896.0])
    np.testing.assert_allclose(
        result[1]["values"],
        [0.308363, 0.359458, 0.310411, 0.372943],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"],
        [0.045118, 0.052207, 0.041511, 0.053571],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[2]["values"], [1023.351532], rtol=1e-6)
    assert len(result[3]["values"]) == 0
    np.testing.assert_allclose(result[4]["values"], [0.001, 0.02])
    assert np.isfinite(result[5]["values"])
    assert result[5]["values"] > 0

    DsCache.clear()


def test_get_rms_spectrum_uses_external_single_gti(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    rmf_destination = write_minimal_rmf_file(tmp_path / "minimal.rmf")
    DaveEngine.apply_rmf_file_to_dataset(destination, rmf_destination, "PHA")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_rms_spectrum(
        destination,
        "",
        destination,
        [],
        axis,
        16,
        1,
        128,
        "frac",
        "Avg",
        0,
        [0.001, 0.02],
        [0, 1024],
        4,
        0,
    )

    assert len(result) == 6
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    np.testing.assert_allclose(result[0]["values"], [128.0, 384.0, 640.0, 896.0])
    np.testing.assert_allclose(
        result[1]["values"],
        [0.308363, 0.359458, 0.310411, 0.372943],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"],
        [0.045118, 0.052207, 0.041511, 0.053571],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[2]["values"], [1017.783001], rtol=1e-6)
    assert len(result[3]["values"]) == 0
    np.testing.assert_allclose(result[4]["values"], [0.001, 0.02])
    assert np.isfinite(result[5]["values"])
    assert result[5]["values"] > 0

    DsCache.clear()


def test_get_rms_spectrum_respects_frequency_range(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    rmf_destination = write_minimal_rmf_file(tmp_path / "minimal.rmf")
    DaveEngine.apply_rmf_file_to_dataset(destination, rmf_destination, "PHA")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_rms_spectrum(
        destination,
        "",
        "",
        [],
        axis,
        16,
        1,
        128,
        "frac",
        "Avg",
        0,
        [0.02, 0.04],
        [0, 1024],
        4,
        0,
    )

    assert len(result) == 6
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    np.testing.assert_allclose(result[0]["values"], [128.0, 384.0, 640.0, 896.0])
    np.testing.assert_allclose(
        result[1]["values"],
        [0.256159, 0.306741, 0.267405, 0.236801],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"],
        [0.04841, 0.057969, 0.050535, 0.044751],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[2]["values"], [1023.351532], rtol=1e-6)
    assert len(result[3]["values"]) == 0
    np.testing.assert_allclose(result[4]["values"], [0.02, 0.04])
    assert np.isfinite(result[5]["values"])
    assert result[5]["values"] > 0

    DsCache.clear()


def test_get_rms_spectrum_respects_energy_range(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    rmf_destination = write_minimal_rmf_file(tmp_path / "minimal.rmf")
    DaveEngine.apply_rmf_file_to_dataset(destination, rmf_destination, "PHA")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_rms_spectrum(
        destination,
        "",
        "",
        [],
        axis,
        16,
        1,
        128,
        "frac",
        "Avg",
        0,
        [0.001, 0.02],
        [128, 640],
        4,
        0,
    )

    assert len(result) == 6
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    np.testing.assert_allclose(result[0]["values"], [192.0, 320.0, 448.0, 576.0])
    np.testing.assert_allclose(
        result[1]["values"],
        [0.435393, 0.54991, 0.561072, 0.598184],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"],
        [0.060316, 0.074192, 0.08428, 0.080263],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[2]["values"], [1023.351532], rtol=1e-6)
    assert len(result[3]["values"]) == 0
    np.testing.assert_allclose(result[4]["values"], [0.001, 0.02])
    assert np.isfinite(result[5]["values"])
    assert result[5]["values"] > 0

    DsCache.clear()


def test_get_rms_spectrum_preserves_legacy_background_noop_behavior(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    rmf_destination = write_minimal_rmf_file(tmp_path / "minimal.rmf")
    DaveEngine.apply_rmf_file_to_dataset(destination, rmf_destination, "PHA")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    without_background = DaveEngine.get_rms_spectrum(
        destination,
        "",
        "",
        [],
        axis,
        16,
        1,
        128,
        "frac",
        "Avg",
        0,
        [0.001, 0.02],
        [0, 1024],
        4,
        0,
    )
    with_background = DaveEngine.get_rms_spectrum(
        destination,
        destination,
        "",
        [],
        axis,
        16,
        1,
        128,
        "frac",
        "Avg",
        0,
        [0.001, 0.02],
        [0, 1024],
        4,
        0,
    )

    assert_result_sections_allclose(with_background[:5], without_background[:5])
    assert np.isfinite(with_background[5]["values"])
    assert with_background[5]["values"] > 0
    assert np.isfinite(without_background[5]["values"])
    assert without_background[5]["values"] > 0

    DsCache.clear()


def test_get_rms_vs_countrate_returns_rmf_enriched_count_rate_bins(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    rmf_destination = write_minimal_rmf_file(tmp_path / "minimal.rmf")
    DaveEngine.apply_rmf_file_to_dataset(destination, rmf_destination, "PHA")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_rms_vs_countrate(
        destination,
        "",
        "",
        [],
        axis,
        16,
        4,
        0,
        [0.001, 0.02],
        [0, 1024],
        0,
    )

    assert len(result) == 6
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    np.testing.assert_allclose(
        result[0]["values"],
        [0.908333, 0.9625, 1.016667, 1.033333],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"],
        [0.102159, 0.213864, 0.098627, 0.120429],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"],
        [0.031693, 0.054498, 0.032516, 0.036003],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[2]["values"], [1023.351532], rtol=1e-6)
    assert len(result[3]["values"]) == 0
    np.testing.assert_allclose(result[4]["values"], [0.001, 0.02])
    assert np.isfinite(result[5]["values"])
    assert result[5]["values"] > 0

    DsCache.clear()


def test_get_rms_vs_countrate_respects_frequency_range(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    rmf_destination = write_minimal_rmf_file(tmp_path / "minimal.rmf")
    DaveEngine.apply_rmf_file_to_dataset(destination, rmf_destination, "PHA")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_rms_vs_countrate(
        destination,
        "",
        "",
        [],
        axis,
        16,
        4,
        0,
        [0.02, 0.04],
        [0, 1024],
        0,
    )

    assert len(result) == 6
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    np.testing.assert_allclose(
        result[0]["values"],
        [0.908333, 0.9625, 1.016667, 1.033333],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"],
        [0.126461, 0.141167, 0.147477, 0.203779],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"],
        [0.040147, 0.040881, 0.051172, 0.062518],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[2]["values"], [1023.351532], rtol=1e-6)
    assert len(result[3]["values"]) == 0
    np.testing.assert_allclose(result[4]["values"], [0.02, 0.04])
    assert np.isfinite(result[5]["values"])
    assert result[5]["values"] > 0

    DsCache.clear()


def test_get_rms_vs_countrate_uses_external_single_gti(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    rmf_destination = write_minimal_rmf_file(tmp_path / "minimal.rmf")
    DaveEngine.apply_rmf_file_to_dataset(destination, rmf_destination, "PHA")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_rms_vs_countrate(
        destination,
        "",
        destination,
        [],
        axis,
        16,
        4,
        0,
        [0.001, 0.02],
        [0, 1024],
        0,
    )

    assert len(result) == 6
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    np.testing.assert_allclose(
        result[0]["values"],
        [0.9, 0.9625, 1.008333, 1.045833],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"],
        [0.078219, 0.213864, 0.125251, 0.127657],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"],
        [0.027212, 0.054498, 0.036744, 0.04327],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[2]["values"], [1017.783001], rtol=1e-6)
    assert len(result[3]["values"]) == 0
    np.testing.assert_allclose(result[4]["values"], [0.001, 0.02])
    assert np.isfinite(result[5]["values"])
    assert result[5]["values"] > 0

    DsCache.clear()


def test_get_rms_vs_countrate_preserves_legacy_background_noop_behavior(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    rmf_destination = write_minimal_rmf_file(tmp_path / "minimal.rmf")
    DaveEngine.apply_rmf_file_to_dataset(destination, rmf_destination, "PHA")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    without_background = DaveEngine.get_rms_vs_countrate(
        destination,
        "",
        "",
        [],
        axis,
        16,
        4,
        0,
        [0.001, 0.02],
        [0, 1024],
        0,
    )
    with_background = DaveEngine.get_rms_vs_countrate(
        destination,
        destination,
        "",
        [],
        axis,
        16,
        4,
        0,
        [0.001, 0.02],
        [0, 1024],
        0,
    )

    assert_result_sections_allclose(with_background[:5], without_background[:5])
    assert np.isfinite(with_background[5]["values"])
    assert with_background[5]["values"] > 0
    assert np.isfinite(without_background[5]["values"])
    assert without_background[5]["values"] > 0

    DsCache.clear()


def test_get_covariance_spectrum_returns_rmf_enriched_energy_bands(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    rmf_destination = write_minimal_rmf_file(tmp_path / "minimal.rmf")
    DaveEngine.apply_rmf_file_to_dataset(destination, rmf_destination, "PHA")

    result = DaveEngine.get_covariance_spectrum(
        destination,
        "",
        "",
        [],
        16,
        [0, 1024],
        [0, 1024],
        4,
        -1,
    )

    assert len(result) == 2
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
    ]
    np.testing.assert_allclose(result[0]["values"], [128.0, 384.0, 640.0, 896.0])
    np.testing.assert_allclose(
        result[1]["values"],
        [-8.161568, -6.386417, -6.321365, -6.514097],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"],
        [0.376363, 0.334059, 0.323344, 0.356999],
        rtol=1e-6,
    )

    DsCache.clear()


def test_get_phase_lag_spectrum_returns_rmf_enriched_energy_bands(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    rmf_destination = write_minimal_rmf_file(tmp_path / "minimal.rmf")
    DaveEngine.apply_rmf_file_to_dataset(destination, rmf_destination, "PHA")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_phase_lag_spectrum(
        destination,
        "",
        "",
        [],
        axis,
        16,
        1,
        128,
        "leahy",
        "Sng",
        0,
        [0.001, 0.02],
        [0, 1024],
        4,
    )

    assert len(result) == 5
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    np.testing.assert_allclose(result[0]["values"], [128.0, 384.0, 640.0, 896.0])
    np.testing.assert_allclose(
        result[1]["values"],
        [-2.34479, 5.243186, 10.434092, -11.959425],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"],
        [5.499072, 8.552146, 7.531247, 8.706442],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[2]["values"], [1023.351532], rtol=1e-6)
    assert len(result[3]["values"]) == 0
    np.testing.assert_allclose(result[4]["values"], [0.001, 0.02])

    DsCache.clear()


def test_get_phase_lag_spectrum_uses_external_single_gti(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    rmf_destination = write_minimal_rmf_file(tmp_path / "minimal.rmf")
    DaveEngine.apply_rmf_file_to_dataset(destination, rmf_destination, "PHA")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_phase_lag_spectrum(
        destination,
        "",
        destination,
        [],
        axis,
        16,
        1,
        128,
        "leahy",
        "Sng",
        0,
        [0.001, 0.02],
        [0, 1024],
        4,
    )

    assert len(result) == 5
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    np.testing.assert_allclose(result[0]["values"], [128.0, 384.0, 640.0, 896.0])
    np.testing.assert_allclose(
        result[1]["values"],
        [-2.511354, 5.879439, 10.472145, -12.029426],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"],
        [5.464701, 8.370345, 7.768964, 8.65081],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[2]["values"], [1017.783001], rtol=1e-6)
    assert len(result[3]["values"]) == 0
    np.testing.assert_allclose(result[4]["values"], [0.001, 0.02])

    DsCache.clear()


def test_get_phase_lag_spectrum_respects_frequency_range(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    rmf_destination = write_minimal_rmf_file(tmp_path / "minimal.rmf")
    DaveEngine.apply_rmf_file_to_dataset(destination, rmf_destination, "PHA")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_phase_lag_spectrum(
        destination,
        "",
        "",
        [],
        axis,
        16,
        1,
        128,
        "leahy",
        "Sng",
        0,
        [0.02, 0.04],
        [0, 1024],
        4,
    )

    assert len(result) == 5
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    np.testing.assert_allclose(result[0]["values"], [128.0, 384.0, 640.0, 896.0])
    np.testing.assert_allclose(
        result[1]["values"],
        [-4.788429, 2.623091, 0.880774, -0.068366],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"],
        [11.103803, 8.620199, 8.495959, 9.492308],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[2]["values"], [1023.351532], rtol=1e-6)
    assert len(result[3]["values"]) == 0
    np.testing.assert_allclose(result[4]["values"], [0.02, 0.04])

    DsCache.clear()


def test_get_phase_lag_spectrum_respects_segment_size(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    rmf_destination = write_minimal_rmf_file(tmp_path / "minimal.rmf")
    DaveEngine.apply_rmf_file_to_dataset(destination, rmf_destination, "PHA")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_phase_lag_spectrum(
        destination,
        "",
        "",
        [],
        axis,
        16,
        1,
        64,
        "leahy",
        "Avg",
        0,
        [0.001, 0.02],
        [0, 1024],
        4,
    )

    assert len(result) == 5
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    np.testing.assert_allclose(result[0]["values"], [128.0, 384.0, 640.0, 896.0])
    np.testing.assert_allclose(
        result[1]["values"],
        [-3.020591, -0.466205, 4.851877, -4.683798],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"],
        [16.083733, 4.267707, 4.444882, 9.049596],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[2]["values"], [1023.351532], rtol=1e-6)
    assert len(result[3]["values"]) == 0
    np.testing.assert_allclose(result[4]["values"], [0.001, 0.02])

    DsCache.clear()


def test_get_phase_lag_spectrum_preserves_legacy_background_noop_behavior(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    rmf_destination = write_minimal_rmf_file(tmp_path / "minimal.rmf")
    bck_destination = write_decimated_event_background(
        destination,
        tmp_path / "background.evt",
        step=4,
    )
    DaveEngine.apply_rmf_file_to_dataset(destination, rmf_destination, "PHA")
    DaveEngine.apply_rmf_file_to_dataset(bck_destination, rmf_destination, "PHA")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    without_background = DaveEngine.get_phase_lag_spectrum(
        destination,
        "",
        "",
        [],
        axis,
        16,
        1,
        128,
        "leahy",
        "Sng",
        0,
        [0.001, 0.02],
        [0, 1024],
        4,
    )
    with_background = DaveEngine.get_phase_lag_spectrum(
        destination,
        bck_destination,
        "",
        [],
        axis,
        16,
        1,
        128,
        "leahy",
        "Sng",
        0,
        [0.001, 0.02],
        [0, 1024],
        4,
    )

    assert_result_sections_allclose(with_background, without_background)

    DsCache.clear()


def test_get_dynamical_spectrum_returns_filtered_frequency_grid():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_dynamical_spectrum(
        destination,
        "",
        "",
        [],
        axis,
        16,
        1,
        128,
        "leahy",
        [0, 0.02],
        0,
    )

    assert len(result) == 5
    assert [sorted(item.keys()) for item in result] == [["values"]] * 5
    np.testing.assert_allclose(result[0]["values"], [0.007812, 0.015625], rtol=1e-6)
    assert len(result[1]["values"]) == 8
    assert [len(power["values"]) for power in result[1]["values"]] == [2] * 8
    np.testing.assert_allclose(
        result[1]["values"][0]["values"],
        [7.505854, 1.041041],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][1]["values"],
        [0.230192, 2.002002],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[2]["values"][:3],
        [63.763644, 191.763644, 319.763644],
        rtol=1e-6,
    )
    assert len(result[2]["values"]) == 8
    np.testing.assert_allclose(result[3]["values"], [1024.0])
    assert result[4]["values"] == ["@WARN@GTIs obtained by splitting with segment length"]

    DsCache.clear()


def test_get_dynamical_spectrum_respects_narrow_frequency_range():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_dynamical_spectrum(
        destination,
        "",
        "",
        [],
        axis,
        16,
        1,
        128,
        "leahy",
        [0.01, 0.02],
        0,
    )

    assert len(result) == 5
    assert [sorted(item.keys()) for item in result] == [["values"]] * 5
    np.testing.assert_allclose(result[0]["values"], [0.015625], rtol=1e-6)
    assert len(result[1]["values"]) == 8
    assert [len(power["values"]) for power in result[1]["values"]] == [1] * 8
    np.testing.assert_allclose(
        result[1]["values"][0]["values"],
        [1.041041],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][1]["values"],
        [2.002002],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[2]["values"][:3],
        [63.763644, 191.763644, 319.763644],
        rtol=1e-6,
    )
    assert len(result[2]["values"]) == 8
    np.testing.assert_allclose(result[3]["values"], [1024.0])
    assert result[4]["values"] == ["@WARN@GTIs obtained by splitting with segment length"]

    DsCache.clear()


def test_get_dynamical_spectrum_respects_alternate_segment_size():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_dynamical_spectrum(
        destination,
        "",
        "",
        [],
        axis,
        16,
        1,
        256,
        "leahy",
        [0, 0.02],
        0,
    )

    assert len(result) == 5
    assert [sorted(item.keys()) for item in result] == [["values"]] * 5
    np.testing.assert_allclose(
        result[0]["values"],
        [0.003906, 0.007812, 0.011719, 0.015625, 0.019531],
        rtol=1e-6,
    )
    assert len(result[1]["values"]) == 4
    assert [len(power["values"]) for power in result[1]["values"]] == [5] * 4
    np.testing.assert_allclose(
        result[1]["values"][0]["values"],
        [1.714107, 3.129952, 4.738862, 0.416416, 1.139602],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][1]["values"],
        [0.276074, 0.26085, 0.337636, 1.097097, 1.052814],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[2]["values"][:3],
        [127.763644, 383.763644, 639.763644],
        rtol=1e-6,
    )
    assert len(result[2]["values"]) == 4
    np.testing.assert_allclose(result[3]["values"], [1024.0])
    assert result[4]["values"] == ["@WARN@GTIs obtained by splitting with segment length"]

    DsCache.clear()


def test_get_dynamical_spectrum_uses_external_gti():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    gti_destination = FileUtils.get_destination(TEST_RESOURCES, "test_Gtis.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_dynamical_spectrum(
        destination,
        "",
        gti_destination,
        [],
        axis,
        16,
        1,
        128,
        "leahy",
        [0, 0.02],
        0,
    )

    assert len(result) == 5
    assert [sorted(item.keys()) for item in result] == [["values"]] * 5
    np.testing.assert_allclose(result[0]["values"], [0.007812, 0.015625], rtol=1e-6)
    assert len(result[1]["values"]) == 3
    assert [len(power["values"]) for power in result[1]["values"]] == [2] * 3
    np.testing.assert_allclose(
        result[1]["values"][0]["values"],
        [7.746227, 1.07438],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][1]["values"],
        [1.098444, 0.016529],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[2]["values"],
        [63.763644, 488.763644, 888.763644],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[3]["values"], [1024.0])
    assert result[4]["values"] == [""]

    DsCache.clear()


def test_get_dynamical_spectrum_applies_background_subtraction(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    bck_destination = write_decimated_event_background(
        destination,
        tmp_path / "background.evt",
    )
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_dynamical_spectrum(
        destination,
        bck_destination,
        "",
        [],
        axis,
        16,
        1,
        128,
        "leahy",
        [0, 0.02],
        0,
    )

    assert len(result) == 5
    assert [sorted(item.keys()) for item in result] == [["values"]] * 5
    np.testing.assert_allclose(result[0]["values"], [0.007812, 0.015625], rtol=1e-6)
    assert len(result[1]["values"]) == 8
    assert [len(power["values"]) for power in result[1]["values"]] == [2] * 8
    np.testing.assert_allclose(
        result[1]["values"][0]["values"],
        [4.703058, 0.96],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][1]["values"],
        [0.156654, 0.277333],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[2]["values"][:3],
        [63.763644, 191.763644, 319.763644],
        rtol=1e-6,
    )
    assert len(result[2]["values"]) == 8
    np.testing.assert_allclose(result[3]["values"], [1024.0])
    assert result[4]["values"] == ["@WARN@GTIs obtained by splitting with segment length"]

    DsCache.clear()


def test_get_lomb_scargle_results_returns_frequency_power_grid():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_lomb_scargle_results(
        destination,
        "",
        "",
        [],
        axis,
        16,
        [0.001, 0.02],
        1,
        "standard",
        1,
    )

    assert len(result) == 4
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
    ]
    assert len(result[0]["values"]) == 20
    assert len(result[1]["values"]) == 20
    assert len(result[1]["error_values"]) == 0
    np.testing.assert_allclose(
        result[0]["values"][:5],
        [0.001, 0.001992, 0.002984, 0.003976, 0.004968],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:5],
        [0.002348, 0.078206, 0.029882, 0.003212, 0.01129],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[2]["values"], [1024.0])
    assert result[3]["values"] == [""]

    DsCache.clear()


def test_get_lomb_scargle_results_respects_psd_normalization():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_lomb_scargle_results(
        destination,
        "",
        "",
        [],
        axis,
        16,
        [0.001, 0.02],
        1,
        "psd",
        1,
    )

    assert len(result) == 4
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
    ]
    assert len(result[0]["values"]) == 20
    assert len(result[1]["values"]) == 20
    assert len(result[1]["error_values"]) == 0
    np.testing.assert_allclose(
        result[0]["values"][:5],
        [0.001, 0.001992, 0.002984, 0.003976, 0.004968],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:5],
        [0.83019, 27.65509, 10.566956, 1.135949, 3.992469],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[2]["values"], [1024.0])
    assert result[3]["values"] == [""]

    DsCache.clear()


def test_get_lomb_scargle_results_respects_frequency_range():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_lomb_scargle_results(
        destination,
        "",
        "",
        [],
        axis,
        16,
        [0.005, 0.012],
        1,
        "standard",
        1,
    )

    assert len(result) == 4
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
    ]
    assert len(result[0]["values"]) == 8
    assert len(result[1]["values"]) == 8
    assert len(result[1]["error_values"]) == 0
    np.testing.assert_allclose(
        result[0]["values"],
        [0.005, 0.005992, 0.006984, 0.007976, 0.008968, 0.00996, 0.010952, 0.011944],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"],
        [0.010648, 0.055265, 0.013159, 0.037015, 0.006702, 0.02625, 0.042991, 0.02753],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[2]["values"], [1024.0])
    assert result[3]["values"] == [""]

    DsCache.clear()


def test_get_lomb_scargle_results_respects_samples_per_peak():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_lomb_scargle_results(
        destination,
        "",
        "",
        [],
        axis,
        16,
        [0.001, 0.02],
        1,
        "standard",
        4,
    )

    assert len(result) == 4
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
    ]
    assert len(result[0]["values"]) == 78
    assert len(result[1]["values"]) == 78
    assert len(result[1]["error_values"]) == 0
    np.testing.assert_allclose(
        result[0]["values"][:10],
        [0.001, 0.001248, 0.001496, 0.001744, 0.001992, 0.00224, 0.002488, 0.002736, 0.002984, 0.003232],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[0]["values"][-5:],
        [0.019105, 0.019353, 0.019601, 0.019849, 0.020097],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:10],
        [0.002348, 0.014592, 0.047718, 0.080397, 0.078206, 0.055437, 0.027042, 0.018809, 0.029882, 0.031496],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[2]["values"], [1024.0])
    assert result[3]["values"] == [""]

    DsCache.clear()


def test_get_lomb_scargle_results_applies_external_gti_dataset():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    gti_destination = FileUtils.get_destination(TEST_RESOURCES, "test_Gtis.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_lomb_scargle_results(
        destination,
        "",
        gti_destination,
        [],
        axis,
        16,
        [0.001, 0.02],
        1,
        "standard",
        1,
    )

    assert len(result) == 4
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
    ]
    assert len(result[0]["values"]) == 20
    assert len(result[1]["values"]) == 20
    assert len(result[1]["error_values"]) == 0
    np.testing.assert_allclose(
        result[0]["values"][:5],
        [0.001, 0.001992, 0.002984, 0.003976, 0.004968],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:10],
        [0.130618, 0.390146, 0.226904, 0.014643, 0.000248, 0.007687, 0.028161, 0.03717, 0.003099, 0.011046],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[2]["values"], [1024.0])
    assert result[3]["values"] == [""]

    DsCache.clear()


def test_get_lomb_scargle_results_applies_background_subtraction():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    bck_destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_lomb_scargle_results(
        destination,
        bck_destination,
        "",
        [],
        axis,
        16,
        [0.001, 0.02],
        1,
        "standard",
        1,
    )

    assert len(result) == 4
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
    ]
    assert len(result[0]["values"]) == 20
    assert len(result[1]["values"]) == 20
    assert len(result[1]["error_values"]) == 0
    np.testing.assert_allclose(
        result[0]["values"][:5],
        [0.001, 0.001992, 0.002984, 0.003976, 0.004968],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[1]["values"], np.zeros(20), atol=0.0)
    np.testing.assert_allclose(result[2]["values"], [1024.0])
    assert result[3]["values"] == [""]

    DsCache.clear()


def test_get_lomb_scargle_results_applies_decimated_background_subtraction(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    bck_destination = write_decimated_event_background(
        destination,
        tmp_path / "background.evt",
        step=4,
    )
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_lomb_scargle_results(
        destination,
        bck_destination,
        "",
        [],
        axis,
        16,
        [0.001, 0.02],
        1,
        "standard",
        1,
    )

    assert len(result) == 4
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
    ]
    assert len(result[0]["values"]) == 20
    assert len(result[1]["values"]) == 20
    assert len(result[1]["error_values"]) == 0
    np.testing.assert_allclose(
        result[0]["values"][:5],
        [0.001, 0.001992, 0.002984, 0.003976, 0.004968],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:10],
        [0.011966, 0.084501, 0.024232, 0.00608, 0.001513, 0.110457, 0.01732, 0.036309, 0.044332, 0.037769],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][-5:],
        [0.023671, 0.017398, 0.009613, 0.005444, 0.003609],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[2]["values"], [1024.0])
    assert result[3]["values"] == [""]

    DsCache.clear()


def test_get_lomb_scargle_results_applies_backscale_background_scaling(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    src_destination = write_event_file_with_backscale(
        destination,
        tmp_path / "source_backscale.evt",
        backscale=2,
    )
    bck_destination = write_event_file_with_backscale(
        destination,
        tmp_path / "background_backscale.evt",
        backscale=4,
        step=4,
    )
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_lomb_scargle_results(
        src_destination,
        bck_destination,
        "",
        [],
        axis,
        16,
        [0.001, 0.02],
        1,
        "standard",
        1,
    )

    assert len(result) == 4
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
    ]
    assert len(result[0]["values"]) == 20
    assert len(result[1]["values"]) == 20
    assert len(result[1]["error_values"]) == 0
    np.testing.assert_allclose(
        result[0]["values"][:5],
        [0.001, 0.001992, 0.002984, 0.003976, 0.004968],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:10],
        [0.006801, 0.092102, 0.029243, 0.000066, 0.005313, 0.085931, 0.015655, 0.038523, 0.020914, 0.034335],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][-5:],
        [0.015294, 0.02204, 0.001382, 0.006384, 0.001408],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[2]["values"], [1024.0])
    assert result[3]["values"] == [""]

    DsCache.clear()


def test_get_pulse_search_returns_frequency_statistic_grid():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_pulse_search(
        destination,
        "",
        "",
        [],
        axis,
        16,
        [0.001, 0.02],
        "z_n_search",
        1,
        2,
        16,
        5000,
    )

    assert len(result) == 4
    assert [sorted(item.keys()) for item in result] == [["values"]] * 4
    assert len(result[0]["values"]) == 20
    assert len(result[1]["values"]) == 20
    np.testing.assert_allclose(
        result[0]["values"][:5],
        [0.001, 0.001977, 0.002954, 0.003932, 0.004909],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:5],
        [2.751628, 2.080633, 2.802835, 1.970652, 1.71717],
        rtol=1e-6,
    )
    assert len(result[2]["values"]) == 0
    assert len(result[3]["values"]) == 0

    DsCache.clear()


def test_get_pulse_search_respects_alternate_harmonic_bin_settings():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_pulse_search(
        destination,
        "",
        "",
        [],
        axis,
        16,
        [0.001, 0.02],
        "z_n_search",
        1,
        3,
        32,
        5000,
    )

    assert len(result) == 4
    assert [sorted(item.keys()) for item in result] == [["values"]] * 4
    assert [len(item["values"]) for item in result] == [20, 20, 0, 0]
    np.testing.assert_allclose(
        result[0]["values"][:5],
        [0.001, 0.001977, 0.002954, 0.003932, 0.004909],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:10],
        [4.178098, 5.064057, 4.654181, 2.596661, 1.862972, 5.038747, 5.891754, 7.101251, 2.007131, 7.113326],
        rtol=1e-6,
    )

    DsCache.clear()


def test_get_pulse_search_applies_external_gti_dataset():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    gti_destination = FileUtils.get_destination(TEST_RESOURCES, "test_Gtis.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_pulse_search(
        destination,
        "",
        gti_destination,
        [],
        axis,
        16,
        [0.001, 0.02],
        "z_n_search",
        1,
        2,
        16,
        5000,
    )

    assert len(result) == 4
    assert [sorted(item.keys()) for item in result] == [["values"]] * 4
    assert [len(item["values"]) for item in result] == [20, 20, 1, 1]
    np.testing.assert_allclose(
        result[0]["values"][:5],
        [0.001, 0.001983, 0.002965, 0.003948, 0.00493],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[0]["values"][-5:],
        [0.015738, 0.01672, 0.017703, 0.018685, 0.019668],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:10],
        [239.816379, 173.170277, 98.336257, 19.293441, 3.869556, 10.76819, 11.732982, 16.448507, 2.193519, 4.382415],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[2]["values"], [0.001], rtol=1e-6)
    np.testing.assert_allclose(result[3]["values"], [239.816379], rtol=1e-6)

    DsCache.clear()


def test_get_pulse_search_preserves_legacy_background_noop_behavior():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    bck_destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    without_background = DaveEngine.get_pulse_search(
        destination,
        "",
        "",
        [],
        axis,
        16,
        [0.001, 0.02],
        "z_n_search",
        1,
        2,
        16,
        5000,
    )
    with_background = DaveEngine.get_pulse_search(
        destination,
        bck_destination,
        "",
        [],
        axis,
        16,
        [0.001, 0.02],
        "z_n_search",
        1,
        2,
        16,
        5000,
    )

    assert len(with_background) == len(without_background)
    assert [sorted(item.keys()) for item in with_background] == [
        sorted(item.keys()) for item in without_background
    ]
    for actual, expected in zip(with_background, without_background):
        np.testing.assert_allclose(actual["values"], expected["values"], rtol=1e-6)

    DsCache.clear()


def test_get_pulse_search_epoch_folding_returns_candidate_peaks():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_pulse_search(
        destination,
        "",
        "",
        [],
        axis,
        16,
        [0.001, 0.02],
        "epoch_folding",
        1,
        2,
        16,
        5000,
    )

    assert len(result) == 4
    assert [sorted(item.keys()) for item in result] == [["values"]] * 4
    assert [len(item["values"]) for item in result] == [20, 20, 4, 4]
    np.testing.assert_allclose(
        result[0]["values"][:5],
        [0.001, 0.001977, 0.002954, 0.003932, 0.004909],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:5],
        [7.498998, 10.609218, 14.360721, 8.172345, 7.97996],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[2]["values"],
        [0.015658, 0.009795, 0.019566, 0.011749],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[3]["values"],
        [24.813627, 23.274549, 21.639279, 19.811623],
        rtol=1e-6,
    )

    DsCache.clear()


def test_get_phaseogram_returns_phase_time_profile_grid():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_phaseogram(
        destination,
        "",
        "",
        [],
        axis,
        16,
        0.01,
        16,
        8,
        0,
        0,
    )

    assert len(result) == 6
    assert [sorted(item.keys()) for item in result] == [["values"]] * 6
    assert len(result[0]["values"]) == 8
    assert [len(row) for row in result[0]["values"]] == [32] * 8
    assert len(result[1]["values"]) == 33
    assert len(result[2]["values"]) == 9
    assert len(result[3]["values"]) == 32
    assert len(result[4]["values"]) == 8
    assert len(result[5]["values"]) == 2
    np.testing.assert_allclose(
        result[0]["values"][0][:5],
        [12.0, 13.0, 13.0, 17.0, 10.0],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:5],
        [0.0, 0.0625, 0.125, 0.1875, 0.25],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[2]["values"][:3],
        [0.0, 127.918941, 255.837883],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[3]["values"][:5],
        [0.03125, 0.09375, 0.15625, 0.21875, 0.28125],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[4]["values"][:5],
        [246.0, 250.0, 270.0, 244.0, 224.0],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[5]["values"],
        [233.957096, 266.574591],
        rtol=1e-6,
    )

    DsCache.clear()


def test_get_phaseogram_respects_alternate_phase_time_binning():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_phaseogram(
        destination,
        "",
        "",
        [],
        axis,
        16,
        0.01,
        12,
        6,
        0,
        0,
    )

    assert len(result) == 6
    assert [sorted(item.keys()) for item in result] == [["values"]] * 6
    assert len(result[0]["values"]) == 6
    assert [len(row) for row in result[0]["values"]] == [24] * 6
    assert len(result[1]["values"]) == 25
    assert len(result[2]["values"]) == 7
    assert len(result[3]["values"]) == 24
    assert len(result[4]["values"]) == 6
    assert len(result[5]["values"]) == 2
    np.testing.assert_allclose(
        result[0]["values"][0][:8],
        [18.0, 16.0, 21.0, 19.0, 14.0, 12.0, 9.0, 13.0],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:6],
        [0.0, 0.083333, 0.166667, 0.25, 0.333333, 0.416667],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[2]["values"][:4],
        [0.0, 170.558589, 341.117177, 511.675766],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[3]["values"][:8],
        [0.041667, 0.125, 0.208333, 0.291667, 0.375, 0.458333, 0.541667, 0.625],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[4]["values"],
        [326.0, 346.0, 338.0, 302.0, 362.0, 324.0],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[5]["values"],
        [314.760869, 352.266569],
        rtol=1e-6,
    )

    DsCache.clear()


def test_get_phaseogram_respects_frequency_derivatives():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_phaseogram(
        destination,
        "",
        "",
        [],
        axis,
        16,
        0.01,
        16,
        8,
        1e-4,
        1e-7,
    )

    assert len(result) == 6
    assert [sorted(item.keys()) for item in result] == [["values"]] * 6
    assert len(result[0]["values"]) == 8
    assert [len(row) for row in result[0]["values"]] == [32] * 8
    assert len(result[1]["values"]) == 33
    assert len(result[2]["values"]) == 9
    assert len(result[3]["values"]) == 32
    assert len(result[4]["values"]) == 8
    assert len(result[5]["values"]) == 2
    np.testing.assert_allclose(
        result[0]["values"][0][:12],
        [14.0, 14.0, 7.0, 12.0, 12.0, 9.0, 7.0, 6.0, 6.0, 3.0, 5.0, 5.0],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[0]["values"][3][:12],
        [6.0, 6.0, 8.0, 6.0, 17.0, 13.0, 10.0, 5.0, 2.0, 4.0, 11.0, 9.0],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:6],
        [0.0, 0.0625, 0.125, 0.1875, 0.25, 0.3125],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[2]["values"][:4],
        [0.0, 127.918941, 255.837883, 383.756824],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[4]["values"],
        [246.0, 250.0, 270.0, 244.0, 224.0, 250.0, 270.0, 244.0],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[5]["values"],
        [233.957096, 266.574591],
        rtol=1e-6,
    )

    DsCache.clear()


def test_get_phaseogram_applies_binary_time_delay_correction():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_phaseogram(
        destination,
        "",
        "",
        [],
        axis,
        16,
        0.01,
        16,
        8,
        0,
        0,
        [256.0, 25.0, 0.0],
    )

    assert len(result) == 6
    assert [sorted(item.keys()) for item in result] == [["values"]] * 6
    assert len(result[0]["values"]) == 8
    assert [len(row) for row in result[0]["values"]] == [32] * 8
    assert len(result[1]["values"]) == 33
    assert len(result[2]["values"]) == 9
    assert len(result[3]["values"]) == 32
    assert len(result[4]["values"]) == 8
    assert len(result[5]["values"]) == 2
    np.testing.assert_allclose(
        result[0]["values"][0][:12],
        [22.0, 17.0, 16.0, 8.0, 5.0, 5.0, 4.0, 4.0, 5.0, 4.0, 9.0, 7.0],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[0]["values"][3][:12],
        [17.0, 15.0, 5.0, 2.0, 4.0, 5.0, 7.0, 7.0, 3.0, 6.0, 4.0, 4.0],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:6],
        [0.0, 0.0625, 0.125, 0.1875, 0.25, 0.3125],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[2]["values"][:4],
        [-0.145025, 127.823652, 255.79233, 383.761008],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[4]["values"],
        [246.0, 250.0, 270.0, 244.0, 224.0, 250.0, 270.0, 244.0],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[5]["values"],
        [233.957096, 266.574591],
        rtol=1e-6,
    )

    DsCache.clear()


def test_get_phaseogram_applies_external_gti_dataset():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    gti_destination = FileUtils.get_destination(TEST_RESOURCES, "test_Gtis.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_phaseogram(
        destination,
        "",
        gti_destination,
        [],
        axis,
        16,
        0.01,
        16,
        8,
        0,
        0,
    )

    assert len(result) == 6
    assert [sorted(item.keys()) for item in result] == [["values"]] * 6
    assert len(result[0]["values"]) == 8
    assert [len(row) for row in result[0]["values"]] == [32] * 8
    assert len(result[1]["values"]) == 33
    assert len(result[2]["values"]) == 9
    assert len(result[3]["values"]) == 32
    assert len(result[4]["values"]) == 8
    assert len(result[5]["values"]) == 2
    np.testing.assert_allclose(
        result[0]["values"][0][:12],
        [12.0, 13.0, 13.0, 17.0, 10.0, 5.0, 4.0, 1.0, 3.0, 5.0, 4.0, 5.0],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[0]["values"][3][:12],
        [7.0, 2.0, 0.0, 0.0, 8.0, 4.0, 6.0, 4.0, 9.0, 5.0, 5.0, 7.0],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:6],
        [0.0, 0.0625, 0.125, 0.1875, 0.25, 0.3125],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[2]["values"][:4],
        [0.0, 127.222875, 254.44575, 381.668625],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[4]["values"],
        [246.0, 190.0, 0.0, 160.0, 204.0, 0.0, 134.0, 250.0],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[5]["values"],
        [135.848227, 161.192949],
        rtol=1e-6,
    )

    DsCache.clear()


def test_get_phaseogram_preserves_legacy_background_noop_behavior():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    bck_destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    without_background = DaveEngine.get_phaseogram(
        destination,
        "",
        "",
        [],
        axis,
        16,
        0.01,
        16,
        8,
        0,
        0,
    )
    with_background = DaveEngine.get_phaseogram(
        destination,
        bck_destination,
        "",
        [],
        axis,
        16,
        0.01,
        16,
        8,
        0,
        0,
    )

    assert len(with_background) == len(without_background)
    assert [sorted(item.keys()) for item in with_background] == [
        sorted(item.keys()) for item in without_background
    ]
    for actual, expected in zip(with_background, without_background):
        np.testing.assert_allclose(actual["values"], expected["values"], rtol=1e-6)

    DsCache.clear()


def test_get_lightcurve_returns_time_rate_and_baseline_grid():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]
    baseline_opts = {"niter": 10, "lam": 1000, "p": 0.01}
    meanflux_opts = {"niter": 10, "lam": 1000, "p": 0.01}

    result = DaveEngine.get_lightcurve(
        destination,
        "",
        "",
        [],
        axis,
        16,
        baseline_opts,
        meanflux_opts,
        None,
    )

    assert len(result) == 23
    assert [sorted(item.keys()) for item in result] == [["values"]] * 23
    assert [len(item["values"]) for item in result[:7]] == [64, 64, 64, 1, 1, 64, 64]
    assert [len(item["values"]) for item in result[7:]] == [0] * 16
    np.testing.assert_allclose(
        result[0]["values"][:5],
        [7.763644, 23.763644, 39.763644, 55.763644, 71.763644],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:5],
        [1.125, 0.9375, 0.625, 0.5625, 0.75],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[2]["values"][:5],
        [0.297622, 0.274629, 0.230489, 0.220427, 0.249221],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[3]["values"], [-0.236356], rtol=1e-6)
    np.testing.assert_allclose(result[4]["values"], [1024.763644], rtol=1e-6)
    np.testing.assert_allclose(
        result[5]["values"][:5],
        [0.602021, 0.610338, 0.61866, 0.626996, 0.635354],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[6]["values"][:5],
        [0.873659, 0.881976, 0.890298, 0.898634, 0.906992],
        rtol=1e-6,
    )
    assert len(result[22]["values"]) == 0

    DsCache.clear()


def test_get_lightcurve_applies_event_filters_to_rate_and_baseline():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]
    filters = [{"table": "EVENTS", "column": "PHA", "from": 0, "to": 512}]
    baseline_opts = {"niter": 10, "lam": 1000, "p": 0.01}
    meanflux_opts = {"niter": 10, "lam": 1000, "p": 0.01}

    result = DaveEngine.get_lightcurve(
        destination,
        "",
        "",
        filters,
        axis,
        16,
        baseline_opts,
        meanflux_opts,
        None,
    )

    assert len(result) == 23
    assert [sorted(item.keys()) for item in result] == [["values"]] * 23
    assert [len(item["values"]) for item in result[:7]] == [64, 64, 64, 1, 1, 64, 64]
    assert [len(item["values"]) for item in result[7:]] == [0] * 16
    np.testing.assert_allclose(
        result[0]["values"][:5],
        [7.763644, 23.763644, 39.763644, 55.763644, 71.763644],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:5],
        [0.6875, 0.625, 0.375, 0.25, 0.5],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[2]["values"][:5],
        [0.240066, 0.230489, 0.186362, 0.158659, 0.209798],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[3]["values"], [-0.236356], rtol=1e-6)
    np.testing.assert_allclose(result[4]["values"], [1024.763644], rtol=1e-6)
    np.testing.assert_allclose(
        result[5]["values"][:5],
        [0.282361, 0.278316, 0.274275, 0.270245, 0.266236],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[6]["values"][:5],
        [0.581671, 0.577626, 0.573585, 0.569556, 0.565546],
        rtol=1e-6,
    )
    assert len(result[22]["values"]) == 0

    DsCache.clear()


def test_get_lightcurve_uses_external_gti_ranges():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    gti_destination = FileUtils.get_destination(TEST_RESOURCES, "test_Gtis.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]
    baseline_opts = {"niter": 10, "lam": 1000, "p": 0.01}
    meanflux_opts = {"niter": 10, "lam": 1000, "p": 0.01}

    result = DaveEngine.get_lightcurve(
        destination,
        "",
        gti_destination,
        [],
        axis,
        16,
        baseline_opts,
        meanflux_opts,
        None,
    )

    assert len(result) == 23
    assert [sorted(item.keys()) for item in result] == [["values"]] * 23
    assert [len(item["values"]) for item in result[:7]] == [64, 64, 64, 3, 3, 64, 64]
    assert [len(item["values"]) for item in result[7:]] == [0] * 16
    np.testing.assert_allclose(
        result[0]["values"][:5],
        [7.763644, 23.763644, 39.763644, 55.763644, 71.763644],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:5],
        [1.125, 0.9375, 0.625, 0.5625, 0.75],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[2]["values"][:5],
        [0.297622, 0.274629, 0.230489, 0.220427, 0.249221],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[3]["values"],
        [-0.236356, 424.763644, 824.763644],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[4]["values"],
        [224.763644, 624.763644, 1024.763644],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[5]["values"][:5],
        [0.501704, 0.530559, 0.559422, 0.5883, 0.617206],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[6]["values"][:5],
        [0.780959, 0.809815, 0.838677, 0.867555, 0.896462],
        rtol=1e-6,
    )
    assert len(result[22]["values"]) == 0

    DsCache.clear()


def test_get_lightcurve_applies_background_subtraction(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    bck_destination = write_decimated_event_background(
        destination,
        tmp_path / "background.evt",
        step=4,
    )
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]
    baseline_opts = {"niter": 0, "lam": 1000, "p": 0.01}
    meanflux_opts = {"niter": 0, "lam": 1000, "p": 0.01}

    result = DaveEngine.get_lightcurve(
        destination,
        bck_destination,
        "",
        [],
        axis,
        16,
        baseline_opts,
        meanflux_opts,
        None,
    )

    assert len(result) == 23
    assert [sorted(item.keys()) for item in result] == [["values"]] * 23
    assert [len(item["values"]) for item in result[:7]] == [64, 64, 64, 1, 1, 0, 0]
    assert [len(item["values"]) for item in result[7:]] == [0] * 16
    np.testing.assert_allclose(
        result[0]["values"][:5],
        [7.763644, 23.763644, 39.763644, 55.763644, 71.763644],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:8],
        [0.6875, 0.6875, 0.5625, 0.25, 0.6875, 1.0, 0.625, 1.0625],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[2]["values"][:8],
        [0.35774, 0.317165, 0.250345, 0.280328, 0.267692, 0.375071, 0.338456, 0.356081],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[3]["values"], [-0.236356], rtol=1e-6)
    np.testing.assert_allclose(result[4]["values"], [1024.763644], rtol=1e-6)
    assert len(result[22]["values"]) == 0

    DsCache.clear()


def test_get_lightcurve_applies_backscale_background_scaling(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    src_destination = write_event_file_with_backscale(
        destination,
        tmp_path / "source_backscale.evt",
        backscale=2,
    )
    bck_destination = write_event_file_with_backscale(
        destination,
        tmp_path / "background_backscale.evt",
        backscale=4,
        step=4,
    )
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]
    baseline_opts = {"niter": 0, "lam": 1000, "p": 0.01}
    meanflux_opts = {"niter": 0, "lam": 1000, "p": 0.01}

    result = DaveEngine.get_lightcurve(
        src_destination,
        bck_destination,
        "",
        [],
        axis,
        16,
        baseline_opts,
        meanflux_opts,
        None,
    )

    assert len(result) == 23
    assert [sorted(item.keys()) for item in result] == [["values"]] * 23
    assert [len(item["values"]) for item in result[:7]] == [64, 64, 64, 1, 1, 0, 0]
    assert [len(item["values"]) for item in result[7:]] == [0] * 16
    np.testing.assert_allclose(
        result[0]["values"][:5],
        [7.763644, 23.763644, 39.763644, 55.763644, 71.763644],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:10],
        [0.90625, 0.8125, 0.59375, 0.40625, 0.71875, 1.1875, 0.8125, 1.1875, 0.90625, 0.75],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[2]["values"][:10],
        [0.305998, 0.281409, 0.232277, 0.228819, 0.250876, 0.333172, 0.291338, 0.32464, 0.305998, 0.250876],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[3]["values"], [-0.236356], rtol=1e-6)
    np.testing.assert_allclose(result[4]["values"], [1024.763644], rtol=1e-6)
    assert len(result[22]["values"]) == 0

    DsCache.clear()


def test_get_lightcurve_populates_variance_sections():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]
    baseline_opts = {"niter": 0, "lam": 1000, "p": 0.01}
    meanflux_opts = {"niter": 0, "lam": 1000, "p": 0.01}
    variance_opts = {"min_counts": 50, "min_bins": 2, "mean_count": 2}

    result = DaveEngine.get_lightcurve(
        destination,
        "",
        "",
        [],
        axis,
        16,
        baseline_opts,
        meanflux_opts,
        variance_opts,
    )

    assert len(result) == 23
    assert [sorted(item.keys()) for item in result] == [["values"]] * 23
    assert [len(item["values"]) for item in result[:7]] == [64, 64, 64, 1, 1, 0, 0]
    assert [len(item["values"]) for item in result[7:22]] == [
        16,
        16,
        16,
        16,
        16,
        16,
        8,
        8,
        16,
        16,
        8,
        8,
        8,
        16,
        12,
    ]
    assert len(result[22]["values"]) == 0
    np.testing.assert_allclose(
        result[7]["values"][:5],
        [39.763644, 103.763644, 167.763644, 231.763644, 295.763644],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[8]["values"][:5], [40.0] * 5)
    np.testing.assert_allclose(
        result[9]["values"][:5],
        [13.0, 17.75, 16.5, 14.75, 17.0],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[10]["values"][:5],
        [3.674235, 4.023369, 2.692582, 1.920286, 1.870829],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[11]["values"][:5],
        [-3.50562, -6.180609, -13.731418, -15.330337, -18.051],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[12]["values"][:5], [0.0] * 5)
    np.testing.assert_allclose(
        result[13]["values"][:5],
        [-4.843114, -14.530877, -15.813101, -14.204143, -11.47427],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[15]["values"][:5], [0.0] * 5)
    np.testing.assert_allclose(
        result[19]["values"][:5],
        [71.763644, 199.763644, 327.763644, 455.763644, 583.763644],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[20]["values"][:5], [80.0] * 5)
    np.testing.assert_allclose(
        result[21]["values"][:5],
        [-11.101236, -13.682664, -8.519807, -11.101236, -15.440374],
        rtol=1e-6,
    )

    DsCache.clear()


def test_get_lightcurve_reads_fits_lightcurve_input():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "Test_Input_2.lc")
    axis = [
        {"table": "RATE", "column": "TIME"},
        {"table": "RATE", "column": "RATE"},
    ]
    baseline_opts = {"niter": 0, "lam": 1000, "p": 0.01}
    meanflux_opts = {"niter": 0, "lam": 1000, "p": 0.01}

    result = DaveEngine.get_lightcurve(
        destination,
        "",
        "",
        [],
        axis,
        16,
        baseline_opts,
        meanflux_opts,
        None,
    )

    assert len(result) == 23
    assert [sorted(item.keys()) for item in result] == [["values"]] * 23
    assert [len(item["values"]) for item in result[:7]] == [10451, 10451, 10451, 3, 3, 0, 0]
    assert [len(item["values"]) for item in result[7:22]] == [0] * 15
    np.testing.assert_allclose(
        result[0]["values"][:8],
        [0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6.5, 7.5],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:8],
        [3830.0, 3791.0, 3681.0, 3605.0, 3815.0, 3785.0, 3733.0, 3889.0],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[2]["values"][:8],
        [61.886994, 61.571097, 60.671245, 60.041652, 61.765686, 61.522354, 61.098281, 62.361847],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[3]["values"],
        [0.5, 5594.5, 11294.5],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[4]["values"],
        [3434.5, 9134.5, 14771.5],
        rtol=1e-6,
    )
    assert result[22]["values"] == ["@WARN@Overriden Bin Size: 1.0"]

    DsCache.clear()


def test_get_power_density_spectrum_returns_frequency_power_grid():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_power_density_spectrum(
        destination,
        "",
        "",
        [],
        axis,
        16,
        1,
        0,
        "leahy",
        "Sng",
    )

    assert len(result) == 4
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
    ]
    assert len(result[0]["values"]) == 31
    assert len(result[1]["values"]) == 31
    assert len(result[1]["error_values"]) == 31
    np.testing.assert_allclose(
        result[0]["values"][:5],
        [0.000977, 0.001953, 0.00293, 0.003906, 0.004883],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:5],
        [0.085039, 3.642005, 1.243192, 0.046123, 0.601292],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"][:5],
        [0.085039, 3.642005, 1.243192, 0.046123, 0.601292],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[2]["values"], [1024.0])
    assert result[3]["values"] == [""]

    DsCache.clear()


def test_get_power_density_spectrum_uses_external_gti():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    gti_destination = FileUtils.get_destination(TEST_RESOURCES, "test_Gtis.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_power_density_spectrum(
        destination,
        "",
        gti_destination,
        [],
        axis,
        16,
        1,
        128,
        "leahy",
        "Avg",
    )

    assert len(result) == 4
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
    ]
    np.testing.assert_allclose(
        result[0]["values"],
        [0.007812, 0.015625, 0.023438],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"],
        [3.029033, 0.655647, 2.623859],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"],
        [1.748813, 0.378538, 1.514886],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[2]["values"], [1024.0])
    assert result[3]["values"] == [""]

    DsCache.clear()


def test_get_power_density_spectrum_rebins_frequency_grid():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_power_density_spectrum(
        destination,
        "",
        "",
        [],
        axis,
        16,
        1,
        0,
        "leahy",
        "Sng",
        0.004,
    )

    assert len(result) == 4
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
    ]
    np.testing.assert_allclose(
        result[0]["values"],
        [0.002488, 0.006488, 0.010488, 0.014488, 0.018488, 0.022488, 0.026488],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"],
        [1.23879, 1.218407, 0.810068, 0.662409, 1.392959, 2.921926, 1.410859],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"],
        [0.939939, 0.715023, 0.413839, 0.39774, 0.785841, 1.402336, 0.797979],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[2]["values"], [1024.0])
    assert result[3]["values"] == [""]

    DsCache.clear()


def test_get_power_density_spectrum_respects_fractional_normalization():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_power_density_spectrum(
        destination,
        "",
        "",
        [],
        axis,
        16,
        1,
        0,
        "frac",
        "Sng",
    )

    assert len(result) == 4
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
    ]
    assert len(result[0]["values"]) == 31
    assert len(result[1]["values"]) == 31
    assert len(result[1]["error_values"]) == 31
    np.testing.assert_allclose(
        result[0]["values"][:5],
        [0.000977, 0.001953, 0.00293, 0.003906, 0.004883],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:5],
        [0.087167, 3.733146, 1.274303, 0.047277, 0.61634],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"][:5],
        [0.087167, 3.733146, 1.274303, 0.047277, 0.61634],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[2]["values"], [1024.0])
    assert result[3]["values"] == [""]

    DsCache.clear()


def test_get_power_density_spectrum_applies_background_subtraction(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    bck_destination = write_decimated_event_background(
        destination,
        tmp_path / "background.evt",
    )
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_power_density_spectrum(
        destination,
        bck_destination,
        "",
        [],
        axis,
        16,
        1,
        0,
        "leahy",
        "Sng",
    )

    assert len(result) == 4
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
    ]
    assert len(result[0]["values"]) == 31
    assert len(result[1]["values"]) == 31
    assert len(result[1]["error_values"]) == 31
    np.testing.assert_allclose(
        result[0]["values"][:5],
        [0.000977, 0.001953, 0.00293, 0.003906, 0.004883],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:5],
        [0.536264, 4.430676, 0.944558, 0.61782, 0.312601],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"][:5],
        [0.536264, 4.430676, 0.944558, 0.61782, 0.312601],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[2]["values"], [1024.0])
    assert result[3]["values"] == [""]

    DsCache.clear()


def test_get_cross_spectrum_returns_frequency_lag_and_coherence_grid():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_cross_spectrum(
        destination,
        "",
        "",
        [],
        axis,
        16,
        destination,
        "",
        "",
        [],
        axis,
        16,
        1,
        0,
        "leahy",
        "Sng",
    )

    assert len(result) == 6
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    assert len(result[0]["values"]) == 31
    assert len(result[1]["values"]) == 31
    assert len(result[1]["error_values"]) == 31
    np.testing.assert_allclose(
        result[0]["values"][:5],
        [0.000977, 0.001953, 0.00293, 0.003906, 0.004883],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:5],
        [0.085039, 3.642005, 1.243192, 0.046123, 0.601292],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"][:5],
        [0.085039, 3.642005, 1.243192, 0.046123, 0.601292],
        rtol=1e-6,
    )
    assert len(result[2]["values"]) == 2
    np.testing.assert_allclose(result[2]["values"][0], [0.0] * 31)
    assert len(result[2]["values"][1]) == 0
    assert len(result[3]["values"]) == 2
    np.testing.assert_allclose(result[3]["values"][0], [1.0] * 31)
    assert len(result[3]["values"][1]) == 0
    np.testing.assert_allclose(result[4]["values"], [1024.0, 1024.0])
    assert len(result[5]["values"]) == 0

    DsCache.clear()


def test_get_cross_spectrum_uses_external_gti():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    gti_destination = FileUtils.get_destination(TEST_RESOURCES, "test_Gtis.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_cross_spectrum(
        destination,
        "",
        gti_destination,
        [],
        axis,
        16,
        destination,
        "",
        gti_destination,
        [],
        axis,
        16,
        1,
        128,
        "leahy",
        "Avg",
    )

    assert len(result) == 6
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    np.testing.assert_allclose(
        result[0]["values"],
        [0.007812, 0.015625, 0.023438],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"],
        [3.029033, 0.655647, 2.623859],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"],
        [1.748813, 0.378538, 1.514886],
        rtol=1e-6,
    )
    assert len(result[2]["values"]) == 2
    np.testing.assert_allclose(result[2]["values"][0], [0.0, 0.0, 0.0])
    np.testing.assert_allclose(result[2]["values"][1], [5.378083, 0.0, 1.877713])
    assert len(result[3]["values"]) == 2
    np.testing.assert_allclose(result[3]["values"][0], [0.705137, 2.068074, 0.685511])
    np.testing.assert_allclose(result[3]["values"][1], [0.333333, 0.333333, 0.333333])
    np.testing.assert_allclose(result[4]["values"], [1024.0, 1024.0])
    assert len(result[5]["values"]) == 0

    DsCache.clear()


def test_get_cross_spectrum_handles_filtered_second_source():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]
    filters2 = [
        {
            "table": "EVENTS",
            "column": "PHA",
            "from": 0,
            "to": 512,
        },
    ]

    result = DaveEngine.get_cross_spectrum(
        destination,
        "",
        "",
        [],
        axis,
        16,
        destination,
        "",
        "",
        filters2,
        axis,
        16,
        1,
        0,
        "leahy",
        "Sng",
    )

    assert len(result) == 6
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    assert len(result[0]["values"]) == 31
    assert len(result[1]["values"]) == 31
    assert len(result[1]["error_values"]) == 31
    np.testing.assert_allclose(
        result[0]["values"][:5],
        [0.000977, 0.001953, 0.00293, 0.003906, 0.004883],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:5],
        [
            0.325758 + 0.109441j,
            3.911903 + 2.966696j,
            -0.870593 + 0.940257j,
            0.133869 + 0.081088j,
            -0.104977 - 0.277413j,
        ],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"][:5],
        [
            0.325758 + 0.109441j,
            3.911903 + 2.966696j,
            0.870593 + 0.940257j,
            0.133869 + 0.081088j,
            0.104977 + 0.277413j,
        ],
        rtol=1e-6,
    )
    assert len(result[2]["values"]) == 2
    np.testing.assert_allclose(
        result[2]["values"][0][:5],
        [52.821987, 52.872296, 125.911121, 22.18984, -62.991559],
        rtol=1e-6,
    )
    assert len(result[2]["values"][1]) == 0
    assert len(result[3]["values"]) == 2
    np.testing.assert_allclose(result[3]["values"][0], [1.0] * 31)
    assert len(result[3]["values"][1]) == 0
    np.testing.assert_allclose(result[4]["values"], [1024.0, 1024.0])
    assert len(result[5]["values"]) == 0

    DsCache.clear()


def test_get_cross_spectrum_respects_fractional_normalization():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_cross_spectrum(
        destination,
        "",
        "",
        [],
        axis,
        16,
        destination,
        "",
        "",
        [],
        axis,
        16,
        1,
        0,
        "frac",
        "Sng",
    )

    assert len(result) == 6
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    assert len(result[0]["values"]) == 31
    assert len(result[1]["values"]) == 31
    assert len(result[1]["error_values"]) == 31
    np.testing.assert_allclose(
        result[0]["values"][:5],
        [0.000977, 0.001953, 0.00293, 0.003906, 0.004883],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:5],
        [0.087167, 3.733146, 1.274303, 0.047277, 0.61634],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"][:5],
        [0.087167, 3.733146, 1.274303, 0.047277, 0.61634],
        rtol=1e-6,
    )
    assert len(result[2]["values"]) == 2
    np.testing.assert_allclose(result[2]["values"][0], [0.0] * 31)
    assert len(result[2]["values"][1]) == 0
    assert len(result[3]["values"]) == 2
    np.testing.assert_allclose(result[3]["values"][0], [1.0] * 31)
    assert len(result[3]["values"][1]) == 0
    np.testing.assert_allclose(result[4]["values"], [1024.0, 1024.0])
    assert len(result[5]["values"]) == 0

    DsCache.clear()


def test_get_cross_spectrum_applies_background_subtraction(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    bck_destination = write_decimated_event_background(
        destination,
        tmp_path / "background.evt",
    )
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]

    result = DaveEngine.get_cross_spectrum(
        destination,
        bck_destination,
        "",
        [],
        axis,
        16,
        destination,
        bck_destination,
        "",
        [],
        axis,
        16,
        1,
        0,
        "leahy",
        "Sng",
    )

    assert len(result) == 6
    assert [sorted(item.keys()) for item in result] == [
        ["values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    assert len(result[0]["values"]) == 31
    assert len(result[1]["values"]) == 31
    assert len(result[1]["error_values"]) == 31
    np.testing.assert_allclose(
        result[0]["values"][:5],
        [0.000977, 0.001953, 0.00293, 0.003906, 0.004883],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:5],
        [0.536264, 4.430676, 0.944558, 0.61782, 0.312601],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"][:5],
        [0.536264, 4.430676, 0.944558, 0.61782, 0.312601],
        rtol=1e-6,
    )
    assert len(result[2]["values"]) == 2
    np.testing.assert_allclose(result[2]["values"][0], [0.0] * 31)
    assert len(result[2]["values"][1]) == 0
    assert len(result[3]["values"]) == 2
    np.testing.assert_allclose(result[3]["values"][0], [1.0] * 31)
    assert len(result[3]["values"][1]) == 0
    np.testing.assert_allclose(result[4]["values"], [1024.0, 1024.0])
    assert len(result[5]["values"]) == 0

    DsCache.clear()


def test_get_divided_lightcurves_from_colors_returns_source_and_ratio_grids():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]
    filters = [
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

    result = DaveEngine.get_divided_lightcurves_from_colors(
        destination,
        "",
        "",
        filters,
        axis,
        16,
    )

    assert len(result) == 5
    assert [sorted(item.keys()) for item in result] == [
        ["error_values", "values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    assert [len(item["values"]) for item in result] == [64, 64, 64, 1, 1]
    assert [len(item["error_values"]) for item in result[:2]] == [64, 64]
    np.testing.assert_allclose(
        result[0]["values"][:5],
        [1.125, 0.9375, 0.625, 0.5625, 0.75],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[0]["error_values"][:5],
        [0.297622, 0.274629, 0.230489, 0.220427, 0.249221],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:5],
        [1.2, 0.666667, 0.2, 3.0, 0.0],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"][:5],
        [1.261417, 0.754401, 0.423521, 6.965604, 0.115064],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[2]["values"][:5],
        [7.763644, 23.763644, 39.763644, 55.763644, 71.763644],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[3]["values"], [-0.236356], rtol=1e-6)
    np.testing.assert_allclose(result[4]["values"], [1024.763644], rtol=1e-6)

    DsCache.clear()


def test_get_divided_lightcurves_from_four_colors_returns_two_ratio_grids():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]
    filters = [
        {
            "source": "ColorSelector",
            "table": "EVENTS",
            "column": "Color_A",
            "replaceColumn": "PHA",
            "from": 1,
            "to": 256,
        },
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
            "column": "Color_C",
            "replaceColumn": "PHA",
            "from": 513,
            "to": 768,
        },
        {
            "source": "ColorSelector",
            "table": "EVENTS",
            "column": "Color_D",
            "replaceColumn": "PHA",
            "from": 769,
            "to": 1024,
        },
    ]

    result = DaveEngine.get_divided_lightcurves_from_colors(
        destination,
        "",
        "",
        filters,
        axis,
        16,
    )

    assert len(result) == 5
    assert [sorted(item.keys()) for item in result] == [
        ["error_values", "values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    assert [len(item["values"]) for item in result] == [64, 64, 64, 0, 0]
    assert [len(item["error_values"]) for item in result[:2]] == [64, 64]
    np.testing.assert_allclose(
        result[0]["values"][:8],
        [1.333333, 0.666667, 1.0, 0.25, 0.333333, 0.285714, 0.5, 0.25],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[0]["error_values"][:8],
        [1.857491, 1.1606, 1.964837, 0.549506, 0.773956, 0.410319, 0.527116, 0.350504],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:8],
        [0.833333, 1.5, 5.0, 0.333333, 0.0, 1.6, 0.333333, 1.75],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"][:8],
        [0.875984, 1.697401, 10.588014, 0.773956, 0.0, 1.558099, 0.773956, 1.904583],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[2]["values"][:5],
        [7.763644, 23.763644, 39.763644, 55.763644, 71.763644],
        rtol=1e-6,
    )
    assert len(result[3]["values"]) == 0
    assert len(result[4]["values"]) == 0

    DsCache.clear()


def test_get_divided_lightcurves_from_colors_applies_user_filters():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]
    filters = [
        {"table": "EVENTS", "column": "TIME", "from": 128, "to": 512},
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

    result = DaveEngine.get_divided_lightcurves_from_colors(
        destination,
        "",
        "",
        filters,
        axis,
        16,
    )

    assert len(result) == 5
    assert [sorted(item.keys()) for item in result] == [
        ["error_values", "values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    assert [len(item["values"]) for item in result] == [24, 24, 24, 1, 1]
    assert [len(item["error_values"]) for item in result[:2]] == [24, 24]
    np.testing.assert_allclose(
        result[0]["values"][:8],
        [1.125, 0.8125, 1.0625, 1.125, 0.875, 0.875, 0.8125, 1.125],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[0]["error_values"][:8],
        [0.297622, 0.258007, 0.290184, 0.297622, 0.266465, 0.266465, 0.258007, 0.297622],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:8],
        [1.0, 0.75, 0.666667, 0.333333, 0.166667, 0.166667, 1.0, 0.25],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"][:8],
        [1.108433, 1.044839, 0.754401, 0.493128, 0.343392, 0.343392, 1.516964, 0.350504],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[2]["values"][:8],
        [136.0, 152.0, 168.0, 184.0, 200.0, 216.0, 232.0, 248.0],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[3]["values"], [128.0], rtol=1e-6)
    np.testing.assert_allclose(result[4]["values"], [512.0], rtol=1e-6)

    DsCache.clear()


def test_get_divided_lightcurves_from_colors_applies_background_subtraction(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "test.evt")
    bck_destination = write_decimated_event_background(
        destination,
        tmp_path / "background.evt",
        step=4,
    )
    axis = [
        {"table": "EVENTS", "column": "TIME"},
        {"table": "EVENTS", "column": "PHA"},
    ]
    filters = [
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

    result = DaveEngine.get_divided_lightcurves_from_colors(
        destination,
        bck_destination,
        "",
        filters,
        axis,
        16,
    )

    assert len(result) == 5
    assert [sorted(item.keys()) for item in result] == [
        ["error_values", "values"],
        ["error_values", "values"],
        ["values"],
        ["values"],
        ["values"],
    ]
    assert [len(item["values"]) for item in result] == [64, 64, 64, 1, 1]
    assert [len(item["error_values"]) for item in result[:2]] == [64, 64]
    np.testing.assert_allclose(
        result[0]["values"][:8],
        [0.6875, 0.6875, 0.5625, 0.25, 0.6875, 1.0, 0.625, 1.0625],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[0]["error_values"][:8],
        [0.35774, 0.317165, 0.250345, 0.280328, 0.267692, 0.375071, 0.338456, 0.356081],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["values"][:8],
        [0.5, 0.0, 0.0, 0.5, -0.142857, -0.5, 0.6, 0.0],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[1]["error_values"][:8],
        [-3.23186, 1.795023, 0.552741, -1.29411, 0.183608, 0.912843, -1.154179, 1.196682],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[2]["values"][:5],
        [7.763644, 23.763644, 39.763644, 55.763644, 71.763644],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[3]["values"], [-0.236356], rtol=1e-6)
    np.testing.assert_allclose(result[4]["values"], [1024.763644], rtol=1e-6)

    DsCache.clear()


def test_get_joined_lightcurves_returns_matching_rate_series():
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "Test_Input_2.lc")
    axis = [
        {"table": "RATE", "column": "TIME"},
        {"table": "RATE", "column": "RATE"},
    ]

    result = DaveEngine.get_joined_lightcurves(
        destination,
        destination,
        "",
        "",
        [],
        axis,
        16,
    )

    assert len(result) == 2
    assert [sorted(item.keys()) for item in result] == [
        ["error_values", "values"],
        ["error_values", "values"],
    ]
    assert [len(item["values"]) for item in result] == [10451, 10451]
    assert [len(item["error_values"]) for item in result] == [10451, 10451]
    np.testing.assert_allclose(
        result[0]["values"][:5],
        [3830.0, 3791.0, 3681.0, 3605.0, 3815.0],
        rtol=1e-6,
    )
    np.testing.assert_allclose(
        result[0]["error_values"][:5],
        [61.886994, 61.571097, 60.671245, 60.041652, 61.765686],
        rtol=1e-6,
    )
    np.testing.assert_allclose(result[1]["values"][:5], result[0]["values"][:5])
    np.testing.assert_allclose(result[1]["error_values"][:5], result[0]["error_values"][:5])

    DsCache.clear()


def test_get_joined_lightcurves_warns_for_unequal_durations(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "Test_Input_2.lc")
    short_destination = write_truncated_lightcurve_file(
        destination,
        tmp_path / "short.lc",
        rows=512,
    )
    axis = [
        {"table": "RATE", "column": "TIME"},
        {"table": "RATE", "column": "RATE"},
    ]

    result = DaveEngine.get_joined_lightcurves(
        destination,
        short_destination,
        "",
        "",
        [],
        axis,
        16,
    )

    assert result == {"error": "@WARN@Lightcurves have different durations."}

    DsCache.clear()


def test_get_divided_lightcurve_ds_returns_empty_key_for_unequal_durations(tmp_path):
    DsCache.clear()
    destination = FileUtils.get_destination(TEST_RESOURCES, "Test_Input_2.lc")
    short_destination = write_truncated_lightcurve_file(
        destination,
        tmp_path / "short.lc",
        rows=512,
    )

    result = DaveEngine.get_divided_lightcurve_ds(
        destination,
        short_destination,
        "",
        "",
    )

    assert result == ""

    DsCache.clear()
