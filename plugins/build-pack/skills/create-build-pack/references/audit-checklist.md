# Audit Checklist

Run after generation and before delivery. Fix findings, then re-run affected checks. Surface decisions that cannot be resolved from user input, repository evidence, or authoritative research as explicit open gates.

## A. Cold-read integrity

- [ ] A fresh agent can understand the product or feature, intended users, active scope, and final outcome without conversation history.
- [ ] No names or assumptions from unrelated projects, repositories, organizations, teams, or people leaked into the pack.
- [ ] No generated document, template, or archive README introduces the operator's name, handle, or email; roles or Git/GitHub metadata carry attribution. Names already in the target repository are left as they are, and a name is allowed only when the user asked for it in this request or a required owner or contact field has no role that fits.
- [ ] No past-verification claim is borrowed from another context. Procedures not verified in this repository say so.
- [ ] Repository slugs, URLs, account identifiers, tool availability, and workflow claims come from this repository or the user.
- [ ] Optional tools or skills are “if available” and have a self-contained fallback.
- [ ] Every unresolved placeholder is removed or surfaced in delivery as an explicit user decision or research gate.
- [ ] No generated document carries task state: no placeholder cells such as `TBD` or a URL to add later, no working or definition-of-done checklists, and no table mirroring issue or PR state; at most one link points to the tracker.

## B. Reference integrity

- [ ] Every relative link resolves inside the pack or current repository.
- [ ] Every generated document appears in the pack's reading order; every listed document exists.
- [ ] No document points to an appendix, plan, task list, or artifact that was omitted.
- [ ] Existing-repository packs follow the repository's active navigation and do not revive archived instructions.
- [ ] Root navigation identifies exactly one active roadmap or pack entry point and lists completed packs separately as historical evidence.

## C. Cross-document consistency

- [ ] Verification commands are character-identical everywhere they appear.
- [ ] Non-negotiables agree in substance across agent instructions, brief, design, and acceptance.
- [ ] Scope is consistent: nothing is both active and deferred.
- [ ] Stack names, contracts, constants, data ownership, and architecture boundaries agree across documents.
- [ ] Research conclusions and open gates do not conflict with adopted design decisions.
- [ ] Any priority rule resolves otherwise-conflicting instructions.
- [ ] A new pack's definition of done contains every gate command in its stack's language pack (or the interview-selected gates when none exists), plus `lint-imports` for a Python pack with layering contracts; no CI report or Report tool is a gate (no coverage `fail_under`), and CI report steps cannot fail the job. An existing repository's verification policy is preserved until the user adopts the retrofit in `retrofit.md`; until then, flag the gap and offer a constitution update.
- [ ] For a retrofit, every ratcheted gate has a target, a baseline, and a may-only-shrink rule in `workflow.md`, and `AGENTS.md` asks first before loosening a baseline.
- [ ] Every rule that departs from established practice states a reason that still holds and its retirement condition; flag each one that does not.

## D. Strategic coverage

- [ ] The pack states the complete intended product- or feature-level outcome, not merely a first coding increment.
- [ ] Every in-scope capability has at least one final acceptance item, and every final acceptance item traces to scope.
- [ ] Every non-negotiable has a verification path or an explicit human-review method.
- [ ] Architecture boundaries identify ownership and external seams without mandating discoverable file layouts.
- [ ] Material research findings include useful provenance; assumptions, inferences, and unresolved gates are distinguishable.
- [ ] Material risks and failure modes have a mitigation, a detection path, or an explicit accepted-risk decision.
- [ ] Known dependencies describe genuine causal constraints and explain why they exist.
- [ ] Nontrivial scope includes a short, high-level suggested implementation approach with rationale.

## E. Strategic/tactical boundary

For the default strategic mode:

- [ ] The pack contains no execution-sized slices, milestone/story hierarchy, implementation task list, issue backlog, branch plan, or PR sequence.
- [ ] Any suggested implementation order stays at broad capability or decision-gate level, explains its rationale, and is labeled non-binding.
- [ ] The implementation agent is explicitly allowed to reorder the suggestion when live code, tests, or unforeseen constraints justify it.
- [ ] Final acceptance remains project- or feature-level and is not folded into per-task acceptance.
- [ ] The handoff tells the implementation agent to inspect the current repository, propose only the single best next slice, and obtain agreement before creating that slice's plan, GitHub issues, branches, assignments, or code.
- [ ] Authority is clear: the strategic agent sets direction, the implementation lead owns tactical planning and integration, and execution sub-agents receive bounded concrete assignments.
- [ ] The workflow keeps durable slice plans focused on high-level what and why, uses linked GitHub issues for task checklists and WIP, and selects the least expensive capable model and effort for each execution assignment.
- [ ] Exactly one delivery topology is active: direct PRs to `main`, feature spine with leaf PRs, or dependency-ordered PR stack. Inactive options are removed.
- [ ] Only a human may physically merge to `main` in GitHub; agents cannot merge, auto-merge, queue, automate, delegate, or push directly to `main`. Agent merge authority, if any, is limited to clean leaf PRs targeting the spine; a stacked PR is never agent-mergeable.
- [ ] The workflow retains self-verification, CI, review, reply/resolve, re-request-until-clean, clean-HEAD review, documentation, and stop gates without preassigning feature scope to PRs.
- [ ] Reviewer precedence is explicit: GitHub Copilot first when available, `pr-review` fallback, then a fresh bounded review sub-agent; author self-review never substitutes for independent review.
- [ ] The workflow states that a behaviorally passing implementation is a working draft and requires, for every tactical delivery unit, a distinct post-implementation refactor/design pass against the repository's code-quality rules before PR readiness, reading changed files in full rather than diff hunks. A pack whose workflow can hand off a merely passing draft fails this item even when tests and PR review are mandatory.
- [ ] That pass includes a fresh-context, read-only design review separate from author self-review and from the PR correctness/security review; focused then complete verification after structural edits; manifest, built-artifact, and clean-install checks when packages or subpackages move; and a recorded refactor and handoff receipt in which `Structural changes made: none` must name the reviewed surface and justify it.
- [ ] The gate stays governance: no file-size limits, mandated abstractions, or prescribed refactors; the bundled `design-reviewer` agent is optional with a self-contained fallback (fresh read-only sub-agent or explicit human review).
- [ ] A feature pack in a repository with equivalent refactor governance references that authority instead of duplicating it; when it is missing, the gap is flagged with an offered constitution update.
- [ ] PR mechanics retain base synchronization, Conventional Commits titles, verification evidence, protected-branch safety, and issue closure only through a PR whose base is currently `main`.

If the PR stack topology (Option C) is active:

- [ ] The workflow states bottom-up human merge order and that agents never merge any stacked PR to `main`.
- [ ] Each PR initially targets its predecessor. A dependent PR never targets `main` before its prerequisite lands unless an explicit independent-root decision is recorded, in which case it is direct-PR work, not a stack.
- [ ] The permitted merge strategy for `main` and the stack-advancement method are recorded; force-push is either prohibited or authorized for an exact operation on agent-owned branches only.
- [ ] A review against a previous base/head relationship is rejected after synchronization or retargeting; checks and review are refreshed before the promoted PR is declared ready.
- [ ] `Closes #N` appears only on a PR currently targeting `main`; stacked PRs reference issues without closing them until retargeted.
- [ ] The stack is not described as a feature spine and grants no leaf-to-spine merge authority.
- [ ] No third-party stacking product or paid service is required.
- [ ] The workflow tells the implementation lead to reconstruct stack order, bases, heads, and merge state from GitHub and Git ancestry on resume, and to stop when a dependent PR would be started or advanced ahead of an unmerged prerequisite.

If the user explicitly requested a tactical addendum:

- [ ] The request is recorded, and the addendum is separate and labeled as revisable execution planning.
- [ ] Every execution item traces to strategic scope and final acceptance; none expands or redefines them.
- [ ] GitHub issues, branches, PRs, or other external state are created only with separate authorization.

## F. Completed-pack transition — when applicable

- [ ] The prior pack's completion status was checked against final acceptance, shipped code, tests/CI, and required human or live evidence; missing evidence remains explicit.
- [ ] No materially unfinished scope was hidden by archiving; any scope cut or accepted gap is recorded as an explicit decision.
- [ ] Documents were classified by role and current truth, not filename: constitution and living references stay active, while completed strategic and useful execution records become historical.
- [ ] Completed files were moved rather than duplicated, unless an established repository convention requires otherwise and still leaves one unambiguous authority.
- [ ] The archive README states the delivered outcome, completion status, contents, historical-only role, new active entry point, and conflict precedence.
- [ ] Archived content retains the completed contract and evidence; edits are limited to accurate status/provenance notes and repaired links.
- [ ] Active agent instructions, navigation bridges, roadmap/decision records, README pointers, and workflow references no longer describe the completed pack as future work.
- [ ] Every relative link affected by the move resolves, and no active document points at a moved path as current authority.
- [ ] The new feature pack follows the repository's active spec convention and does not duplicate constitution or living reference content.

## G. Lean pass

Ask of every paragraph: *Is this a user-owned decision, decision-shaping evidence, durable constraint, meaningful risk, or final acceptance fact that a capable implementation agent could not cheaply infer?* Cut what fails. Keep examples few and short, commands exact, and root agent instructions well under 150 lines. It is normal for this pass to shrink the pack.
