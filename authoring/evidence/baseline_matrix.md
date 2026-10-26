# Baseline expectations

The following strategies are deliberate negative controls and should receive reward 0 on the hidden suite:

- Keep provisional labels and report zero station clocks.
- Refit each event independently while reporting zero station clocks.
- Greedily attach each pick to the nearest event without enforcing one pick per event per station/phase channel.
- Estimate a constant station offset but ignore linear drift across long records.
- Fit clocks once from provisional labels but never reassign picks after calibration.
- Return event seeds unchanged and classify only obvious distant clutter.

The reference strategy is expected to pass because it repeatedly couples assignment and parameter estimation. Before release, execute every negative control and record the actual failing assertions here. Do not rely on this expectation text as evidence.
