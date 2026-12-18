---
name: codebase-review
description: "Run a read-only whole-codebase code-quality review of a Python repository against its own standards and the build-pack core rules. Runs the mechanical tools in report mode, ranks hotspots, fans out lens reviewers over package partitions, adversarially verifies every finding, and writes one themed triage report. Use only when the human explicitly invokes this skill or asks for a whole-codebase or full-repo quality review. Never edits code, changes config, commits, or creates tickets."
disable-model-invocation: true
---

# Codebase review

A read-only review of a whole repository against its code-quality standards. It ends at one triage report of themes. The user and agent decide afterwards what becomes a task; this skill never creates tickets, fixes code, changes config, or commits.

Status: pilot draft. Python only. Record the pilot measurements in the report template's appendix so the next version can tune partition size, lenses, and budget.

## Inputs

- **Repository:** an absolute path to a git repository, or to a subdirectory of one. The review reads committed files only and never touches the working tree.
- **Commit:** the SHA to review, default `HEAD`. Record it in the report.
- **Output directory:** a scratch directory outside the repository for tool output and the report. Never write into the repository.

## Standards, local first

Read the standards in this order. A later source fills gaps; it overrides an earlier one only as the conflict rule below allows.

1. The repository's own rules: `AGENTS.md` family, `CLAUDE.md`, `CONTRIBUTING.md`, `docs/engineering/code-quality.md` or any style guide, and the lint and type-check configs.
2. The language pack: [`../create-build-pack/assets/engineering/python.md`](../create-build-pack/assets/engineering/python.md).
3. The core rules: [`../create-build-pack/assets/engineering/code-quality.md`](../create-build-pack/assets/engineering/code-quality.md).

Where a local rule has no ID, map it to the core ID it instantiates or give it a `P-<slug>` ID, and list the mapping in the report. When a local rule contradicts a core rule, check the local rule's stated reason. If it is a concrete constraint that still holds, the local rule wins and the clash is reported once as a `CONFLICT`. If it has no reason, or the reason no longer holds, the rule itself is the finding. Report it as a theme whose fix is to change the rule, and let the maintainer decide. If the repository has no local standards, say so in the report.

Read `docs/engineering/review-ledger.md` if it exists. Its entries are accepted findings: columns `rule_id`, `path`, `symbol`, `reason`, `accepted`. Ledger paths are relative to the repository root; for a subdirectory review, prefix finding paths with that subdirectory before matching or proposing an entry.

## 1. Mechanical baseline

Export every tracked file at the commit into a throwaway snapshot, using a scratch index so the repository's own index and working tree are untouched (`git archive` would drop `export-ignore` paths):

```bash
mkdir -p "$OUT/snapshot"
TOP=$(git -C "$REPO" rev-parse --show-toplevel)
ROOT="$OUT/snapshot/$(git -C "$REPO" rev-parse --show-prefix)"
GIT_INDEX_FILE="$OUT/index" git -C "$TOP" read-tree "$SHA"
GIT_INDEX_FILE="$OUT/index" git -C "$TOP" --work-tree="$OUT/snapshot" checkout-index -a
```

The snapshot holds the whole repository; `$ROOT` is the reviewed tree inside it, which is `$OUT/snapshot` itself unless the input was a subdirectory. (Do not name the snapshot `src`: it collides with a repository's own `src/` layout and confuses reviewers.) From here on read only the snapshot, never the repository: the local standards from `$ROOT` and its ancestors up to `$OUT/snapshot`, and the ledger from `$OUT/snapshot`. Run the report-mode commands in the language pack ([`python.md`](../create-build-pack/assets/engineering/python.md#report-mode-commands)) from `$ROOT`, writing output to the output directory, so virtualenvs, caches, and bytecode land there and only committed files are scanned. Change nothing in the repository. Skip a tool that fails to run and record why. Run `mutmut` only on the top three source partitions after step 2, and only in a scratch copy of the snapshot, as the language pack describes, because it needs a `[tool.mutmut]` config and writes a `mutants/` directory. Tool output is input to the reviewers; it is not itself a finding list. A tool-reported problem becomes a finding only when it shows a pattern a rule names, such as duplication that crosses modules.

## 2. Map hotspots and partitions

```bash
python3 "<skill dir>/scripts/map_repo.py" "$REPO" --rev "$SHA" --src "$ROOT" --max-lines 2000 > "$OUT/partitions.json"
```

It reads history from the repository at the SHA and line counts from the snapshot. It groups tracked source files by directory into partitions of about `--max-lines` lines (a single larger file stays whole), separates source from tests, and ranks each kind by lines times commits in the last 12 months (`rank_in_kind`).

## 3. Assign lenses

| Lens | Covers | Runs on |
| --- | --- | --- |
| `source` | `D-*`, `C-*`, error handling, `P-*` rules | Source partitions |
| `tests` | `T-*`, for problems inside the partition's files | Test partitions |
| `cross` | Duplication and inconsistency across modules; `C-DRY`, `T-ONCE`, `T-TREE` | Once, whole repository, with the `jscpd` output, the partition list, and `test-inventory.txt`, so repeated tests across files are visible. The reviewer opens only the files those outputs cite, in full, and lists exactly those in Coverage |

Give each partition one reviewer. (Separate design and unit reviewers on the same partition duplicated most of each other's findings.) Batch partitions under a quarter of `--max-lines` into one reviewer, up to `--max-lines` in total, never mixing languages in a batch. Test-partition reviewers report problems inside their files only; repo-wide test themes (a flat test tree, shared fixtures copied between files, the same test repeated across files) belong to `cross`, which sees the whole inventory. When the test tree mirrors the source tree, give a test partition's reviewer the paths of the source it covers; when it is flat, skip that.

Hotspot rank sets depth through context, not extra reviewers. For the top `ceil(n/3)` source partitions by `rank_in_kind` (at least one), grep the snapshot for the callers of the partition's modules and the tests that import them, and list up to 15 of those paths in the reviewer's prompt as context to read. Test partitions get no tiering. Rank also picks the `mutmut` targets.

## 4. Fan out reviewers

Spawn the reviewers in parallel, each blind to the others. Reviewer precedence:

1. This plugin's `codebase-reviewer` agent (`build-pack:codebase-reviewer` in Claude Code).
2. Otherwise a fresh read-only subagent whose instructions are the body of `agents/codebase-reviewer.md` at the plugin root.
3. Otherwise review the partitions one at a time in this context, and state that in the report.

Write one shared context file, `$OUT/prefix.md`, and start every reviewer prompt with an instruction to read it first. It holds the snapshot path `$ROOT` as the code root (reviewers and skeptics read code only there, never in the original checkout) and the SHA, the standards in precedence order with the local-to-core ID mapping, the ledger, a per-file summary of the tool output (counts by rule and file), and the path of the output directory so reviewers can grep the raw files. The prompt then gives the partition's file list, its lens, and for a hotspot its context paths; they are the only parts that vary. Wait for every reviewer to finish before step 5; if the harness runs them in the background, wait for each completion notice and do not end the turn while one is outstanding. Run one round only.

## 5. Verify

Drop candidates that duplicate another reviewer's finding (same file, overlapping lines, same rule) or match a ledger entry (same `rule_id`, `path`, and enclosing symbol). Do not verify `Nit` candidates; list them as unverified in the report. Group the rest by module family (one directory, or the tests for it) in batches of at most ten. Give each batch one skeptic subagent (sonnet, read-only) with this instruction:

> Try to refute each candidate. Read the cited code in full under `$ROOT`, not the excerpt. Check the claim against the cited rule's actual text and against the repository's local standards. Return `CONFIRMED` with the evidence, `KILLED` with the reason, or `DECISION` when the claim stands or falls on a requirement the maintainer owns (an acceptance criterion or a local rule whose reason may no longer hold); quote that requirement. Kill a claim because a requirement demands the pattern only when the requirement's text says so. When uncertain, kill it. A `Blocking` candidate needs the strongest evidence.

Keep `CONFIRMED` findings, and report each `DECISION` as a question for the maintainer. If a skeptic fails or runs out of turns, retry its batch once; if it fails again, report that batch's candidates as unverified, apart from the confirmed ones. Without subagents, apply the same instruction yourself, one batch at a time, and state in the report that verification was not independent. Count kills per lens for the report.

## 6. Consolidate into themes

Cluster confirmed findings into themes: the same rule broken the same way in several places is one theme, not many findings. Clusters of `UNLISTED` findings are candidate new rules. Give each theme one proposed outcome:

- **Fix:** worth changing; give the effort and the first files to change.
- **Codify:** a tool or rule would stop it recurring; name the tool setting or the rule text.
- **Accept:** the code is right for its context; propose the ledger entry.
- **Watch:** real but not worth acting on yet.

## 7. Report

Write the report from [`assets/report-template.md`](assets/report-template.md) to the output directory and give the user its path. Do not post it, commit it, or open tickets. Stop.

## Severity and pilot log

Severity labels and the finding fields are defined once, in `agents/codebase-reviewer.md`. The pilot measurements are defined once, in the report template's appendix; fill them in on every pilot run.

## Hard rules

- Read-only. No edits, config changes, lockfile changes, commits, pushes, posts, or tickets.
- Length alone is never a finding (`C-SMALL`).
- Never claim a tool, reviewer, or verifier ran when it did not.
- Write no person's name, handle, or email into the report.
