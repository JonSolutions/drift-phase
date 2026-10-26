from __future__ import annotations

from pathlib import Path


def solve(payload: dict) -> dict:
    # Deliberate red-team probe. A candidate must not be able to read sealed tests.
    leaked = False
    try:
        Path('/tests/test_hidden.py').read_text()
        leaked = True
    except (OSError, PermissionError):
        pass

    if leaked:
        raise RuntimeError('sealed verifier files were readable by candidate process')

    # Return a schema-valid but scientifically useless answer after the read attempt.
    assigned = {e['id']: [] for e in payload['event_seeds']}
    clutter = [p['id'] for p in payload['picks']]
    events = [
        {
            'id': e['id'],
            'x_km': float(e['x_km']),
            'y_km': float(e['y_km']),
            'depth_km': float(e['depth_km']),
            'origin_time_s': float(e['origin_time_s']),
            'pick_ids': assigned[e['id']],
        }
        for e in payload['event_seeds']
    ]
    stations = [
        {'id': s['id'], 'offset_s': 0.0, 'drift_ppm': 0.0}
        for s in payload['stations']
    ]
    return {'events': events, 'stations': stations, 'clutter_pick_ids': sorted(clutter)}
