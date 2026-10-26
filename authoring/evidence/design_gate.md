# Design gate

Situation: A seismic catalog-repair pipeline receives approximate event seeds and noisy P/S picks from a station network. Some provisional labels are wrong, some picks are clutter, and non-reference station clocks have unknown offset and linear drift.

Thing the agent must discover: Event relocation, pick association, and station timing calibration are coupled. Local event-by-event fitting or greedy reassignment can produce a plausible catalog while leaving coherent station residuals and impossible duplicate use of one station/phase channel.

Verifier value: A sealed deterministic generator supplies independent latent truth for events, clocks, and pick provenance, so the verifier can score scientific recovery without trusting the candidate's own diagnostics.

Originality pitch: The agent must realize that provisional seismic phase labels and affine station clocks must be reconciled as one constrained inverse problem, then apply robust joint estimation plus globally consistent channel-level assignment.

Swap test: The solution cannot be transplanted to the prior CDC, scheduling, durable-queue, calendar, or inverse-optimization tasks by renaming nouns. The central objects, invariants, equations, numerical solver, and verification strategy are different.
