# T07: source-bound coverage publication — 18 December 2026

This finite engineering increment belongs to existing **T07**, with T00 context
and T06 assurance boundaries preserved. It does not close a track or promote a
source corpus, model, clinical/legal comparison or medallion release.

## Native baseline and ownership

Preparation starts from `34d4ebaf6dbf0e97ae37151852af2c46c5780205`, tree
`470080b0a4a15cb34faf650689b50e58ab6c64a0`. The deterministic context manifest
and all 31 required documents were read in order before editing. The existing
T07 specification, plan, metadata, ecosystem registry and dependency contracts
remain authoritative.

[Test-Goblin run 49922957998](https://github.com/edithatogo/atlas-health-policy-anz/actions/runs/49922957998)
passed all seven jobs at that exact main revision. Its coverage producer
`153866189607` ran **580 tests**, with no failures or skips, on Python **3.14.6**,
uv **0.11.29** and the existing lock. Coverage.py **7.16.0** measured 47 tracked
package files: 3,354 executable lines, 3,305 positive-hit lines and 738/780 branch
edges. Forty lines are partial. The native combined result is **97.80%**; the
unchanged **95%** gate combines statements and branch edges. The branch-only
result is 94.62%, not a 95% branch-only pass.

Artifact `17061625604` has SHA-256
`2873ae4197e47576f7472167f2fc8cd7f4f7e13158700e721bbe7f475a121c25`.
Its root `coverage.xml` is Cobertura; `build/quality/coverage.xml` is JUnit.
Filename discovery would therefore be ambiguous. The historical artifact also
contains JSON, a benchmark and built packages. It has no raw coverage database,
so no historical same-database replay is claimed.

All eight open PR path inventories were inspected. PR #34 owns runner-hardening
insertions at the start of the existing Test-Goblin jobs; this increment preserves
that ownership and changes later export/artifact steps plus a separate job.
PR #30 owns the separate offline-security workflow. PR #22 owns model planning
and the shared `conductor/tracks.md`; neither is changed. Renovate, citation,
source-intake and source-monitoring work retain their existing owners.

## Contract and reuse

Reuse disposition is **adopt-pattern**: the source/database/report binding and
isolated data publisher follow the reviewed repository-standards and RCagent
coverage boundaries, adapted to this repository's existing runtime and native
package scope. No package, dependency, scanner, native test command, path alias,
subprocess measurement setting or threshold is replaced.

`scripts/prepare_codecov.py` reads the successful Test-Goblin execution receipt,
original `.coverage`, root JSON and root Cobertura. It checks the exact checkout,
all tracked Python files under `src/australian_health_policy_atlas`, raw Git blob
bytes, configuration and lock. A fresh report from the same native database,
public statement/exclusion analysis and branch-exit counts must agree with the
original JSON and XML. Missing, extra, modified or symlinked source, altered
measurements, JUnit input, duplicate keys and non-finite numbers fail closed.
Excluded virtual EOF tokens are permitted only when the pinned analyser returns
that same exclusion; executable lines remain inside the physical source.

The generated artifact contains only `coverage.xml` and `receipt.json` in a new
directory outside the checkout. It retains all configured Python files,
including files with no executable lines, and preserves missing and partial
states. The receipt binds the tested SHA/tree, run/attempt, runtime, source blobs
and SHA-256 identities of the native inputs and exported report. No source text,
policy originals, credentials, models, traces, benchmark payloads or built
packages are sent to Codecov. The measured scope is the existing Python package;
it does not claim coverage of scripts, workflows or the whole project.

The separate publisher waits for the complete native matrix and coverage job.
It has no checkout, dependency install from repository inputs or repository-code
execution. It downloads only the current run's exact artifact ID, rejects digest
mismatch, then validates the fixed data contract using literal standard-library
Python. An empty, separately created directory is the uploader's enumeration
root; the explicit report remains outside it. The original quality artifact and
all original native steps remain in place.

OIDC exists only in this publisher job, for main pushes and same-repository PRs.
The actual tested SHA, including a PR merge revision, is retained rather than
relabeled as the PR head. The uploader pins
[`codecov-action` 303a32d7](https://github.com/codecov/codecov-action/tree/303a32d7a59b442fa8d48b6a1cc6825c09c847a5)
and CLI `v11.3.2`, selects one exact file, disables report search, file fixes,
plugins and telemetry, and fails on upload errors. Upload success alone will
not establish processed-report or receiving-main acceptance.

## Qualification state and limits

The first actual workflow control produced three expected failures for the
absent publisher and one passing unchanged-native-profile control. The first
implementation run passed 44 real-database and literal-verifier cases, including
partial/unexecuted/empty files, multiline statements, virtual EOF exclusions,
source/configuration drift, the JUnit collision, payload rejection and exact run
identity. Initial Ruff, formatting and type-analysis findings were corrected;
their failed attempts remain retained alongside the passing results.

The exact locked Python 3.14.6/uv 0.11.29 environment, including the existing
development/publication groups and spaCy adapter, installed successfully. No
model weights or new dependencies were added. The qualified implementation tree
is `df12fb4a350f4288028e1570a76d919145d90108`; subsequent source changes are this
outcome record, the T07 plan/metadata and an explanatory comment on the existing
new OIDC permission. The exporter, tests, all 47 package sources, seven native
control files and parsed workflow behavior remain unchanged.

| Local gate | Observed result |
| --- | --- |
| Complete native coverage lane | 624 passed; 97.80% combined, above the unchanged 95% floor |
| Complete parallel lane | 624 passed |
| Native benchmark lane | One benchmark passed |
| Ruff, formatting, basedpyright and ty | All four strict gates passed |
| Modality benchmark, context and package build | All three commands passed |
| Exact native database/report export and isolated artifact verifier | Passed on the actual full-suite measurement |
| Frozen lock and complete audited environment | Passed; unchanged lock and dependencies |
| Hashed dependency audit and SBOM | Passed; no known vulnerabilities reported |
| Final staged-change secret scan | Passed; no leaks reported |
| Workflow syntax and pinned offline security analysis | Passed, with the limits below |

The complete native run adds the 44 exporter/verifier tests to the 580-test
baseline. Its package measurements are unchanged: 47 configured files, including
one file with no executable lines; 3,354 executable lines comprise 3,265 full
hits, 40 partial lines and 49 misses. Positive-hit lines total 3,305, and covered
branch edges total 738/780. These native states are not a processed-provider
receipt and do not extend the measured scope to the new tooling or tests.

The actual exported XML has SHA-256
`df554e0cd9aae16121fc24237b5e07e1da461175ad197f9a457a7af7e22abdfa`.
It passed the literal data-only verifier with a separately empty enumeration
directory. Local run/attempt values `1`/`1` are explicit local placeholders;
they do not identify a GitHub execution or upload. The report remains bound to
the unchanged measured source at the baseline commit, with the staged tooling
tree identified separately in the execution receipts.

The first offline workflow-security attempt used the project lock's Zizmor
1.30.0; its originally incorrect version label is explicitly corrected in the
retained evidence. A separate invocation of the workflow's exact 1.13.0 pin
reproduced one missing permission-comment finding. Adding only the explanatory
OIDC comment resolved it; the pinned rerun passed with the existing two ignores
unchanged. Actionlint 1.7.12 passed, but optional ShellCheck and pyflakes were
unavailable locally. Authenticated online workflow auditing remains a hosted
gate. The complete-history Gitleaks 8.30.1 attempt reached its 240-second local
cap without a completed result; it is not a pass. The separately passing staged
patch scan does not replace that native history gate.

All applicable checks still require successful execution at the published PR
revision, including the full native matrix, complete-history secret scan,
online workflow audit, supply-chain and CodeQL/privacy checks. The new hosted
upload, processed report and genuine exact receiving-main provider status are
pending. This candidate is not an integration, provider-acceptance or track-
completion claim; failed or unavailable attempts remain negative evidence.

SourceRight, CiteWeft and Authentext remain required, pinned dependencies for
source-facing products. This technical record uses explicit compatibility-mode
boundaries: Git identities/fixity, cited engineering receipts and a constrained
engineering narrative. No native execution of those tools is claimed and no
source-corpus or policy narrative is newly published. Their existing native
qualification and downstream product gates remain open and unchanged.

Rollback removes this finite publisher/export/test increment. It does not alter
the native measurement or historic receipts. Parent-track completion, live data
capture, HF publication, model qualification and clinical/legal authority remain
separate decisions and evidence requirements.
