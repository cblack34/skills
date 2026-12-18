# Codebase review: <repository> at <short SHA>

<Two or three sentences: how many themes, how many are Fix, and the single most important one.>

## Themes

| # | Theme | Rule IDs | Severity | Findings | Outcome | Effort |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | <one-line description> | `D-SRP` | Issue | <n> | Fix | M |

### 1. <Theme>

<What is wrong, why it matters under the cited rule, and where it shows up first.>

- `<path:line>`: <claim>. Fix: <suggested fix>.

Outcome: <Fix: first files to change | Codify: tool setting or rule text | Accept: proposed ledger entry | Watch: what would change the call>.

## Questions for the maintainer

- <`DECISION` verdict: the claim, the requirement it depends on, and the choice to make>.

## Conflicts between local and core rules

- <local rule> vs `<core ID>`: <the local rule's stated reason, whether it still holds, and which should change>.

## Standards used

- Local: <files read, or "none found">.
- Rule-ID mapping for local rules: <local rule → ID>.
- Language pack and core: build-pack <version>.

## Coverage

- Commit: <full SHA>. Partitions: <n source, n test>. Lenses: <per partition>.
- Tools run: <tool: ran | skipped, reason>.
- Files not reviewed: <path: reason, or "none">.
- Unverified candidates: <`path:line` (rule): claim, for each Nit and each candidate of a batch that failed twice, or "none">.

## Appendix: pilot log

| Measure | Value |
| --- | --- |
| Reviewer calls | |
| Verifier calls | <n, batch sizes> |
| Unverified (Nits, failed batches) | |
| Confirmed findings per tier | <hotspot partitions: n, of which n relied on a context path; other partitions: n> |
| Findings / killed, per lens | |
| Wall time | |
| Partitions a reviewer could not finish | |
