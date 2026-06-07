"""Compatibility helpers for Stingray/HENDRICS API drift."""

from types import SimpleNamespace

import numpy as np
from astropy.io import fits
from stingray.events import EventList

try:
    from hendrics.io import load_events_and_gtis as _hendrics_load_events_and_gtis
except ImportError:  # Modern HENDRICS exposes load_events instead.
    _hendrics_load_events_and_gtis = None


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
        ev_list=EventList(time=event_times, gti=gtis, pi=pi),
        additional_data=additional_data,
        t_start=t_start,
    )
