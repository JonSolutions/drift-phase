from __future__ import annotations

import json
from pathlib import Path

from seisrepair.schema import validate_output
from seisrepair.solver import solve


HERE = Path(__file__).resolve().parent
source = json.loads((HERE / "case.json").read_text())
truth = json.loads((HERE / "truth.json").read_text())
result = solve(source)
validate_output(result, source)

by_event = {e["id"]: e for e in result["events"]}
by_station = {s["id"]: s for s in result["stations"]}

max_xy = max(
    max(abs(by_event[t["id"]]["x_km"] - t["x_km"]), abs(by_event[t["id"]]["y_km"] - t["y_km"]))
    for t in truth["events"]
)
max_depth = max(abs(by_event[t["id"]]["depth_km"] - t["depth_km"]) for t in truth["events"])
max_time = max(abs(by_event[t["id"]]["origin_time_s"] - t["origin_time_s"]) for t in truth["events"])
max_offset = max(abs(by_station[t["id"]]["offset_s"] - t["offset_s"]) for t in truth["stations"])
max_drift = max(abs(by_station[t["id"]]["drift_ppm"] - t["drift_ppm"]) for t in truth["stations"])

predicted = {}
for event in result["events"]:
    for pid in event["pick_ids"]:
        predicted[pid] = event["id"]
for pid in result["clutter_pick_ids"]:
    predicted[pid] = None
assignment_accuracy = sum(predicted[pid] == eid for pid, eid in truth["pick_to_event"].items()) / len(truth["pick_to_event"])

print(json.dumps({
    "max_xy_km": max_xy,
    "max_depth_km": max_depth,
    "max_origin_time_s": max_time,
    "max_offset_s": max_offset,
    "max_drift_ppm": max_drift,
    "assignment_accuracy": assignment_accuracy,
}, indent=2, sort_keys=True))

assert max_xy <= 0.30
assert max_depth <= 1.20
assert max_time <= 0.070
assert max_offset <= 0.090
assert max_drift <= 30.0
assert assignment_accuracy >= 0.960
