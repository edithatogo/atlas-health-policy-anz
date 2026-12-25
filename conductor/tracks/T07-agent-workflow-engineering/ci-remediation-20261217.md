# T07 CI repair — 17 December 2026

PR #36 retains the immutable read-only conflict observer. Its current-main CI
failures also required a scoped dependency and workflow repair.

## Changes

The real uv 0.11.29 resolver on Python 3.14.6 updated only the six packages named
by the retained supply-chain audit: certifi, filelock, msgpack, setuptools, urllib3
and werkzeug. Direct requirements, all dependency groups/extras and the strict
quality/coverage/security policies are unchanged. No audit exception was added.

The privacy scanner now pins the published tag privacy-secrets/v2026.12.12-py3152
at immutable commit 1b455b4ec8ba66554a1269ae495a1efd17e7dd00. The composite action
and hash-locked installer were inspected: it retains the existing mode/profile
inputs and performs both scanners in an isolated Python 3.15.2 environment. This
does not change the application runtime. Explicit names identify both jobs.

## Observed validation

- uv 0.11.29 resolved 128 packages on the declared Python 3.14.6 runtime.
- pip-audit 2.10.1 audited the hash-exported complete dependency set: 126 packages,
  zero known vulnerabilities and no skipped packages. The prior main audit had
  47 findings across six packages; duplicated advisory entries are not distinct CVEs.
- Checksum-verified actionlint 1.7.12 passed.
- zizmor 1.13.0 offline/pedantic passed with the two pre-existing ignores unchanged.
  Online tag freshness remains a hosted check; the new pin is a published tag head.
- The exact-runtime context, autonomy, tiny-model, CI and Conductor validator passed.
- Git whitespace validation passed.

The complete installed application test matrix and hosted checks are still pending.
This finite CI increment does not close T07 or qualify a production medallion layer.
