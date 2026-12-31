# Defect 1: empty account ID accepted
- Reproduce: `python reports/defect_demo.py` (fails by design; output in `defect_before.txt`).
- Cause: the reference pattern checks that the key exists, not that the value is valid.
- Fix: `core.think` requires the `ACC-0000` form.
- Regression: `tests/boundary` case `missing_account_id` (passes, see `test_output.txt`).
