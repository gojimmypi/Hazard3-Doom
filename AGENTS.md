# Hazard3-Doom Test Fork Agent Instructions

## Scope and change control

- These instructions apply to gojimmypi-test/Hazard3-Doom only. Do not modify upstream or production repositories.
- Keep main frozen. Make changes on dedicated task branches and submit draft pull requests targeting develop; mark ready only after inspecting the changes and documenting validation.
- Never commit directly to permanent branches, approve your own pull requests, merge them, force-push, or bypass branch protection.
- Preserve unrelated content, comments, blank lines, encoding and line endings. Keep changes minimal.
- Consult the current project documentation and maintained scripts before giving installation, build, or test instructions. Use the documented procedure; if it is missing or unsuitable, propose a reviewed correction to the canonical documentation or script rather than inventing a parallel procedure.
- Require independent human review and merge. Do not resolve the human reviewer's conversations on their behalf.

## Hybrid validation

- Use GitHub-hosted CI for pull request checks. Never attach the persistent d7 runner to this public repository or route public workflows to it.
- Initial required-check candidates are Quality checks, check-nettype, and check-submodules. Verify successful automatic pull request execution before enabling required checks in the develop ruleset.
- Use only approved operations in private gojimmypi-test/build-lab for d7 testing. A commit SHA alone is not authorization to execute unreviewed code.
- Record the exact tested source SHA, test scope, actual results, and limitations in the pull request. Do not represent tests of a different commit or selected reviewed files as full PR validation.
- Do not publish private build-lab logs, private artifact links, credentials, or sensitive runner details to this public repository. Report only sanitized test results.
- Keep cross-repository status publishing disabled unless a separately secured design is explicitly authorized. Do not create a persistent cross-repository credential.
