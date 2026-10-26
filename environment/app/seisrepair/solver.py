"""Starter implementation.

This baseline is intentionally plausible but incomplete. It trusts provisional
labels, fits each event independently, and assumes station clocks are exact.
"""

from __future__ import annotations

from collections import defaultdict

import numpy as np
from scipy.optimize import least_squares

from .physics import true_arrival_time


def _fit_event(seed: dict, picks: list[dict], stations: dict, velocities: dict, bounds: dict) -> dict:
    if len(picks) < 4:
        return dict(seed)

    x0 = np.array([
        float(seed["x_km"]),
        float(seed["y_km"]),
        float(seed["depth_km"]),
        float(seed["origin_time_s"]),
    ])

    lo = [bounds["x_km"][0], bounds["y_km"][0], bounds["depth_km"][0], bounds["origin_time_s"][0]]
    hi = [bounds["x_km"][1], bounds["y_km"][1], bounds["depth_km"][1], bounds["origin_time_s"][1]]

    def residuals(x: np.ndarray) -> np.ndarray:
        event = {
            "x_km": x[0],
            "y_km": x[1],
            "depth_km": x[2],
            "origin_time_s": x[3],
        }
        values = []
        for pick in picks:
            predicted = true_arrival_time(event, stations[pick["station_id"]], pick["phase"], velocities)
            values.append((float(pick["observed_time_s"]) - predicted) / max(float(pick["sigma_s"]), 0.01))
        return np.asarray(values)

    result = least_squares(residuals, x0, bounds=(lo, hi), loss="soft_l1", max_nfev=120)
    return {
        "id": seed["id"],
        "x_km": float(result.x[0]),
        "y_km": float(result.x[1]),
        "depth_km": float(result.x[2]),
        "origin_time_s": float(result.x[3]),
    }


def solve(payload: dict) -> dict:
    stations = {s["id"]: s for s in payload["stations"]}
    groups: dict[str, list[dict]] = defaultdict(list)
    clutter: list[str] = []

    for pick in payload["picks"]:
        initial = pick.get("initial_event_id")
        if initial is None:
            clutter.append(pick["id"])
        else:
            groups[initial].append(pick)

    events = []
    for seed in payload["event_seeds"]:
        fitted = _fit_event(seed, groups.get(seed["id"], []), stations, payload["velocities_km_s"], payload["bounds"])
        fitted["pick_ids"] = sorted(p["id"] for p in groups.get(seed["id"], []))
        events.append(fitted)

    station_output = []
    for station in payload["stations"]:
        station_output.append({"id": station["id"], "offset_s": 0.0, "drift_ppm": 0.0})

    return {
        "events": events,
        "stations": station_output,
        "clutter_pick_ids": sorted(clutter),
    }
