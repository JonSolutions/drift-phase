# Human instruction contract

This file is an authoring aid. The final `instruction.md` must be written by the human author in their own words. Do not submit the placeholder instruction.

The final instruction must state every item below clearly enough that a competent solver cannot satisfy the written instruction and still fail because of an unstated convention.

1. The task is to repair the existing package at `/app/seisrepair`.
2. The required public interface is `seisrepair.solver.solve(payload) -> dict`.
3. The package must also remain usable through `python -m seisrepair.cli INPUT_JSON OUTPUT_JSON`.
4. The input contains `reference_time_s`, phase velocities, numeric bounds, one anchor station id, station coordinates, seeded events, and phase picks.
5. Event seed ids are canonical. The solver must return exactly those event ids. Seeds are approximate initial conditions, not truth.
6. `initial_event_id` on each pick is provisional. It can be wrong or null. A solver must be free to change it.
7. Each non-clutter physical event contributes at most one P pick and at most one S pick at a given station. Therefore, within one station/phase channel, a pick can belong to at most one event and an event can use at most one pick.
8. Picks not explained by any event must be returned as clutter. Every input pick must appear exactly once, either in one event's `pick_ids` or in `clutter_pick_ids`.
9. The homogeneous half-space travel-time model is:
   distance_km = sqrt((event_x - station_x)^2 + (event_y - station_y)^2 + depth_km^2)
   true_arrival_s = origin_time_s + distance_km / velocities_km_s[phase]
10. The station clock model is:
    observed_time_s = true_arrival_s + offset_s + drift_ppm * 1e-6 * (true_arrival_s - reference_time_s) + pick noise
11. The anchor station has exactly `offset_s = 0` and `drift_ppm = 0`. It fixes the time gauge.
12. The returned event object schema is exactly:
    `id`, `x_km`, `y_km`, `depth_km`, `origin_time_s`, `pick_ids`.
13. The returned station object schema is exactly:
    `id`, `offset_s`, `drift_ppm`.
14. The top-level output schema is exactly:
    `events`, `stations`, `clutter_pick_ids`.
15. Returned numbers must be finite JSON numbers. The output must serialize normally with no NaN or Infinity values.
16. Results must be deterministic for identical input.
17. The solver must work for hidden cases within the numeric bounds in the input. Do not state hidden seeds, hidden tolerances, or hidden case counts.
18. The task data are seeded synthetic observations produced from the stated scientific model. Say this directly so the science provenance is not ambiguous.
19. The instruction must not prescribe a specific algorithm. It should define the scientific contract and successful outcome, not give the reference method.
20. Use absolute paths whenever referring to required artifacts or executable entrypoints.
21. End the file with a blank line and exactly:

`You have 14400 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.`
