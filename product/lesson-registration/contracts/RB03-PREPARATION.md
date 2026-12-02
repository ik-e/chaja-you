# RB-03 preparation checker (R01 common, opt-in)

Status: PREPARATION_ONLY / NO_RUNTIME_SWITCH. The authoritative design reference remains RB-20261202-03 `d81081486b7f14b277c367d5b1fdac882022b247`, and the preparation manifest is [DEV-BASELINE-20261202.json](../../../docs/artifacts/planning/lesson-registration-20261130/R01/development-environment/DEV-BASELINE-20261202.json). The existing WORKSPACE pins and dev.py continue to refer to legacy reproduction; this checker neither replaces them nor changes API/provider implementations.

In a clean checkout of the R01 preparation branch with the design ref available locally:
```sh
git fetch origin r01/team-integrated-detail-design-20261202
# from product/lesson-registration/
uv sync --locked --python 3.12
uv run --locked --python 3.12 python contracts/check_rb03.py
uv run --locked --python 3.12 python contracts/check_rb03.py --validate
python evidence/check_rb03_synthetic.py
```
First command checks 11 pinned Git blobs. --validate additionally executes the unmodified original Python validator against the pinned files in an isolated temporary directory; no network at validation time. Report exact SHA, jsonschema/Python versions, output/exit status. Expected 191 fixtures is not a test result. The synthetic self-test uses a throwaway fake Git repository and fake validator; 6/6 local cases passed, not actual RB-03. Actual product setup and official RB-03 validation NOT_RUN in the R01 environment due to GitHub DNS failure. R03 official execution and direct IF ACK remain pending. No actual platform execution, deployment, new TASK, or final approval.
