from __future__ import annotations

import math


def validate_input(payload: dict) -> None:
    required = {
        "reference_time_s",
        "velocities_km_s",
        "bounds",
        "anchor_station_id",
        "stations",
        "event_seeds",
        "picks",
    }
    missing = required - set(payload)
    if missing:
        raise ValueError(f"missing input fields: {sorted(missing)}")


def validate_output(payload: dict, source: dict) -> None:
    if set(payload) != {"events", "stations", "clutter_pick_ids"}:
        raise ValueError("output must contain exactly events, stations, clutter_pick_ids")

    expected_events = {e["id"] for e in source["event_seeds"]}
    expected_stations = {s["id"] for s in source["stations"]}
    input_picks = {p["id"] for p in source["picks"]}

    events = payload["events"]
    stations = payload["stations"]
    clutter = payload["clutter_pick_ids"]

    if not isinstance(events, list) or not isinstance(stations, list) or not isinstance(clutter, list):
        raise ValueError("events, stations, and clutter_pick_ids must be lists")

    if {e.get("id") for e in events} != expected_events or len(events) != len(expected_events):
        raise ValueError("event ids must match event_seeds exactly")
    if {s.get("id") for s in stations} != expected_stations or len(stations) != len(expected_stations):
        raise ValueError("station ids must match stations exactly")

    used = []
    for event in events:
        if set(event) != {"id", "x_km", "y_km", "depth_km", "origin_time_s", "pick_ids"}:
            raise ValueError(f"bad event schema for {event.get('id')}")
        for key in ("x_km", "y_km", "depth_km", "origin_time_s"):
            if not isinstance(event[key], (int, float)) or not math.isfinite(float(event[key])):
                raise ValueError(f"non-finite event value {event['id']} {key}")
        if not isinstance(event["pick_ids"], list):
            raise ValueError("pick_ids must be a list")
        used.extend(event["pick_ids"])

    for station in stations:
        if set(station) != {"id", "offset_s", "drift_ppm"}:
            raise ValueError(f"bad station schema for {station.get('id')}")
        for key in ("offset_s", "drift_ppm"):
            if not isinstance(station[key], (int, float)) or not math.isfinite(float(station[key])):
                raise ValueError(f"non-finite station value {station['id']} {key}")

    all_reported = used + clutter
    if len(all_reported) != len(set(all_reported)):
        raise ValueError("each pick id must appear exactly once across events and clutter")
    if set(all_reported) != input_picks:
        raise ValueError("output must account for every input pick exactly once")
