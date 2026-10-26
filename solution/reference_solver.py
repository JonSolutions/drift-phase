from __future__ import annotations

from collections import defaultdict

import numpy as np
from scipy.optimize import least_squares, linear_sum_assignment

from seisrepair.physics import predict_observed_time


def solve(payload: dict) -> dict:
    stations = payload["stations"]
    station_by_id = {s["id"]: s for s in stations}
    station_ids = [s["id"] for s in stations]
    station_index = {sid: idx for idx, sid in enumerate(station_ids)}
    seeds = payload["event_seeds"]
    picks = payload["picks"]
    event_ids = [e["id"] for e in seeds]
    event_index = {eid: idx for idx, eid in enumerate(event_ids)}
    anchor_id = payload["anchor_station_id"]
    anchor_index = station_index[anchor_id]

    non_anchor = [idx for idx in range(len(stations)) if idx != anchor_index]
    clock_slot = {idx: pos for pos, idx in enumerate(non_anchor)}

    values = []
    for seed in seeds:
        values.extend([
            float(seed["x_km"]),
            float(seed["y_km"]),
            float(seed["depth_km"]),
            float(seed["origin_time_s"]),
        ])
    for _ in non_anchor:
        values.extend([0.0, 0.0])
    theta = np.asarray(values, dtype=float)

    def unpack(vector: np.ndarray):
        events = []
        for idx, seed in enumerate(seeds):
            base = 4 * idx
            events.append({
                "id": seed["id"],
                "x_km": float(vector[base]),
                "y_km": float(vector[base + 1]),
                "depth_km": float(vector[base + 2]),
                "origin_time_s": float(vector[base + 3]),
            })
        offsets = np.zeros(len(stations), dtype=float)
        drifts = np.zeros(len(stations), dtype=float)
        base = 4 * len(seeds)
        for idx in non_anchor:
            slot = clock_slot[idx]
            offsets[idx] = vector[base + 2 * slot]
            drifts[idx] = vector[base + 2 * slot + 1]
        return events, offsets, drifts

    lower = []
    upper = []
    bounds = payload["bounds"]
    for _ in seeds:
        lower.extend([bounds["x_km"][0], bounds["y_km"][0], bounds["depth_km"][0], bounds["origin_time_s"][0]])
        upper.extend([bounds["x_km"][1], bounds["y_km"][1], bounds["depth_km"][1], bounds["origin_time_s"][1]])
    for _ in non_anchor:
        lower.extend([bounds["offset_s"][0], bounds["drift_ppm"][0]])
        upper.extend([bounds["offset_s"][1], bounds["drift_ppm"][1]])
    lower = np.asarray(lower, dtype=float)
    upper = np.asarray(upper, dtype=float)

    groups = defaultdict(list)
    for pick in picks:
        groups[(pick["station_id"], pick["phase"])].append(pick)

    assignment = None
    gate_s = 0.95
    label_bonus = 0.06

    for _iteration in range(14):
        events, offsets, drifts = unpack(theta)
        new_assignment = {p["id"]: None for p in picks}

        for (station_id, phase), channel_picks in groups.items():
            station_i = station_index[station_id]
            station = station_by_id[station_id]
            rows = len(channel_picks)
            cols = len(events) + rows
            clutter_cost = (gate_s / 0.05) ** 2
            cost = np.full((rows, cols), clutter_cost, dtype=float)

            for row, pick in enumerate(channel_picks):
                for col, event in enumerate(events):
                    predicted = predict_observed_time(
                        event,
                        station,
                        phase,
                        payload["velocities_km_s"],
                        payload["reference_time_s"],
                        offsets[station_i],
                        drifts[station_i],
                    )
                    residual = float(pick["observed_time_s"]) - predicted
                    value = (residual / 0.05) ** 2
                    if pick.get("initial_event_id") == event["id"]:
                        value -= label_bonus
                    cost[row, col] = value

            row_ind, col_ind = linear_sum_assignment(cost)
            for row, col in zip(row_ind, col_ind):
                if col >= len(events):
                    continue
                event = events[col]
                pick = channel_picks[row]
                predicted = predict_observed_time(
                    event,
                    station,
                    phase,
                    payload["velocities_km_s"],
                    payload["reference_time_s"],
                    offsets[station_i],
                    drifts[station_i],
                )
                if abs(float(pick["observed_time_s"]) - predicted) <= gate_s:
                    new_assignment[pick["id"]] = event["id"]

        fitted_picks = [p for p in picks if new_assignment[p["id"]] is not None]

        def residuals(vector: np.ndarray) -> np.ndarray:
            events_now, offsets_now, drifts_now = unpack(vector)
            residual = []
            for pick in fitted_picks:
                eid = new_assignment[pick["id"]]
                eidx = event_index[eid]
                sidx = station_index[pick["station_id"]]
                predicted = predict_observed_time(
                    events_now[eidx],
                    station_by_id[pick["station_id"]],
                    pick["phase"],
                    payload["velocities_km_s"],
                    payload["reference_time_s"],
                    offsets_now[sidx],
                    drifts_now[sidx],
                )
                scale = max(float(pick["sigma_s"]), 0.012)
                residual.append((float(pick["observed_time_s"]) - predicted) / scale)

            # Weak regularization keeps early bad assignments from moving the state outside
            # the basin implied by the provided event seeds. It does not determine the answer.
            for idx, seed in enumerate(seeds):
                event = events_now[idx]
                residual.extend([
                    (event["x_km"] - float(seed["x_km"])) / 8.0,
                    (event["y_km"] - float(seed["y_km"])) / 8.0,
                    (event["depth_km"] - float(seed["depth_km"])) / 8.0,
                    (event["origin_time_s"] - float(seed["origin_time_s"])) / 2.0,
                ])
            for idx in non_anchor:
                residual.extend([offsets_now[idx] / 1.0, drifts_now[idx] / 220.0])
            return np.asarray(residual, dtype=float)

        fitted = least_squares(
            residuals,
            theta,
            bounds=(lower, upper),
            loss="soft_l1",
            f_scale=2.0,
            max_nfev=400,
        )
        delta = float(np.max(np.abs(fitted.x - theta)))
        theta = fitted.x

        stable = assignment == new_assignment
        assignment = new_assignment
        gate_s = max(0.11, gate_s * 0.58)
        label_bonus *= 0.4
        if stable and delta < 1e-6:
            break

    events, offsets, drifts = unpack(theta)
    picks_by_event = {eid: [] for eid in event_ids}
    clutter = []
    for pick in picks:
        eid = assignment[pick["id"]]
        if eid is None:
            clutter.append(pick["id"])
        else:
            picks_by_event[eid].append(pick["id"])

    event_output = []
    for event in events:
        event_output.append({
            **event,
            "pick_ids": sorted(picks_by_event[event["id"]]),
        })

    station_output = []
    for idx, station in enumerate(stations):
        station_output.append({
            "id": station["id"],
            "offset_s": float(offsets[idx]),
            "drift_ppm": float(drifts[idx]),
        })

    return {
        "events": event_output,
        "stations": station_output,
        "clutter_pick_ids": sorted(clutter),
    }
