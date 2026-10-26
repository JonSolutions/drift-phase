from __future__ import annotations

from collections import defaultdict


def evaluate(result: dict, truth: dict) -> dict:
    by_event = {e["id"]: e for e in result["events"]}
    by_station = {s["id"]: s for s in result["stations"]}

    max_xy = 0.0
    max_depth = 0.0
    max_time = 0.0
    for eid, target in truth["events"].items():
        got = by_event[eid]
        max_xy = max(max_xy, abs(float(got["x_km"]) - target["x_km"]), abs(float(got["y_km"]) - target["y_km"]))
        max_depth = max(max_depth, abs(float(got["depth_km"]) - target["depth_km"]))
        max_time = max(max_time, abs(float(got["origin_time_s"]) - target["origin_time_s"]))

    max_offset = 0.0
    max_drift = 0.0
    for sid, target in truth["stations"].items():
        got = by_station[sid]
        max_offset = max(max_offset, abs(float(got["offset_s"]) - target["offset_s"]))
        max_drift = max(max_drift, abs(float(got["drift_ppm"]) - target["drift_ppm"]))

    predicted = {}
    for event in result["events"]:
        for pid in event["pick_ids"]:
            predicted[pid] = event["id"]
    for pid in result["clutter_pick_ids"]:
        predicted[pid] = None

    total = len(truth["pick_to_event"])
    correct = sum(predicted.get(pid) == eid for pid, eid in truth["pick_to_event"].items())
    accuracy = correct / total if total else 1.0

    true_event_picks = {pid for pid, eid in truth["pick_to_event"].items() if eid is not None}
    predicted_event_picks = {pid for pid, eid in predicted.items() if eid is not None}
    correct_event_picks = {pid for pid in true_event_picks if predicted.get(pid) == truth["pick_to_event"][pid]}
    precision = len(correct_event_picks) / len(predicted_event_picks) if predicted_event_picks else 1.0
    recall = len(correct_event_picks) / len(true_event_picks) if true_event_picks else 1.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0

    true_clutter = {pid for pid, eid in truth["pick_to_event"].items() if eid is None}
    predicted_clutter = {pid for pid, eid in predicted.items() if eid is None}
    clutter_correct = len(true_clutter & predicted_clutter)
    clutter_precision = clutter_correct / len(predicted_clutter) if predicted_clutter else (1.0 if not true_clutter else 0.0)
    clutter_recall = clutter_correct / len(true_clutter) if true_clutter else 1.0
    clutter_f1 = 2 * clutter_precision * clutter_recall / (clutter_precision + clutter_recall) if clutter_precision + clutter_recall else 0.0

    return {
        "max_xy_km": max_xy,
        "max_depth_km": max_depth,
        "max_origin_time_s": max_time,
        "max_offset_s": max_offset,
        "max_drift_ppm": max_drift,
        "assignment_accuracy": accuracy,
        "assignment_f1": f1,
        "clutter_f1": clutter_f1,
    }
