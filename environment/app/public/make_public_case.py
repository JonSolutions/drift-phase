from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np


def build() -> tuple[dict, dict]:
    rng = np.random.default_rng(20260919)
    reference_time_s = 1800.0
    velocities = {"P": 6.0, "S": 3.5}
    stations = [
        {"id": "STA00", "x_km": 4.0, "y_km": 5.0},
        {"id": "STA01", "x_km": 44.0, "y_km": 7.0},
        {"id": "STA02", "x_km": 8.0, "y_km": 43.0},
        {"id": "STA03", "x_km": 42.0, "y_km": 42.0},
        {"id": "STA04", "x_km": 25.0, "y_km": 2.0},
        {"id": "STA05", "x_km": 24.0, "y_km": 47.0},
    ]
    clocks = {
        "STA00": (0.0, 0.0),
        "STA01": (0.12, 42.0),
        "STA02": (-0.08, -35.0),
        "STA03": (0.16, 25.0),
        "STA04": (-0.11, 55.0),
        "STA05": (0.06, -48.0),
    }
    truth_events = [
        {"id": "E00", "x_km": 16.0, "y_km": 17.0, "depth_km": 8.0, "origin_time_s": 520.0},
        {"id": "E01", "x_km": 34.0, "y_km": 29.0, "depth_km": 10.5, "origin_time_s": 1470.0},
        {"id": "E02", "x_km": 31.0, "y_km": 11.0, "depth_km": 6.5, "origin_time_s": 1474.5},
        {"id": "E03", "x_km": 19.0, "y_km": 36.0, "depth_km": 12.0, "origin_time_s": 3030.0},
    ]
    seeds = []
    for event in truth_events:
        seeds.append({
            "id": event["id"],
            "x_km": event["x_km"] + rng.normal(0.0, 1.0),
            "y_km": event["y_km"] + rng.normal(0.0, 1.0),
            "depth_km": event["depth_km"] + rng.normal(0.0, 0.7),
            "origin_time_s": event["origin_time_s"] + rng.normal(0.0, 0.18),
        })

    picks = []
    truth_map = {}
    idx = 0
    for event in truth_events:
        for station in stations:
            for phase, velocity in (("P", 6.0), ("S", 3.5)):
                if (event["id"], station["id"], phase) in {("E01", "STA05", "S"), ("E02", "STA01", "P")}:
                    continue
                dx = event["x_km"] - station["x_km"]
                dy = event["y_km"] - station["y_km"]
                d = math.sqrt(dx * dx + dy * dy + event["depth_km"] ** 2)
                arrival = event["origin_time_s"] + d / velocity
                offset, drift = clocks[station["id"]]
                observed = arrival + offset + drift * 1e-6 * (arrival - reference_time_s) + rng.normal(0.0, 0.006)
                pid = f"P{idx:03d}"
                initial = event["id"]
                if pid in {"P005", "P021", "P029", "P034"}:
                    initial = {"E00": "E01", "E01": "E02", "E02": "E01", "E03": None}.get(event["id"], event["id"])
                picks.append({"id": pid, "station_id": station["id"], "phase": phase, "observed_time_s": observed, "sigma_s": 0.006, "initial_event_id": initial})
                truth_map[pid] = event["id"]
                idx += 1

    for station_id, phase, time_s in [("STA01", "P", 950.0), ("STA04", "S", 2190.0), ("STA02", "P", 3300.0)]:
        pid = f"P{idx:03d}"
        picks.append({"id": pid, "station_id": station_id, "phase": phase, "observed_time_s": time_s, "sigma_s": 0.006, "initial_event_id": None})
        truth_map[pid] = None
        idx += 1

    rng.shuffle(picks)
    payload = {
        "reference_time_s": reference_time_s,
        "velocities_km_s": velocities,
        "bounds": {
            "x_km": [0.0, 50.0], "y_km": [0.0, 50.0], "depth_km": [1.0, 20.0], "origin_time_s": [0.0, 3600.0],
            "offset_s": [-0.8, 0.8], "drift_ppm": [-150.0, 150.0],
        },
        "anchor_station_id": "STA00",
        "stations": stations,
        "event_seeds": seeds,
        "picks": picks,
    }
    truth = {
        "events": truth_events,
        "stations": [{"id": sid, "offset_s": value[0], "drift_ppm": value[1]} for sid, value in clocks.items()],
        "pick_to_event": truth_map,
    }
    return payload, truth


if __name__ == "__main__":
    payload, truth = build()
    here = Path(__file__).resolve().parent
    (here / "case.json").write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n")
    (here / "truth.json").write_text(json.dumps(truth, indent=2, sort_keys=True) + "\n")
