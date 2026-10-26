# Release checklist

This development bundle is not submission-ready until every item is completed.

- Replace `instruction.md` with human-authored text that satisfies `authoring/instruction_contract.md` exactly.
- Replace all `REPLACE_ME` metadata values in `task.toml`.
- Run shellcheck on `solution/solve.sh` and `tests/test.sh`.
- Confirm LF line endings on every shell script.
- Build the agent image from `environment/Dockerfile`.
- Build the verifier image from `tests/Dockerfile` with network available only at build time.
- Run the reference solver against every hidden case and record measured margins.
- Run every negative control and confirm reward 0 for the intended semantic reason.
- Run Oracle at least three times and require reward 1 each time.
- Run NOP at least three times and require reward 0 each time.
- Run Harbor dry-run and quality check.
- Run easiness probe. Require at most 1 success of 3, with 0 of 3 preferred.
- Run full difficulty probe. Current accepted band is 1 through 6 successes of 8. Project target is 2 through 4, with 2 or 3 preferred for high difficulty.
- Inspect every trajectory. Classify failures as intended reasoning failures, accidental implementation failures, specification ambiguity, environment failure, verifier failure, timeout, or refusal.
- Audit clustered failures against the four-part rule: requirement stated, verifier aligned, reference aligned, failure caused by technical reasoning rather than ambiguity.
- Inspect the final archive file-by-file. Remove caches, temporary outputs, test reports, nested archives, and unused fixtures.
- Freeze the release after all evidence passes. Do not make cosmetic or difficulty changes after freeze without rerunning the relevant gates.
