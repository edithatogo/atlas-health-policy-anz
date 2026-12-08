# Source-only merge-conflict observer adoption

## Scope and source

This finite addition applies to `edithatogo/atlas-health-policy-anz` on `main`, based on
`23800d445e1d1ab07dec303dcb2eed57c7a0aef7` (tree `e6915591dfc309962e1e17507de0fad2f4ea6cf1`). It belongs to
the retained repositories-with-other-open-PRs cohort; that classification is not
a fresh assertion that all current PRs are conflict-free.

This is a finite source-maintenance increment under existing T07, with T00 context governance preserved. The ordered context manifest and all 31 required documents were read before editing; the T07 spec/plan/metadata and ecosystem reuse contract were reconciled. Reuse disposition is consume-contract: the existing central observer is called at an immutable revision, with no submodule or duplicated scanner. PR #22 retains the shared tracks.md/model-assurance work; no existing track status, registry, model route, source collection or medallion gate changes. The observer does not capture clinical/policy documents, invoke a model, publish to Hugging Face or assert a clinical, legal or corpus qualification.

The caller and `standards_revision` both pin
`edithatogo/repository-standards@815472862ddc38564816363f1d7d98a9a83306dd`.
The selected reusable workflow has Git blob
`8f05c4e0f48445c1c45da0027a9f3541a2dd49f2` and SHA-256
`6d88a693cd681cbe03b426679deb68c1b780948c87e8467931eca636a46c90a4`.
It grants only `contents: read` and `pull-requests: read`, inherits no secrets,
and executes no caller checkout or local steps. Its fixed central source checkout
disables persisted credentials. The shared job may acquire bounded public Git
objects and construct at most two isolated proposals; it has a 12-minute timeout.
It has no source/PR writer, merge, model execution or automatic acceptance authority.

PR events, default-branch pushes, eligible workflow wake-ups, daily checks and
manual invocation request reconciliation. The self-loop guard excludes the three
central reconciliation workflow names. Serial concurrency can coalesce pending
events and does not promise an independent run for every event.

## Ownership and qualification

Complete current PR file lists were inspected: #35 (`ea91cd2bf308`), #34 (`3471dda15ff2`), #31 (`03bad51ce47e`), #30 (`a047c28e58eb`), #28 (`f91446b46ac5`), #27 (`b66890f5b13b`), #26 (`c59bbf71bbf1`), #25 (`f8953dd97e22`), #24 (`6b28b9d55380`), #23 (`94a62e348621`), #22 (`95aefbd6280d`), #20 (`7e13e507e0eb`), #19 (`7a28af64a0a1`), #18 (`f2e0da4e845d`), #17 (`b64470999a3f`).
Neither additive path overlaps them. Existing source, shared governance, settings,
workflows and required gates retain their current owners and contents.

The proposed caller passed actionlint 1.7.12, Zizmor 1.31.1
(`--offline --persona pedantic`) and exact canonical caller/shared-source checks.
The common preparation's 16 negative controls reject altered source identities,
write/secrets/caller-execution authority and weakened event, timeout or checkout
boundaries. Whitespace and the exact additive diff are checked before handoff.

The existing scripts.validate_context reconciliation passes before and after this addition with -S and no installed site packages. This local source check uses host Python 3.15.2, explicitly distinct from the declared production Python 3.14.6/uv 0.11.29 locked environment, which is not available here. Complete Test-Goblin/coverage, strict static checks, locked dependency audit, full-history Gitleaks, CodeQL and exact-runtime hosted checks remain required; none is inferred from the local context pass. The central source-only caller deliberately serializes its bounded reconciliation rather than cancelling an active observation; existing application CI concurrency and native runtime settings are unchanged.

## Finite integration plan

- [x] Reconcile source identities, applicable context, reuse and active PR path ownership.
- [x] Prepare this immutable caller and source validation evidence.
- [ ] Recheck the current base and applicable checks at the actual published PR head.
- [ ] Integrate through the normal repository process after required gates pass.
- [ ] Observe a receiving-default-branch run and record its exact source identity.

The work package remains a candidate until those final checks and receiving
evidence exist. It does not close a parent track or production release. Rollback
removes only the new caller. No installation on a user computer, upstream fork,
or external application is implied.

## Applicable source context

[AGENTS.md](https://github.com/edithatogo/atlas-health-policy-anz/blob/23800d445e1d1ab07dec303dcb2eed57c7a0aef7/AGENTS.md)

[.context/project.toml](https://github.com/edithatogo/atlas-health-policy-anz/blob/23800d445e1d1ab07dec303dcb2eed57c7a0aef7/.context/project.toml)

[.context/ecosystem.toml](https://github.com/edithatogo/atlas-health-policy-anz/blob/23800d445e1d1ab07dec303dcb2eed57c7a0aef7/.context/ecosystem.toml)

[.context/ci.toml](https://github.com/edithatogo/atlas-health-policy-anz/blob/23800d445e1d1ab07dec303dcb2eed57c7a0aef7/.context/ci.toml)

[conductor/workflow.md](https://github.com/edithatogo/atlas-health-policy-anz/blob/23800d445e1d1ab07dec303dcb2eed57c7a0aef7/conductor/workflow.md)

[conductor/registry.toml](https://github.com/edithatogo/atlas-health-policy-anz/blob/23800d445e1d1ab07dec303dcb2eed57c7a0aef7/conductor/registry.toml)

[conductor/tracks/T07-agent-workflow-engineering/spec.md](https://github.com/edithatogo/atlas-health-policy-anz/blob/23800d445e1d1ab07dec303dcb2eed57c7a0aef7/conductor/tracks/T07-agent-workflow-engineering/spec.md)

[conductor/tracks/T07-agent-workflow-engineering/plan.md](https://github.com/edithatogo/atlas-health-policy-anz/blob/23800d445e1d1ab07dec303dcb2eed57c7a0aef7/conductor/tracks/T07-agent-workflow-engineering/plan.md)

[conductor/tracks/T07-agent-workflow-engineering/metadata.toml](https://github.com/edithatogo/atlas-health-policy-anz/blob/23800d445e1d1ab07dec303dcb2eed57c7a0aef7/conductor/tracks/T07-agent-workflow-engineering/metadata.toml)

[docs/CI_CD.md](https://github.com/edithatogo/atlas-health-policy-anz/blob/23800d445e1d1ab07dec303dcb2eed57c7a0aef7/docs/CI_CD.md)
