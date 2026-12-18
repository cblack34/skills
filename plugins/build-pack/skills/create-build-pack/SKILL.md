---
name: create-build-pack
description: Author, audit, or transition a strategic documentation package ("build pack") that lets an AI coding agent cold-read the complete product or feature scope before planning implementation. Capture outcomes, scope, non-negotiables, architecture boundaries, research, risks, known dependencies, and final acceptance in AGENTS.md, briefs, specs, and engineering standards. Use when the user wants to start a project with AI agents, create or revise a build/spec pack, preserve a completed pack and begin the next feature pack, write AGENTS.md, spec a feature for later implementation, or review a documentation package for agent-readiness. Keep execution planning optional and add slices, ordered tasks, PRs, branches, or issues only when the user explicitly requests tactical planning.
---

# Create Build Pack

Create a strategic package of Markdown documents that an AI coding agent can cold-read before it proposes how to build a project (greenfield) or feature (existing repo). The output follows the AGENTS.md open standard, so the same pack works with Claude Code, Codex, Copilot, Cursor, Gemini CLI, and Grok-based tools.

The build-pack agent is the **strategic lead**—analogous to a VP or director. Capture the complete intended outcome and the durable constraints that implementation must preserve. Offer informed direction without taking over the implementation lead's management decisions.

The implementation agent is the **implementation lead**—analogous to a direct manager. It must cold-read the finished pack and current repository, propose only the single best next slice in discussion with the user, and only after approval create that slice's execution issues and delegate concrete work. It repeats this rolling process after the human merges the completed slice to `main`.

Sub-agents are **execution agents**—analogous to individual contributors. Give them bounded, concrete assignments derived from the approved plan. The implementation lead retains responsibility for sequencing, integration, verification, and escalation.

**The single most important fact, from empirical research on agent context files:** verbose, LLM-padded documentation makes agents worse because agents follow padding faithfully. Lean, human-sourced docs containing genuinely non-obvious information make agents better. Extract decisions only the user can make; research facts that materially affect the design; omit implementation detail a capable agent should decide after inspecting the live code.

## Choose two independent dimensions

### Pack scope

- **Greenfield pack** — a full `docs/` package plus root `AGENTS.md` and `CLAUDE.md` for a new project.
- **Feature pack** — a smaller `docs/features/<feature-name>/` set for a repository that already has constitution docs. Do not regenerate or duplicate existing engineering standards; audit against them instead.

Ask only when the requested scope is genuinely ambiguous.

### Planning depth

- **Strategic (default)** — define the complete scope, product behavior, non-negotiables, architecture boundaries and contracts, research findings and gates, risks, known dependencies, final acceptance, durable delivery governance, and a high-level suggested implementation approach. Keep the suggested order broad, rationale-backed, and explicitly non-binding; it is input to tactical planning, not an execution plan.
- **Tactical addendum (explicit request only)** — after the strategic contract is stable, add the requested slices, implementation order, task breakdown, or delivery artifacts. Keep these separate from the strategic contract and label them as revisable planning. Do not create GitHub issues, branches, or PRs unless the user separately authorizes those external changes.

Do not infer tactical mode from phrases such as “agent-ready,” “build pack,” “ready to implement,” or “end-to-end.” The user must explicitly request decomposition or execution planning.

## Responsibility boundary

The strategic pack owns:

- user and product outcomes;
- in-scope and deliberately deferred behavior;
- user directives and non-negotiable invariants;
- architecture boundaries, contracts, data ownership, and extension seams;
- relevant research, source-backed conclusions, unresolved research gates, and assumptions;
- material risks, failure modes, and known hard dependencies;
- a high-level suggested implementation order for nontrivial work, labeled as guidance the implementation agent may revise;
- company-wide delivery governance such as CI, the refactor-before-handoff gate, review, merge authority, and the selected PR topology;
- final project- or feature-level acceptance and verification.

The tactical implementation agent owns:

- slices, milestones, stories, chores, and tasks;
- the actual implementation order after inspecting current code and considering the strategic suggestion;
- issue, branch, and PR structure;
- work allocation and sub-agent delegation;
- per-slice acceptance derived from, but never replacing, final acceptance.

Execution sub-agents own only their assigned concrete work. They surface unexpected constraints to the implementation lead rather than changing strategic scope or independently replanning the broader effort.

## Workflow

### 1. Read the references

Read `references/doc-catalog.md` and `references/writing-rules.md` completely. Read `references/interview-guide.md` before interviewing, and `references/audit-checklist.md` and `references/retrofit.md` before auditing. Use the bundled templates and static assets rather than recreating them.

### 2. Inspect the available evidence

For an existing repository, read its agent instructions, active specifications, relevant code and tests, dependency manifests, CI, and current verification commands before drafting. For a continuation pack, also read the prior pack's final acceptance, living reference docs, roadmap and active decision records, navigation bridges, and delivery history before deciding what remains active or moves. Treat archived plans and issue history as evidence, not current authority. For greenfield work, inspect every artifact the user supplied.

### 3. Establish the document lifecycle

When a delivered pack is giving way to new feature work, follow **Starting the next pack after delivery** in `references/doc-catalog.md` before drafting. Verify that the prior outcome is actually delivered and reconcile its acceptance record against available evidence. Then classify documents by role and current truth—not by filename—so completed specifications become historical without freezing living architecture or constitution docs.

Make one active entry point unambiguous. Archive completed strategic and execution material under the repository's established convention, defaulting to `docs/archive/<milestone>/`; add the archive status and precedence README from `assets/templates/archive-README-template.md`; and update root navigation to lead cold readers to the roadmap or active feature pack. An archive is historical contract and verification evidence, never authority over active specifications or current code and tests.

### 4. Interview for strategic decisions

Follow `references/interview-guide.md`. Never one-shot a pack from a thin prompt. Ask only for facts the user must own: intended outcomes, scope, directives, non-negotiables, architecture constraints, risk tolerance, deliberate deferrals, delivery authority, and how final success is judged. Record delegated decisions as agent authority rather than inventing answers.

Stop when the strategic contract is complete enough for a fresh implementation agent to identify open decisions and propose a plan. Do not interview for slices, task order, branch names, or issue structure in strategic mode.

### 5. Research decision-shaping unknowns

Research standards, libraries, external contracts, licenses, or technical feasibility when they could change architecture or acceptance. Prefer current official and primary sources. Distinguish verified facts, inferences, assumptions, and unresolved gates. Record only conclusions and provenance that future agents cannot cheaply rediscover; do not paste a research diary into the pack.

### 6. Select the document set

Choose documents from `references/doc-catalog.md`. Every pack needs a stable strategic contract and final acceptance. Add conditional documents only when their content earns a separate home. In strategic mode, do not generate `tasks.md`, slice tables, milestone plans, or issue backlogs.

Filenames have no numeric prefixes. State reading order once in the root `AGENTS.md` or the repository's existing navigation document.

### 7. Copy and fill static assets

For a greenfield pack, copy:

- `assets/CLAUDE.md` to the repository root;
- `assets/engineering/code-quality.md` to `docs/engineering/`;
- `assets/engineering/workflow.md` to `docs/engineering/`.

For a Python stack, fill the tooling from [`assets/engineering/python.md`](assets/engineering/python.md#gate-and-ci-report-setup) instead of copying that file: its gate commands go character-identical into the `AGENTS.md` definition of done and `docs/acceptance.md`, and its settings, gate commands, and CI report steps into `workflow.md`'s CI specifics, for the CI bootstrap unit to install. For a stack with no language pack, ask in the interview for a formatter, linter, type checker, test runner, and coverage tool, and fill the same places from the answers.

Ensure the repository has a `.gitignore` covering the Windows, macOS, Linux, VS Code, and JetBrains templates plus the stack's template names. Use the `gitignore` skill when it is installed. Otherwise fetch `https://www.toptal.com/developers/gitignore/api/windows,macos,linux,visualstudiocode,jetbrains+all,<stack>` and write it ahead of any existing rules so custom exceptions keep last-match precedence; confirm every requested template's `### Name ###` header appears in the response, since the defaults contribute rules even when a stack name is unknown, and check unfamiliar names against `https://www.toptal.com/developers/gitignore/api/list?format=lines` first. Project-specific paths are plain lines appended directly.

For a completed-pack transition, copy `assets/templates/archive-README-template.md` into the archive as `README.md`, then resolve every placeholder and template comment from repository evidence.

Resolve the marked `<!-- PROJECT-FILL … -->` blocks from user decisions and discovered repository facts, and follow explicit template deletion instructions such as removing the inactive delivery topologies. Preserve the remaining static governance text. The workflow asset establishes the strategic-to-tactical handoff, the refactor-before-handoff gate, and company-wide PR/CI/review rules; it governs how later tactical units ship without predefining those units. For a feature pack, audit the repository's existing workflow and code-quality governance for an equivalent refactor-before-handoff requirement and reference that authority; if it is missing, flag the gap and offer a constitution update rather than duplicating governance in feature documents.

### 8. Draft the strategic documents

Use the templates in `assets/templates/` where available and follow `references/writing-rules.md`. Prioritize:

1. Complete and bounded outcomes over implementation choreography.
2. Non-negotiables, architecture seams, and contracts over discoverable framework detail.
3. Research conclusions, open gates, risks, and causal dependencies over speculative design.
4. A broad suggested implementation approach, with rationale and explicit permission to revise it, over a prescribed sequence.
5. Exact final acceptance and verification over per-task checklists.
6. Illustrative guidance over mandated code shapes; the implementation agent owns the how.

For nontrivial work, recommend a short high-level order of capability areas or decision gates. Explain why the order is likely to reduce risk or rework. Label it **suggested, not required** and instruct the implementation agent to revise it when repository reality, test feedback, or unforeseen issues justify a better plan. State hard ordering only when one decision truly cannot be valid before another, and distinguish that constraint from the advisory sequence. Never expand the suggestion into slices, execution-sized tasks, issues, branches, or PRs.

### 9. Audit the pack

Run `references/audit-checklist.md`: cold-read integrity, reference integrity, cross-document consistency, scope-to-acceptance coverage, research/risk coverage, and the strategic/tactical boundary. Treat a failed item as a pack defect.

For an existing repository whose stack has a language pack, also measure its CI and config against the pack's gates and propose how to close the gap, following `references/retrofit.md`.

If tactical planning was explicitly requested, audit the strategic pack first, then audit the separate execution addendum for traceability. Never let a task plan redefine scope or final acceptance.

### 10. Deliver the handoff

Present the file tree, research performed, inferred assumptions, unresolved gates, and decisions the user should make before implementation. State explicitly that the next implementation lead should cold-read the pack and repository, propose only the single best next slice, and obtain the user's agreement before creating that slice's plan, GitHub issues, branches, or code. The high-level slice plan should remain durable history while GitHub issues own checklists and WIP. The lead should delegate bounded code work using the least expensive capable model and effort while retaining plan, issue, integration, and verification ownership, and should treat each passing draft as unfinished until the workflow's refactor-before-handoff gate and its receipt are complete.

## Hard rules

- **Strategic by default.** A high-level suggested implementation order is allowed and expected for nontrivial work, but it must be advisory. Do not emit execution-sized tasks, slices, milestone/story hierarchies, PR plans, branch plans, or GitHub issues unless explicitly requested.
- **Complete does not mean pre-decomposed.** Cover the full intended capability, constraints, research, risks, dependencies, and final acceptance without deciding the tactical work breakdown.
- **Separate constraints from suggestions.** Record hard causal dependencies as facts. Present broader sequencing only as a rationale-backed recommendation the implementation agent may change.
- **Final acceptance stays stable.** Keep project- or feature-level acceptance separate from optional per-slice criteria.
- **Governance is not decomposition.** Preserve mandatory CI, review, human-to-main merge authority, and the selected delivery topology without deciding feature slices or naming future PRs.
- **A passing draft is not handoff-ready.** Generated governance must require, for every tactical delivery unit, a distinct post-implementation refactor/design pass against the repository's code-quality rules; a fresh-context read-only design review separate from author self-review and from PR review; focused then complete verification after structural edits; package and artifact checks when packages move; and a recorded refactor and handoff receipt before PR readiness. Keep it governance: no file-size limits, mandated abstractions, or prescribed refactors, and do not ask the user whether ordinary refactoring should occur.
- **Three topologies, one active.** Direct PRs to `main`, a feature spine with leaf PRs, or a dependency-ordered PR stack. The human chooses; the generated workflow keeps exactly one. A stack is human-merged bottom-up, is not a spine, and grants agents no merge authority to `main`; when it is selected, record the merge strategy, stack-advancement method, force-push policy, and who may retarget PRs.
- **Review precedence is stable.** Prefer GitHub Copilot review when available, fall back to `pr-review`, then delegate a fresh bounded review sub-agent. Author self-review does not satisfy the independent gate. Retain the clean-HEAD address/reply/resolve loop regardless of reviewer.
- **Rolling implementation handoff.** The implementation lead plans, approves, and executes one slice at a time. It keeps the slice plan stable, tracks work in linked GitHub issues, and selects the least expensive capable model and effort for each bounded execution assignment.
- **Human physically merges to `main`.** Agents may prepare a reviewed green PR but never merge, auto-merge, queue, automate, delegate, or push directly to `main`. Broad instructions to finish or integrate do not transfer this authority.
- **One active entry point.** After a completed-pack transition, root navigation must lead to the roadmap or current feature pack. Completed specs are clearly historical and never silently remain co-equal instructions.
- **Archive by role, not filename.** Move completed strategic and execution records; keep constitution and genuinely living references active. Reconcile acceptance before declaring a pack completed, and never mark missing evidence complete.
- **Cold-read ready.** Assume no shared conversation history. Include no references to unrelated projects, people, employers, or repositories.
- **No new personal names.** Do not write the operator's name, handle, or email into generated text. Refer to roles ("the maintainer", "the implementation lead") or omit attribution; Git author metadata and GitHub login are the only attribution. Leave names already present in the target repository as they are. Exceptions: the user asked to be named in this request, or a required owner or contact field has no role that fits.
- **No stale-by-design docs.** Docs record decisions, contracts, and rationale; tasks, status, and tracking links are tracker data. Do not write placeholder cells such as `TBD` or a URL to fill later, working or definition-of-done checklists, or tables that mirror issue or PR state into generated docs; if a value is unknown at write time, the row does not exist. State final acceptance as stable product-level outcomes and point to the tracker with at most one link.
- **No numeric filename prefixes.** Put reading order in one navigation document.
- **Portable core.** Keep agent-specific helpers optional and provide a self-contained fallback.
- **Never invent facts.** Source repository facts, research claims, tool availability, and constraints; otherwise mark them as an explicit assumption or unresolved user decision.
