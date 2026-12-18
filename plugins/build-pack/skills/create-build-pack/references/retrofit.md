# Retrofit an existing repository to the gates

Use this during an audit of an existing repository whose stack has a language pack. It brings the repository's CI and config up to the pack's Gate and CI report rows without one large change. It writes governance, not code: the catch-up work is planned and shipped by the implementation lead like any other slice.

## 1. Measure the gap

Run each Gate and CI report tool from the language pack against the repository at its current `main`, in a scratch copy, with the pack's settings applied. Record, per tool: the repository's current setting, the pack's setting, and the violation count with the files that hold them. Record also how CI runs it: blocking, non-blocking (`continue-on-error`), or not at all. A tool is not a gap only when it is configured at least as strictly as the pack and CI runs it in the pack's mode; matching settings alone do not make a gate. A repository rule that is stricter than or extends the pack (an extra ruff rule, a banned import) stays.

## 2. Decide fix or ratchet, per tool

- **Fix:** the violations fit one reviewable PR. Turn the gate on and fix them in that PR. This is the default.
- **Ratchet:** they do not. Record today's violations as a baseline the gate allows, gate everything new, and shrink the baseline in later PRs. The language pack names each tool's ratchet; for Python see [`python.md`](../assets/engineering/python.md#ratchets).
- **CI report** steps need neither: they are additive and never block. Settle what the first run will flag (an unused-dependency hit, for example) so the step is not noisy from day one.

## 3. Write it into the pack

- **Gap table** in the audit result: tool, current, target, violations, fix or ratchet.
- **`workflow.md`, CI specifics:** for each ratcheted gate, the target setting, today's baseline (where it lives and its size), and the rule that the baseline may only shrink.
- **`AGENTS.md`, Ask first:** add "loosening a gate baseline or adding a new entry to one".
- **Definition of done:** usually unchanged when the settings live in config. If a command changes, change it character-identically everywhere.

Moving a tool from Report to Gate or CI report stays the human's decision; present the gap table and let the user choose which rows to adopt. Note in the audit result when a CI report step has never run in this repository's CI.
