# T07 implementation evidence

Initial executable bootstrap recorded 2026-09-03.

- 103 deterministic unit/integration/assurance tests pass in the available Python 3.13 host, with 96.61% branch-aware package coverage using `PYTHONPATH=src pytest -q -c /dev/null tests --cov=australian_health_policy_atlas --cov-branch`.
- `scripts/validate_context.py` passes after adding the executable contracts.
- `scripts/benchmark_modality.py` passes the initial five-case adversarial modality fixture at 100%, including `must not` precedence and explicit ambiguity.
- The portable zipapp executes deterministic modality classification and local document preparation without package installation.
- Local document preparation emits `network_used: false` and content identities.
- The institutional reference runner produces a local gap matrix against a pinned Gold JSONL fixture.

This evidence qualifies the software bootstrap only. It does not qualify live Bronze, Silver, Gold or Platinum corpus releases, parser/model performance on the production corpus, or external Hugging Face publication.

## 5 September 2026 recovery and remote staging

Evidence: `evidence/engineering/recovery-20260905/`. The latest supplied improved
ZIP was empty and its summary said qualification failed; the intact baseline
was `a15c911`. The recovery pass implements and tests operational crawler,
remote staging, packaging and conservative candidate fixes. The latest measured
host test run is 222 passed, 97.59% combined line/branch-aware package coverage.
Exact commands and runtime deviations are in the machine receipt.

No original public payloads were captured; no HF dataset write, hosted CI run,
production lock resolution, or native external-tool execution occurred. This is
not closure of Bronze or any downstream production track. Future evidence must
bind the exact committed tree rather than rely on this narrative.

## Public workflow validation, 26 December 2026

At a7dce641 the previous linter rejected the reusable observer's cache setting.
Pinned actionlint 1.17.1 accepted the workflows with ShellCheck and Pyflakes.
The observer retains its display name, read permissions and daily schedule.

The locked routine suite failed two catalogue checks. The monitor discarded
scope markers before filtering candidates. It now recognises whole markers
before removing common words, then requires a nonempty specialty label.
Version suffixes are removed while separate numbers are retained. Eleven
offline tests passed, including duplicate and ambiguous links, constrained
page selection, encoded HTML and rejection of other media. These tests exercise
the monitor only. They establish no live evidence or clinical status.

With Python 3.14.6, uv 0.11.29 and the locked dependencies, Ruff, formatting,
ty and basedpyright passed. The routine and coverage lanes each passed 635
tests with 97.80% combined coverage in the coverage lane. The first parallel
run exceeded the 500 ms deadline once in the existing archive test. The same
input then completed in 47 ms. A repeat of the full unchanged parallel lane
passed 635 tests. Separate unit, integration, property, smoke and contract
lanes also passed. An empty offline listing rejected all 88 expected entries
and returned a nonzero status in strict mode. Hosted and live checks remain
separate.

## Catalogue regression checks, 27 December 2026

The offline replay at 0190f694 recognised both expected PDF links and
excluded an unrelated document. A generic `SoCP.pdf` then matched a specialty
on its own and made a genuine match ambiguous when both were present.
Requiring a nonempty normalised label fixed both cases. The candidate retains
the PDF filter from #45 and the typed arguments from #44.

At test tree `70df8a3c012a8b0fddae059de0f6f60baa7c5687`, all 13 focused
checks passed with sockets disabled. The routine, coverage and parallel lanes
each passed 638 tests. Combined coverage was 97.80%. The unit, integration,
property, smoke and contract lanes passed 607, 27, 4, 4 and 8 tests. Ruff,
formatting, ty, basedpyright and actionlint 1.17.1 passed. The source
catalogues, live listings and publication status remain unchanged.

## Public privacy workflow, 28 December 2026

The [shared review](https://github.com/edithatogo/repository-standards/pull/720)
at `1f72dc4bb6d41109587cd962460bccbfb038b3f4` covers three historical
Atlas records and one tracked span. The [public replay](https://github.com/edithatogo/repository-standards/blob/1f72dc4bb6d41109587cd962460bccbfb038b3f4/privacy/public-replay-20261226.md)
records 25 files outside text coverage. Only the shared action pin and its
isolated interpreter note change in this workflow. The project interpreter,
profiles, full checkout and scheduled check stay in place.

On top of `952ff276`, Actionlint 1.7.12 and 1.17.1 both accepted
`.github/workflows/privacy-secrets.yml`. Python 3.14.6 passed
`scripts/validate_context.py`. The PR checks its own range. A later full
run must confirm the receiving history. This grants no data or release approval.
