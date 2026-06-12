"""Compatibility helpers for Stingray/HENDRICS API drift."""

from types import SimpleNamespace

import numpy as np
from astropy.io import fits
from astropy.stats import poisson_conf_interval as _poisson_conf_interval
from stingray import AveragedPowerspectrum as _AveragedPowerspectrum
from stingray import AveragedCrossspectrum as _AveragedCrossspectrum
from stingray import Covariancespectrum as _Covariancespectrum
from stingray import Crossspectrum as _Crossspectrum
from stingray import DynamicalPowerspectrum as _DynamicalPowerspectrum
from stingray import Powerspectrum as _Powerspectrum
from stingray.events import EventList as _EventList
from stingray.gti import cross_two_gtis as _cross_two_gtis
from stingray.gti import join_gtis as _join_gtis
from stingray.modeling import PSDLogLikelihood as _PSDLogLikelihood
from stingray.modeling import PSDParEst as _PSDParEst
from stingray.modeling import PSDPosterior as _PSDPosterior
from stingray.modeling import ParameterEstimation as _ParameterEstimation
from stingray.varenergyspectrum import LagEnergySpectrum as _LagEnergySpectrum
from stingray.utils import excess_variance as _excess_variance
from stingray.simulator import simulator as _simulator
from stingray.pulse.search import (
    epoch_folding_search as _epoch_folding_search,
    phaseogram as _phaseogram,
    search_best_peaks as _search_best_peaks,
    z_n_search as _z_n_search,
)

try:
    from astropy.timeseries import LombScargle as _LombScargle
except ImportError:  # pragma: no cover - legacy Astropy fallback
    from astropy.stats import LombScargle as _LombScargle

try:
    from stingray import Lightcurve as _Lightcurve
except ImportError:  # pragma: no cover - legacy package layout fallback
    from stingray.lightcurve import Lightcurve as _Lightcurve

try:
    from stingray.gti import get_total_gti_length as _get_gti_length
except ImportError:  # pragma: no cover - legacy Stingray fallback
    from stingray.gti import gti_len as _get_gti_length

try:
    from stingray.stats import z2_n_detection_level as _z2_n_detection_level
except ImportError:  # pragma: no cover - legacy Stingray fallback
    from stingray.pulse.pulsar import z2_n_detection_level as _z2_n_detection_level

try:
    from hendrics.io import load_events_and_gtis as _hendrics_load_events_and_gtis
except ImportError:  # Modern HENDRICS exposes load_events instead.
    _hendrics_load_events_and_gtis = None
from hendrics.io import get_file_type as _get_intermediate_file_type
from hendrics.io import HEN_FILE_EXTENSION as _HEN_FILE_EXTENSION
from hendrics.io import load_data as _load_intermediate_data
from hendrics.io import save_events as _save_events
from hendrics.io import save_lcurve as _save_lcurve
from hendrics.io import save_pds as _save_pds
from hendrics.fspec import main as _run_hendrics_fspec
from hendrics.lcurve import lcurve_from_fits as _lcurve_from_fits
from hendrics.lcurve import main as _run_hendrics_lcurve


def make_event_list(time, gti=None, pi=None, energy=None):
    """Create a Stingray EventList behind DAVE's adapter boundary."""
    kwargs = {"time": time, "pi": pi}
    if gti is not None:
        kwargs["gti"] = gti
    if energy is not None:
        kwargs["energy"] = energy
    return _EventList(**kwargs)


def make_lightcurve(time, counts, err=None, input_counts=True, gti=None, mjdref=0):
    """Create a Stingray Lightcurve behind DAVE's adapter boundary."""
    kwargs = {
        "time": time,
        "counts": counts,
        "err": err,
        "input_counts": input_counts,
        "mjdref": mjdref,
    }
    if gti is not None:
        kwargs["gti"] = gti
    return _Lightcurve(**kwargs)


def is_event_list(value):
    """Return whether a value is a Stingray EventList."""
    return isinstance(value, _EventList)


def is_lightcurve(value):
    """Return whether a value is a Stingray Lightcurve."""
    return isinstance(value, _Lightcurve)


def is_cross_spectrum(value):
    """Return whether a value is a Stingray Crossspectrum."""
    return isinstance(value, _Crossspectrum)


def save_intermediate_object(stingray_object, filename):
    """Save a supported Stingray object through the selected HENDRICS API."""
    if is_lightcurve(stingray_object):
        _save_lcurve(stingray_object, filename)
        return True
    if is_event_list(stingray_object):
        _save_events(stingray_object, filename)
        return True
    if is_cross_spectrum(stingray_object):
        _save_pds(stingray_object, filename)
        return True
    return False


def load_intermediate_object(filename):
    """Load an intermediate Stingray object through the selected HENDRICS API."""
    try:
        _ftype, contents = _get_intermediate_file_type(filename)
        return contents
    except Exception:
        return _load_intermediate_data(filename)


def load_lightcurve_from_fits(destination, gtistring, timecolumn, ratecolumn,
                              ratehdu, fracexp_limit):
    """Load a FITS lightcurve through HENDRICS behind the adapter boundary."""
    outfile = _lcurve_from_fits(
        destination,
        gtistring=gtistring,
        timecolumn=timecolumn,
        ratecolumn=ratecolumn,
        ratehdu=ratehdu,
        fracexp_limit=fracexp_limit,
    )[0]
    return _load_intermediate_data(outfile)


def get_intermediate_file_extension():
    """Return the HENDRICS intermediate-file extension used by DAVE."""
    return _HEN_FILE_EXTENSION


def run_lightcurve_bulk_analysis(args):
    """Run the HENDRICS lightcurve CLI entrypoint behind the adapter boundary."""
    return _run_hendrics_lcurve(args)


def run_frequency_spectrum_bulk_analysis(args):
    """Run the HENDRICS frequency-spectrum CLI entrypoint behind the adapter boundary."""
    return _run_hendrics_fspec(args)


def get_header_maps(raw_header):
    """Convert a Stingray/Astropy header value into DAVE header maps."""
    if raw_header is None:
        astropy_header = fits.Header()
    elif isinstance(raw_header, fits.Header):
        astropy_header = raw_header
    elif isinstance(raw_header, (bytes, str)):
        astropy_header = fits.Header.fromstring(raw_header)
    elif isinstance(raw_header, dict):
        return (
            dict((key, str(value)) for key, value in raw_header.items()),
            dict((key, "") for key in raw_header),
        )
    else:
        astropy_header = fits.Header(raw_header)

    header = dict()
    header_comments = dict()
    for header_column in astropy_header:
        header[header_column] = str(astropy_header[header_column])
        header_comments[header_column] = str(astropy_header.comments[header_column])

    return header, header_comments


def join_gti_intervals(gti_0, gti_1):
    """Join two GTI arrays using the selected Stingray implementation."""
    return _join_gtis(gti_0, gti_1)


def cross_gti_intervals(gti_0, gti_1):
    """Intersect two GTI arrays using the selected Stingray implementation."""
    return _cross_two_gtis(gti_0, gti_1)


def get_gti_length(gti):
    """Return exposure length for a GTI array using the Stingray API."""
    return _get_gti_length(gti)


def calculate_lomb_scargle_periodogram(time, values, minimum_frequency,
                                       maximum_frequency, nyquist_factor,
                                       normalization, samples_per_peak):
    """Calculate a Lomb-Scargle periodogram behind the compatibility boundary."""
    return _LombScargle(time, values).autopower(
        minimum_frequency=minimum_frequency,
        maximum_frequency=maximum_frequency,
        nyquist_factor=nyquist_factor,
        normalization=normalization,
        samples_per_peak=samples_per_peak,
    )


def calculate_z2_detection_level(n, epsilon, ntrial):
    """Return the Z^2_n detection level using the selected Stingray API."""
    return _z2_n_detection_level(n=n, epsilon=epsilon, ntrial=ntrial)


def calculate_poisson_confidence_interval(values, interval, sigma):
    """Return Poisson confidence bounds using Astropy's statistics API."""
    return _poisson_conf_interval(values, interval=interval, sigma=sigma)


def calculate_excess_variance(lightcurve, normalization):
    """Return excess variance metrics using the selected Stingray API."""
    return _excess_variance(lightcurve, normalization=normalization)


def calculate_z_n_search(times, frequencies, nbin, nharm, segment_size, weights):
    """Run Stingray's Z^2_n pulse search behind the adapter boundary."""
    return _z_n_search(
        times,
        frequencies,
        nbin=nbin,
        nharm=nharm,
        segment_size=segment_size,
        weights=weights,
    )


def calculate_epoch_folding_search(times, frequencies, nbin, segment_size, weights):
    """Run Stingray's epoch folding search behind the adapter boundary."""
    return _epoch_folding_search(
        times,
        frequencies,
        nbin=nbin,
        segment_size=segment_size,
        weights=weights,
    )


def find_best_pulse_peaks(frequencies, statistics, threshold):
    """Return candidate pulse peaks above the selected detection threshold."""
    return _search_best_peaks(frequencies, statistics, threshold)


def calculate_phaseogram(times, frequency, nph, nt, fdot, fddot, pepoch, weights):
    """Run Stingray's phaseogram helper behind the adapter boundary."""
    return _phaseogram(
        times,
        frequency,
        nph=nph,
        nt=nt,
        fdot=fdot,
        fddot=fddot,
        plot=False,
        pepoch=pepoch,
        weights=weights,
    )


def make_cross_spectrum(lightcurve_0, lightcurve_1, norm, gti):
    """Create a single cross spectrum behind DAVE's adapter boundary."""
    return _Crossspectrum(data1=lightcurve_0, data2=lightcurve_1, norm=norm, gti=gti)


def make_averaged_cross_spectrum(lightcurve_0, lightcurve_1, segment_size, norm, gti):
    """Create an averaged cross spectrum behind DAVE's adapter boundary."""
    return _AveragedCrossspectrum(
        data1=lightcurve_0,
        data2=lightcurve_1,
        segment_size=segment_size,
        norm=norm,
        gti=gti,
    )


def make_dynamical_power_spectrum(lightcurve, segment_size, norm, gti):
    """Create a dynamical power spectrum behind DAVE's adapter boundary."""
    return _DynamicalPowerspectrum(
        lightcurve,
        segment_size=segment_size,
        norm=norm,
        gti=gti,
    )


def make_power_spectrum(lightcurve=None, norm="frac", gti=None):
    """Create a single power spectrum behind DAVE's adapter boundary."""
    if lightcurve is None:
        return _Powerspectrum()
    return _Powerspectrum(data=lightcurve, norm=norm, gti=gti)


def make_averaged_power_spectrum(lightcurve, segment_size, norm, gti):
    """Create an averaged power spectrum behind DAVE's adapter boundary."""
    return _AveragedPowerspectrum(
        data=lightcurve,
        segment_size=segment_size,
        norm=norm,
        gti=gti,
    )


def simulate_lightcurve_from_model(model, n_bins, dt, mean, rms, red_noise,
                                   random_state):
    """Simulate a lightcurve from a model behind DAVE's adapter boundary."""
    the_simulator = _simulator.Simulator(
        N=n_bins,
        dt=dt,
        mean=mean,
        rms=rms,
        red_noise=red_noise,
        random_state=random_state,
    )
    if random_state is None or not isinstance(random_state, (int, np.integer)):
        return the_simulator.simulate(model)

    state = np.random.get_state()
    try:
        # Current Stingray Timmer-Koenig simulation uses global np.random
        # internally, so preserve and restore global state around seeded calls.
        np.random.seed(int(random_state))
        return the_simulator.simulate(model)
    finally:
        np.random.set_state(state)


def make_psd_posterior(frequency, power, model, priors, m):
    """Create a PSD posterior object behind DAVE's adapter boundary."""
    return _PSDPosterior(frequency, power, model, priors=priors, m=m)


def make_psd_log_likelihood(frequency, power, model, m):
    """Create a PSD log-likelihood object behind DAVE's adapter boundary."""
    return _PSDLogLikelihood(frequency, power, model, m=m)


def make_psd_parameter_estimator(power_spectrum, fitmethod, max_post):
    """Create a PSD parameter estimator behind DAVE's adapter boundary."""
    return _PSDParEst(power_spectrum, fitmethod=fitmethod, max_post=max_post)


def fit_psd_log_likelihood(frequency, power, model, parameters, neg=True):
    """Fit a PSD log-likelihood using the selected Stingray modeling API."""
    likelihood = _PSDLogLikelihood(frequency, power, model)
    estimator = _ParameterEstimation()
    return estimator.fit(likelihood, parameters, neg=neg)


def make_covariance_spectrum(events, dt, band_interest, ref_band_interest, std):
    """Create a covariance spectrum behind DAVE's adapter boundary."""
    return _Covariancespectrum(
        events,
        dt,
        band_interest=band_interest,
        ref_band_interest=ref_band_interest,
        std=std,
    )


def make_lag_energy_spectrum(events, frequency_interval, energy_spec, ref_band,
                             bin_time, segment_size):
    """Create a lag-energy spectrum behind DAVE's adapter boundary."""
    return _LagEnergySpectrum(
        events,
        frequency_interval,
        energy_spec,
        ref_band,
        bin_time=bin_time,
        segment_size=segment_size,
    )


def get_gti_from_extension(hdulist, gtistring):
    """Return GTI start/stop pairs from the first supported GTI extension."""
    if not gtistring:
        return np.empty((0, 2), dtype=float)

    supported_hdus = [name.strip().upper() for name in gtistring.split(",") if name.strip()]
    hdu_names = {hdu.name.upper(): hdu.name for hdu in hdulist}

    for hdu_name in supported_hdus:
        if hdu_name not in hdu_names:
            continue

        data = hdulist[hdu_names[hdu_name]].data
        if data is None or "START" not in data.names or "STOP" not in data.names:
            continue

        return np.column_stack(
            (
                np.array(data["START"], dtype=float, copy=True),
                np.array(data["STOP"], dtype=float, copy=True),
            )
        )

    return np.empty((0, 2), dtype=float)


def load_events_and_gtis(destination, additional_columns=None, gtistring="GTI",
                         hduname="EVENTS", column="TIME"):
    """Load event data using the legacy DAVE/HENDRICS return shape."""
    if _hendrics_load_events_and_gtis is not None:
        return _hendrics_load_events_and_gtis(
            destination,
            additional_columns=additional_columns,
            gtistring=gtistring,
            hduname=hduname,
            column=column,
        )

    additional_columns = additional_columns or []

    with fits.open(destination, memmap=True) as hdulist:
        events_hdu = hdulist[hduname]
        events_data = events_hdu.data
        event_times = np.array(events_data[column], dtype=float, copy=True)
        gtis = get_gti_from_extension(hdulist, gtistring)

        if gtis.size == 0 and len(event_times) > 0:
            gtis = np.array([[np.nanmin(event_times), np.nanmax(event_times)]], dtype=float)

        additional_data = {}
        for col in additional_columns:
            if col in events_data.names:
                additional_data[col] = np.array(events_data[col], copy=True)

        pi = None
        for pi_column in ("PI", "PHA"):
            if pi_column in events_data.names:
                pi = np.array(events_data[pi_column], copy=True)
                break

        t_start = events_hdu.header.get("TSTART")
        if t_start is None:
            if len(event_times) > 0:
                t_start = float(np.nanmin(event_times))
            elif gtis.size > 0:
                t_start = float(gtis[0, 0])
            else:
                t_start = 0.0

    return SimpleNamespace(
        ev_list=make_event_list(time=event_times, gti=gtis, pi=pi),
        additional_data=additional_data,
        t_start=t_start,
    )
