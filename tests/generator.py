from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class CaseSpec:
    seed: int
    events: int = 7
    stations: int = 11
    span_s: float = 7200.0
    clutter_fraction: float = 0.10
    near_clutter_fraction: float = 0.06
    wrong_label_fraction: float = 0.12
    dropout_fraction: float = 0.12
    pick_sigma_s: float = 0.008
    offset_max_s: float = 0.20
    drift_max_ppm: float = 60.0
    seed_xy_sigma_km: float = 1.5
    seed_depth_sigma_km: float = 1.2
    seed_time_sigma_s: float = 0.30
    close_pair_min_s: float = 3.5
    close_pair_max_s: float = 6.5


def generate_case(spec: CaseSpec) -> tuple[dict, dict]:
    rng = np.random.default_rng(spec.seed)
    reference_time_s = spec.span_s / 2.0
    velocities = {"P": 6.0, "S": 3.5}

    stations = []
    truth_stations = {}
    for idx in range(spec.stations):
        if idx == 0:
            x_km, y_km = 5.0, 5.0
            offset_s, drift_ppm = 0.0, 0.0
        else:
            x_km, y_km = rng.uniform(0.0, 50.0, 2)
            offset_s = float(rng.uniform(-spec.offset_max_s, spec.offset_max_s))
            drift_ppm = float(rng.uniform(-spec.drift_max_ppm, spec.drift_max_ppm))
        sid = f"STA{idx:02d}"
        stations.append({"id": sid, "x_km": float(x_km), "y_km": float(y_km)})
        truth_stations[sid] = {"offset_s": offset_s, "drift_ppm": drift_ppm}

    base_count = max(spec.events - 2, 1)
    base_times = np.sort(rng.uniform(300.0, spec.span_s - 300.0, base_count))
    extras = []
    if spec.events >= 2:
        extras.append(float(base_times[min(1, len(base_times) - 1)] + rng.uniform(spec.close_pair_min_s, spec.close_pair_max_s)))
    if spec.events >= 3:
        extras.append(float(base_times[max(0, len(base_times) - 2)] + rng.uniform(spec.close_pair_min_s + 0.5, spec.close_pair_max_s + 1.0)))
    times = np.sort(np.concatenate([base_times, np.asarray(extras)]))[: spec.events]

    truth_events = {}
    events = []
    for idx, origin_time_s in enumerate(times):
        x_km, y_km = rng.uniform(7.0, 43.0, 2)
        depth_km = float(rng.uniform(3.0, 14.0))
        eid = f"E{idx:02d}"
        event = {
            "id": eid,
            "x_km": float(x_km),
            "y_km": float(y_km),
            "depth_km": depth_km,
            "origin_time_s": float(origin_time_s),
        }
        events.append(event)
        truth_events[eid] = event

    picks_internal = []
    pick_index = 0
    for event in events:
        for station in stations:
            st_truth = truth_stations[station["id"]]
            for phase, velocity in (("P", velocities["P"]), ("S", velocities["S"])):
                if rng.random() < spec.dropout_fraction:
                    continue
                dx = event["x_km"] - station["x_km"]
                dy = event["y_km"] - station["y_km"]
                distance = math.sqrt(dx * dx + dy * dy + event["depth_km"] ** 2)
                true_arrival = event["origin_time_s"] + distance / velocity
                observed = (
                    true_arrival
                    + st_truth["offset_s"]
                    + st_truth["drift_ppm"] * 1e-6 * (true_arrival - reference_time_s)
                    + rng.normal(0.0, spec.pick_sigma_s)
                )
                pid = f"P{pick_index:04d}"
                picks_internal.append({
                    "id": pid,
                    "station_id": station["id"],
                    "phase": phase,
                    "observed_time_s": float(observed),
                    "sigma_s": float(spec.pick_sigma_s),
                    "true_event_id": event["id"],
                })
                pick_index += 1

    clutter_count = int(round(spec.clutter_fraction * len(picks_internal)))
    for _ in range(clutter_count):
        station = stations[int(rng.integers(0, len(stations)))]
        phase = "P" if rng.random() < 0.5 else "S"
        pid = f"P{pick_index:04d}"
        picks_internal.append({
            "id": pid,
            "station_id": station["id"],
            "phase": phase,
            "observed_time_s": float(rng.uniform(100.0, spec.span_s + 50.0)),
            "sigma_s": float(spec.pick_sigma_s),
            "true_event_id": None,
        })
        pick_index += 1

    # Near-arrival clutter is a realistic hard case for automatic pickers. These
    # decoys sit close enough to a valid event prediction to fool independent
    # nearest-event attachment, but the true pick is systematically closer.
    true_snapshot = [p for p in picks_internal if p["true_event_id"] is not None]
    near_count = int(round(spec.near_clutter_fraction * len(true_snapshot)))
    if true_snapshot:
        chosen = rng.choice(len(true_snapshot), size=min(near_count, len(true_snapshot)), replace=False)
        for pick_pos in np.atleast_1d(chosen):
            base_pick = true_snapshot[int(pick_pos)]
            signed = -1.0 if rng.random() < 0.5 else 1.0
            delta = signed * float(rng.uniform(0.060, 0.090))
            pid = f"P{pick_index:04d}"
            picks_internal.append({
                "id": pid,
                "station_id": base_pick["station_id"],
                "phase": base_pick["phase"],
                "observed_time_s": float(base_pick["observed_time_s"] + delta),
                "sigma_s": float(spec.pick_sigma_s),
                "true_event_id": None,
                "decoy_of_event_id": base_pick["true_event_id"],
            })
            pick_index += 1

    event_ids = [event["id"] for event in events]
    for pick in picks_internal:
        truth_id = pick["true_event_id"]
        if truth_id is None:
            decoy_eid = pick.get("decoy_of_event_id")
            if decoy_eid is not None and rng.random() < 0.65:
                initial = decoy_eid
            else:
                candidates = [None] * 9 + event_ids
                initial = candidates[int(rng.integers(0, len(candidates)))]
        elif rng.random() < spec.wrong_label_fraction:
            candidates = [None] + [eid for eid in event_ids if eid != truth_id]
            initial = candidates[int(rng.integers(0, len(candidates)))]
        else:
            initial = truth_id
        pick["initial_event_id"] = initial

    event_seeds = []
    for event in events:
        event_seeds.append({
            "id": event["id"],
            "x_km": float(event["x_km"] + rng.normal(0.0, spec.seed_xy_sigma_km)),
            "y_km": float(event["y_km"] + rng.normal(0.0, spec.seed_xy_sigma_km)),
            "depth_km": float(np.clip(event["depth_km"] + rng.normal(0.0, spec.seed_depth_sigma_km), 1.0, 18.0)),
            "origin_time_s": float(event["origin_time_s"] + rng.normal(0.0, spec.seed_time_sigma_s)),
        })

    rng.shuffle(picks_internal)
    public_picks = [
        {
            "id": p["id"],
            "station_id": p["station_id"],
            "phase": p["phase"],
            "observed_time_s": p["observed_time_s"],
            "sigma_s": p["sigma_s"],
            "initial_event_id": p["initial_event_id"],
        }
        for p in picks_internal
    ]

    payload = {
        "reference_time_s": reference_time_s,
        "velocities_km_s": velocities,
        "bounds": {
            "x_km": [0.0, 50.0],
            "y_km": [0.0, 50.0],
            "depth_km": [1.0, 20.0],
            "origin_time_s": [0.0, spec.span_s],
            "offset_s": [-0.8, 0.8],
            "drift_ppm": [-150.0, 150.0],
        },
        "anchor_station_id": "STA00",
        "stations": stations,
        "event_seeds": event_seeds,
        "picks": public_picks,
    }
    truth = {
        "events": truth_events,
        "stations": truth_stations,
        "pick_to_event": {p["id"]: p["true_event_id"] for p in picks_internal},
    }
    return payload, truth
