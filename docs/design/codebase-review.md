# Design: whole-codebase quality review

Status: draft. Standards v0 is on this branch in `plugins/build-pack/skills/create-build-pack/assets/engineering/`. The pilot target is an internal Python service, reviewed at a frozen commit once its feature work ends. Pilot-specific facts and findings are kept privately, outside this repo, because this repo is public.

This page answers one question: what shape should a reusable, repeatable whole-repository code-quality review take, so it runs on any Python or JS/TS repo and its output turns into a small set of fixable themes? The short answer is one orchestrator skill, one reviewer agent, a standards file with stable rule IDs, one finding schema, and a mechanical layer that runs before any reader looks at code. The review is read-only. It ends at a triage report. Fixes and tooling changes are separate, human-approved steps. Creating tickets is not part of the review at all: the user and agent decide that afterwards with their own tools.

## Decisions

All decisions below are agreed. Open items are listed after the table.

| # | Decision | Agreed | Alternative and its cost |
| --- | --- | --- | --- |
| 1 | Where the skill lives | Inside `build-pack`, as a fourth skill | A new plugin. It cannot read `build-pack` files, because installed plugins cannot reference sibling directories (`AGENTS.md`), so it must bundle its own copy of the standards and the reviewer. Two copies drift unless `scripts/validate.py` checks they match. |
| 2 | Which standards the review applies | Local first: the target repo's own standards, then the bundled language pack (`python.md`), then the bundled core. Local means `docs/engineering/code-quality.md` in a build-pack repo; in any other repo, `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, any style guide, and the lint and type-check configs. Where a local rule contradicts a core rule, the local one wins only when its stated reason is a concrete constraint that still holds, and the report names the conflict once instead of filing a finding per occurrence. Otherwise the rule itself is the finding. A repo with no local standards gets the bundled ones, and the report says so. | Bundled core only. Simpler, but it ignores a repo's project rules (`P-*`), which carry much of the value. |
| 3 | Rule identity | Mnemonic IDs on the existing bullets (`D-SRP`, `C-TODO`) | Numbered IDs (`CQ-014`). Stable but unreadable in a finding, and renumbering breaks old ledgers. |
| 4 | Finding format | Extend `pr-finder`'s fields, shared by `pr-finder`, `design-reviewer`, and the new `codebase-reviewer` | A fourth format. The repo already has two: `pr-finder` fields and the `design-reviewer` receipt line. |
| 5 | Ledger of accepted findings | One `docs/engineering/review-ledger.md` table in the target repo, with columns `rule_id`, `path`, `symbol`, `reason`, `accepted`. A finding matches an entry on `rule_id` + `path` + enclosing symbol, not line numbers, which move. | No ledger. Every rerun resurrects findings the team already accepted, the failure `pr-review` Phase 4 dedupes against. |
| 6 | Scope | Report only. No fixes, no config changes. Ticket creation is permanently out of scope. | — |
| 7 | Security and correctness | Out of scope. Point to `pr-review` and `claude-security`. | Add those lenses. They double the cost and duplicate tools that already exist. |
| 8 | Reviewer agent | A sibling `codebase-reviewer` agent. The checklist moves out of `design-reviewer` into the standards file, so neither agent duplicates it. | A mode parameter on `design-reviewer`. One agent, but two input contracts in one prompt, and it stops today when no changed-file list is given. |
| 9 | Uncle Bob vs. Arjan tie-breaks | `D-ABS` (Uncle Bob), `C-SMALL` (length is a smell, never a finding alone), `D-FUNC` (functions unless state or a Protocol) | Leave them to reviewer judgment. Reviewers then contradict each other. |

Open until the pilot: partition size, the lens set, whether `import-linter` replaces hand-written import tests. Open until after the pilot: the ratchet mechanism per tool, how `create-build-pack` copies the language pack into generated packs (the core's reference to a language pack is conditional, so nothing dangles meanwhile), the TS tool picks, and where shared standards files live inside `build-pack` (see [Later](#later-changes-to-build-pack)).

## How the parts fit

```text
codebase-review (skill, orchestrator)
  0  scope: freeze SHA, read AGENTS.md family and standards, pick effort
  1  mechanical baseline: run the language pack's tools in report-only mode
  2  map: size, churn, complexity, coverage -> hotspot rank
  3  partition: packages (vertical); hotspot rank sets each package's context depth
  4  fan out: one codebase-reviewer agent per partition, plus one cross, findings in the schema
  5  verify: skeptic agent per module-family batch, CONFIRMED, KILLED or DECISION
  6  consolidate: dedupe, drop ledger matches, cluster into themes
  7  report: themes with proposed outcome, coverage receipt
     STOP. The user and agent decide what becomes a task.
```

Steps 4 to 6 copy `pr-review`'s pipeline on purpose: parallel blind finders, then dedupe, then adversarial verification. Two `pr-review` lessons carry over. Its measured runs found nothing after round 1 that survived verification, so the review runs one round; the pilot rechecks this. On harnesses without plugin agents, the orchestrator seeds a generic subagent with the agent body. On a harness with no subagents at all, the orchestrator reviews partitions one at a time in its own context and says so in the receipt.

## Standards and rule IDs

The `code-quality.md` asset was already one spine of Uncle Bob and ArjanCodes in neutral language, so v0 adds IDs to the rules it had rather than writing a new taxonomy. Prefixes: `D` design, `C` clean code, `T` testing, `P` project-specific (each repo writes its own). The core stays language-neutral. Each language pack maps rule IDs to the tools and config that enforce them, so "enforced by" lives in the pack, not the core.

v0 makes three more changes to the asset. It names the third moment: a whole-codebase review reads all the code and changes none of it, so citing the rules there does not break "only when you touch the code". It settles the tie-breaks in decision 9. And `D-ABS` replaces a contradiction: the asset said "depend on interfaces", while `design-reviewer` flagged "abstractions with one implementation".

The `D-ABS` decision: a test double counts as a second implementation, so every IO edge gets a Protocol. A Protocol is also right when a second implementation is foreseen but not built, because it makes the second one cheap and improves the design now. The bar that stops a Protocol on every class: you can name the second implementation, and the name goes in the Protocol's docstring. `design-reviewer`'s check changes to "a Protocol with no IO edge and no named second implementation".

## Finding schema

One record per finding, shared by `pr-finder`, `design-reviewer`, and `codebase-reviewer`. It is `pr-finder`'s fields without `side` (whole-repo reviews have no diff side), plus `rule_id` and `effort`.

| Field | Content |
| --- | --- |
| `path`, `start_line..line`, `symbol` | Location; `symbol` is the enclosing function, class, or module, so ledger matches survive line moves |
| `rule_id` | A standards ID, or `UNLISTED` when no rule covers it. Clusters of `UNLISTED` are candidate new rules. |
| `lens` | Which lens found it |
| `severity` | `Blocking`, `Issue`, `Suggestion`, `Nit` (same labels as `pr-review`) |
| `claim`, `evidence` | What is wrong, and the code that shows it |
| `suggested_fix` | Concrete change |
| `effort` | `S` (under an hour), `M` (under a day), `L` (more) |
| `verdict` | Added in step 5: `CONFIRMED` with evidence, or `KILLED` |

`pr-review` uses a verifier verdict, not reviewer confidence, so the schema has no `confidence` field. `Blocking` cannot mean "blocks the merge" when there is no merge, so here it means "causes defects now, breaks a non-negotiable, or blocks planned work." `Nit` findings that recur are candidates for a lint rule.

## Tests

Agent-built repos over-build tests; test trees at twice the size of the source are common. The ratio alone proves nothing; what matters is what each test catches. The review treats test bloat as a smell the tests lens hunts, and v0 adds `T-*` rules that say how much testing is enough: the happy path, each boundary and safety-check failure once, and one regression test per real bug. The full set is in the asset.

`T-TREE` asks for a test tree that mirrors the source tree in Python, or tests beside their source in JS/TS (to verify). Agents tend to build one flat test directory instead. A mirrored tree lets each directory's `conftest.py` hold the fixtures for that path, instead of one root `conftest.py` holding everything. It also lets the review pair each source partition with its tests, so one reviewer sees the code and the tests that cover it.

The tests lens hunts the smells these rules name: per-function tests, mock-call assertions, copied setup, library tests, tests that cannot fail, and the same safety-check test repeated in each caller's test file.

Opinion about which tests matter needs a measurement behind it. Coverage shows what runs. Mutation testing shows which tests matter: a test that kills no mutant the other tests miss is a deletion candidate. The tools are `mutmut` (Python) and Stryker (JS/TS). Mutation testing is slow, so the review runs it on hotspot partitions only, in report-only mode.

## Partitioning and budget

The partition unit is a package or directory of at most about 2,000 lines. A reviewer judging cohesion needs the whole package, so this is larger than `pr-review`'s 400-line chunk. The pilot measures whether recall drops at this size.

The review uses three lenses. A source lens covers `D-*`, `C-*`, error handling and `P-*` rules. A tests lens runs on test partitions only, for problems inside their files. A cross-cutting consistency and duplication lens runs once over the whole repo with the `jscpd` output and the test inventory as input, and owns repo-wide test themes. The pilot first split the source lens into design and unit lenses on the top third of partitions; on the highest-ranked partition, 3 of the unit reviewer's 5 findings repeated the design reviewer's, so they were merged. Hotspot rank now sets depth through context: the top third of source partitions get their callers and covering tests listed for the reviewer to read. The next pilot compares confirmed findings per tier; if hotspots show no lift, rank only orders the work and picks the mutation-testing targets.

For a service with about 11,000 source lines and a test tree about 1.7 times that, this gives about 15 partitions and roughly 16 reviewer calls (one per partition, after batching small ones, plus one cross) and 7 to 10 verifier calls. Chunking at 400 lines with 4 to 7 lenses would need 100 to 190 calls.

## Mechanical layer

People should not spend review time on what a tool finds. The mechanical layer runs first, in one of two modes. Report-only runs the tools with no config or lockfile change, pulling missing tools ad hoc (`uv run --with pytest-cov`, `npx`), and feeds the output to steps 2 to 4. Gate adopts the tools in CI, which changes the target repo's config and needs approval. A review only ever uses report-only mode. Adopting gates is a follow-up PR the triage report can propose.

The table is a design snapshot; `python.md` is the source of truth for Python commands and modes.

| Category | Python | JS/TS (to verify) |
| --- | --- | --- |
| Format | `ruff format` | `prettier` |
| Core lint | ruff `E F I B UP SIM` | `eslint` with `typescript-eslint` |
| Complexity (gate) and size (report only: length is a smell) | ruff `C90`; `PLR0912`, `PLR0913`, `PLR0915` | `eslint` `complexity`, `max-params` |
| Types | `pyright` standard with `strict = ["src"]` | `tsc --strict` |
| TODO and commented-out code | ruff `FIX`, `TD`, `ERA` | `eslint` `no-warning-comments` |
| Dead code and unused dependencies | `vulture`, `deptry` | `knip` |
| Duplication | `jscpd` | `jscpd` |
| Dependency direction | `import-linter` | `dependency-cruiser` |
| Coverage (report only: a gate pushes agents to add tests) | `pytest-cov` | `vitest --coverage` |
| Mutation (hotspots only) | `mutmut` | Stryker |
| Churn and hotspots | `git log` script | Same |

Keep hand-written boundary tests that enforce a semantic rule an import linter cannot express, such as "only one module sends non-GET HTTP to this API".

Retrofitting a repo with existing violations needs a ratchet. Record today's violations as a baseline and gate only new ones, then shrink the baseline. The mechanism differs per tool and is not settled. `ruff --add-noqa` adds per-line suppressions, which repos that require a reason on every `noqa` reject. A shrinking `per-file-ignores` list is the likely alternative for ruff. `pyright` and coverage need their own answer.

## Later: changes to build-pack

The language pack is the seam the next `build-pack` change uses. `create-build-pack` copies it so a new pack's definition of done includes the gates from day one. A retrofit path reads it to audit an existing repo, then proposes a config PR with a ratchet; it most likely extends `create-build-pack`'s existing audit mode. `codebase-review` reads it for step 1. Three skills then read the standards files, so they may belong at the plugin root rather than inside `create-build-pack/assets/`; decide when the review skill is written.

Follow-ups for later PRs:

- `create-build-pack` copies the language pack for the repo's language and fills the `P-*` IDs.
- `design-reviewer` and `pr-finder` cite `rule_id`, and `design-reviewer`'s single-implementation check changes per `D-ABS`.
- The workflow asset's design-pass checklist points at the rule IDs instead of restating them.
- `pr-review` cites rule IDs by reading the installed `build-pack` plugin's standards when it can find them, and falls back to its current behavior when `build-pack` is missing. `AGENTS.md` discourages cross-plugin references, so this is an optional read, never a dependency.

## Pilot, then encode

The pilot kit is drafted as the skill itself (`plugins/build-pack/skills/codebase-review/`, agent `codebase-reviewer`), so the pilot tests the real prompts.

1. Freeze the pilot repo's SHA when its feature work merges.
2. Run the process by hand at that SHA, using the schema and budget above.
3. Review the pilot. Did the schema capture what mattered? Did the 2,000-line partition hold recall? Were the lenses right?
4. Revise the skill with `skill-creator`. The pilot's verified findings become the eval's expected output, kept in a private location, not here.
5. Run it on a TS repo before calling the skill language-agnostic.
