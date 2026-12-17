# Code quality

Write code a strict senior engineer would approve on the first read. Two named foundations, treated as
**one spine** (they overlap ~80%, so don't juggle multiple vocabularies): **Robert C. Martin** (Clean
Code, SOLID, Clean Architecture) and **ArjanCodes** (cohesion/coupling, program-to-abstractions,
composition over inheritance, separate creation from use, data-first, simplicity/YAGNI). Where the two
disagree, the rule below says which one wins. Apply as judgment tools **only when you touch the code** —
one focused change at a time, never a big-bang refactor of code you did not touch.

These rules apply at three moments: continuous cleanup while you write; the mandatory
refactor-before-handoff pass in [`workflow.md`](workflow.md), which reviews a delivery unit's complete
changed surface once its behavior passes; and a scheduled whole-codebase review, which reads all the
code, changes none of it, and reports findings for the team to triage. Passing tests end the first
moment; they do not skip the second.

Every rule has a stable ID. Cite it in review findings and receipts (`D-SRP`, `T-HAPPY`). Where a
language pack exists for this repo's stack (for example `python.md`), it maps IDs to the linters and
checks that enforce them. Skip any finding a configured tool already reports.

## Design (module / type level)

- **`D-SRP` High cohesion, one reason to change:** a module/component/function does one job. If you can
  extract another well-named function, it was doing more than one thing.
- **`D-ABS` Depend on abstractions at the seams** (DIP): inject external dependencies (clock, storage,
  logger, network) behind an interface/Protocol so they can be swapped and tested. A test double counts
  as the second implementation, so every IO edge gets one. Also add one where a second implementation
  is foreseen but not built; name it in the interface's docstring. An interface with no IO edge and no
  named second implementation is speculative: depend on the concrete type. (Uncle Bob wins here.)
- **`D-OCP` Open for extension, not modification:** adding a variant should touch a known, small set of
  places the compiler or type-checker can flag — never a scattered hunt. Reach for runtime registries
  only for genuinely open-ended, plugin-style extension points.
- **`D-COMP` Composition over inheritance.**
- **`D-CREATE` Separate creation from use:** build objects in one spot, use them elsewhere.
- **`D-DATA` Data-first:** a single in-memory source of truth, with UI and derived values computed
  from it.
- **`D-FUNC` Functions before classes:** use module-level functions unless there is state to hold or an
  interface to implement. (Arjan wins here.)
- **`D-EDGE` Dependency rule / IO at the edges:** pure domain logic imports no UI, framework, or IO code;
  side effects (storage, clock, network, DOM) live in a thin outer ring. This is what makes the fast
  unit-test self-check possible.

## Clean code (unit level)

- **`C-NAME`** Intention-revealing names that encode the domain **and** unit where units exist
  (`widthInches`, `isRetryEnabled`); booleans read as questions.
- **`C-SMALL`** Small functions that do one thing at one level of abstraction. Length is a smell that
  calls for a look, never a finding by itself; the finding is mixed responsibilities or mixed levels of
  abstraction. (Arjan wins here.)
- **`C-PARAMS`** Few params; group data clumps into typed objects.
- **`C-CQS`** Queries return and don't mutate; commands mutate and return nothing meaningful.
- **`C-DRY`** One home per concept.
- **`C-WHY`** Comments explain **why**, not what — refactor confusing code instead of narrating it.
- **`C-TODO`** No `TODO`/`FIXME` comments: open the issue and reference its key, or leave the comment out.
- **`C-DEAD`** Delete dead and commented-out code.
- **`C-YAGNI`** Don't add generality for a hypothetical second case (`D-ABS` sets the bar for interfaces).

## Project-specific rules (these earn their place)

<!-- PROJECT-FILL: project rules
Replace this block with the 3–8 rules specific to THIS project: boundary/seam rules, framework
gotchas (cleanup requirements, state-management rules), type-system policies (e.g., no `any` /
unchecked casts), and validation-at-the-boundary rules. Give each rule a `P-<slug>` ID. Each rule: one
line of what + one line of why or the enforcing command. Pair every "don't" with its "do". Delete this
comment.
-->

## Smells to hunt (in self-review)

- **Universal:** long function, God component / large class, duplicated code, primitive obsession,
  long parameter list / data clumps, feature envy, shotgun surgery (one change touching many files →
  centralize the knowledge), message chains (walking `a.b.c.d` instead of asking the source of truth),
  unclear names, dead / speculative code. A smell is a reason to look; cite the rule it breaks.

<!-- PROJECT-FILL: project smells (optional)
Add one bullet of stack-specific smells if the stack has notorious ones (e.g., for React: prop
drilling, deriving state in an effect, missing effect cleanup). Otherwise delete this comment and
keep only the universal bullet.
-->

## Testing

Unit-test the **pure logic** where it pays off — domain rules, conversions, serialization round-trips,
validation. The final acceptance doc remains the definition of done even when the tactical plan
changes. Verify UI and feel by running the app, not by building heavy component-test scaffolding. If
something is hard to test, that's a design smell — fix the coupling, don't test around it.

- **`T-HAPPY`** Test the happy path through the public interface, plus each boundary and safety-check
  failure once, plus one regression test per real bug. Stop there.
- **`T-BEHAVIOR`** One test per behavior, not per function. Assert on results, not on mock calls.
- **`T-FAKE`** Prefer real objects and fakes behind an interface (`D-ABS`) over mocking internals.
- **`T-LIB`** Use the test framework: fixtures, parametrization, and shared setup files instead of
  copied setup.
- **`T-NOLIB`** Test the rules you declared, not the library's own behavior. A field declared
  `gt=3, lt=50` is a business rule: test its edges (3 and 50 rejected, 4 and 49 accepted) in one
  parametrized test. A schema library rejecting a string for an integer field is its own job.
- **`T-ONCE`** Test shared logic once, where it lives, not again in every caller's tests.
- **`T-TREE`** Find a test from its source path: the test tree mirrors the source tree, or tests sit
  beside their source where that is the stack's convention. Never one flat test directory.
