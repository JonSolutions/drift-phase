# Difficulty

This is a coupled scientific inverse problem, not a single local bug. The starter implementation is deliberately plausible: it refines seeded events while assuming perfect station clocks and mostly trusts provisional labels. That approach behaves well on easy data and fails when clock drift, close events, clutter, and label errors interact.

The intended crux is to recognize that association and timing calibration must be solved together. For each station and phase, physically valid assignments also form a one-to-one matching between observed picks and seeded events. Local nearest-pick decisions can therefore produce globally impossible duplicates or swaps.

The data are seeded synthetic observations generated from the disclosed homogeneous half-space travel-time and affine station-clock equations. Synthetic generation is used so hidden ground truth is exact and independent of the reference solver.

# Reference solution

The reference solver alternates two operations. First, it computes a globally constrained assignment independently within each station/phase channel, allowing clutter. Second, it performs robust joint nonlinear least-squares estimation over all event source parameters and all non-anchor station clock offsets and drift rates. The process repeats with a tightening residual gate.

The solution does not read verifier files, hidden seeds, or expected outputs. It uses only the task input and the public scientific contract.

# Verification

The verifier runs in a separate no-network container. Only `/app/seisrepair` is transferred from the agent sandbox. Hidden test cases are regenerated deterministically inside the verifier from sealed seeds. The generator retains latent truth for event parameters, station clock parameters, and pick provenance. The verifier checks the submitted package through its public `solve(payload)` interface and through JSON round-tripping.

The reward is binary. Every hidden family must pass. Tests cover simple controls, long-baseline drift, close event pairs, asymmetric dropout, clutter, wrong provisional labels, and coupled high-drift cases. The verifier matches by canonical seeded event IDs, which are part of the task input, so no label-permutation convention is hidden.
