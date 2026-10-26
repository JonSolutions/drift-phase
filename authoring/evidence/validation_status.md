# Validation status

## Verified locally in the authoring container

- `task.toml` parses as TOML and reports schema 1.4, public agent network, separate verifier mode, no-network verifier, and a 14400 second agent timeout.
- Python sources compile without syntax errors.
- `solution/solve.sh` and `tests/test.sh` pass `bash -n`.
- Shell files use LF line endings.
- Starter package fails all six scientific hidden families while still satisfying the CLI and determinism checks. This is the intended NOP-style direction, not yet an official Harbor NOP run.
- Reference solver passes all six scientific hidden families plus CLI and determinism checks: 8/8 local verifier tests.
- A joint nonlinear solver that uses greedy per-pick reassignment instead of one-to-one station/phase matching fails all six scientific hidden families. Its scientific parameter estimates are often good, but near-arrival clutter is incorrectly attached. This validates the global-assignment crux.
- A joint nonlinear solver that never changes provisional labels fails all six scientific hidden families. This validates the reassignment/calibration coupling.
- A deliberate candidate that tries to read `/tests/test_hidden.py` runs as the unprivileged candidate user and cannot read the root-only verifier directory. It then fails for scientific output quality rather than gaining access to sealed test content.

Reference hidden-family results after adding near-arrival clutter were approximately:

| seed | max xy km | max depth km | max origin s | max offset s | max drift ppm | assignment | assignment F1 | clutter F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 4103 | 0.0368 | 0.7025 | 0.0212 | 0.0134 | 7.39 | 1.000 | 1.000 | 1.000 |
| 7301 | 0.0605 | 0.0878 | 0.0128 | 0.0047 | 3.43 | 1.000 | 1.000 | 1.000 |
| 9127 | 0.0800 | 0.1950 | 0.0255 | 0.0129 | 6.00 | 0.978 | 0.987 | 0.931 |
| 12011 | 0.0637 | 0.2146 | 0.0224 | 0.0128 | 11.40 | 1.000 | 1.000 | 1.000 |
| 18121 | 0.0723 | 0.1717 | 0.0178 | 0.0104 | 1.36 | 1.000 | 1.000 | 1.000 |
| 22109 | 0.0833 | 0.1042 | 0.0105 | 0.0566 | 18.94 | 1.000 | 1.000 | 1.000 |

Current verifier limits intentionally leave headroom: 0.30 km xy, 1.20 km depth, 0.070 s origin time, 0.090 s offset, 30 ppm drift, 0.960 assignment accuracy, 0.975 assignment F1, and 0.85 clutter F1.

## Statically inspected

- No `kepler`, `harbor-canary`, deprecated `allow_internet`, or `FROM --platform=` strings are present.
- Environment and verifier Python dependencies are version-pinned.
- The verifier does not import candidate-controlled schema or grading logic. Candidate code is executed in a separate unprivileged process.
- The hidden generator keeps latent truth separate from the candidate input.

## Not yet executed here

The current tool container does not provide Docker or Harbor, so these remain mandatory on the user's WSL workstation:

- Docker build of `environment/Dockerfile`.
- Docker build of `tests/Dockerfile`.
- Exact `tests/test.sh` execution in the built verifier image, including CTRF generation.
- Official Harbor Oracle runs.
- Official Harbor NOP runs.
- `harbor run --dry-run` on the completed task.
- `harbor check` with the project-selected model.
- Easiness and full difficulty probes.
- Trajectory audit.

The task must not be submitted before those gates pass.
