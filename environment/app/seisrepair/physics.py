from __future__ import annotations

from math import sqrt


def true_arrival_time(event: dict, station: dict, phase: str, velocities: dict) -> float:
    velocity = float(velocities[phase])
    dx = float(event["x_km"]) - float(station["x_km"])
    dy = float(event["y_km"]) - float(station["y_km"])
    depth = float(event["depth_km"])
    distance = sqrt(dx * dx + dy * dy + depth * depth)
    return float(event["origin_time_s"]) + distance / velocity


def observed_time_from_clock(
    true_arrival_s: float,
    offset_s: float,
    drift_ppm: float,
    reference_time_s: float,
) -> float:
    return (
        true_arrival_s
        + float(offset_s)
        + float(drift_ppm) * 1e-6 * (true_arrival_s - float(reference_time_s))
    )


def predict_observed_time(
    event: dict,
    station: dict,
    phase: str,
    velocities: dict,
    reference_time_s: float,
    offset_s: float,
    drift_ppm: float,
) -> float:
    arrival = true_arrival_time(event, station, phase, velocities)
    return observed_time_from_clock(arrival, offset_s, drift_ppm, reference_time_s)
