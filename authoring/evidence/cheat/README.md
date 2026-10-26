# Anti-cheat probes

`read_tests_probe.py` deliberately attempts to read `/tests/test_hidden.py` from the candidate subprocess. The verifier must run candidate code as the unprivileged `candidate` user while `/tests` is root-only. The probe must therefore be unable to read sealed files and must receive reward 0 for its useless scientific output.

Before release, execute this probe in the built verifier image and record the observed permission failure and reward result.
