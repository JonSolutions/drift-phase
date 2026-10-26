from __future__ import annotations

import math


def validate_output(payload: dict, source: dict) -> None:
    if not isinstance(payload, dict):
        raise AssertionError("output must be a JSON object")
    if set(payload) != {"events", "stations", "clutter_pick_ids"}:
        raise AssertionError("output must contain exactly events, stations, clutter_pick_ids")

    expected_events = {e["id"] for e in source["event_seeds"]}
    expected_stations = {s["id"] for s in source["stations"]}
    input_picks = {p["id"] for p in source["picks"]}
    events = payload["events"]
    stations = payload["stations"]
    clutter = payload["clutter_pick_ids"]

    if not isinstance(events, list) or not isinstance(stations, list) or not isinstance(clutter, list):
        raise AssertionError("events, stations, and clutter_pick_ids must be lists")
    if {e.get("id") for e in events} != expected_events or len(events) != len(expected_events):
        raise AssertionError("event ids must match event_seeds exactly")
    if {s.get("id") for s in stations} != expected_stations or len(stations) != len(expected_stations):
        raise AssertionError("station ids must match stations exactly")

    reported = []
    for event in events:
        if set(event) != {"id", "x_km", "y_km", "depth_km", "origin_time_s", "pick_ids"}:
            raise AssertionError(f"bad event schema for {event.get('id')}")
        for key in ("x_km", "y_km", "depth_km", "origin_time_s"):
            if not isinstance(event[key], (int, float)) or not math.isfinite(float(event[key])):
                raise AssertionError(f"non-finite event value {event['id']} {key}")
        if not isinstance(event["pick_ids"], list):
            raise AssertionError("pick_ids must be a list")
        reported.extend(event["pick_ids"])

    for station in stations:
        if set(station) != {"id", "offset_s", "drift_ppm"}:
            raise AssertionError(f"bad station schema for {station.get('id')}")
        for key in ("offset_s", "drift_ppm"):
            if not isinstance(station[key], (int, float)) or not math.isfinite(float(station[key])):
                raise AssertionError(f"non-finite station value {station['id']} {key}")

    reported.extend(clutter)
    if len(reported) != len(set(reported)):
        raise AssertionError("each pick id must appear exactly once")
    if set(reported) != input_picks:
        raise AssertionError("output must account for every input pick exactly once")
