# Python language pack

Maps the rule IDs in [`code-quality.md`](code-quality.md) to the Python tools and settings that enforce
them. A rule a tool enforces needs no review finding: fix the tool output instead. Rules not listed here
are judgment rules.

Three modes. **Gate**: the tool runs in CI and the definition of done, and a failure blocks the merge.
**CI report**: the tool runs in CI and shows its result on the PR, but never blocks. **Report**: the tool
runs ad hoc (`uv run --with <tool> ...`) during a whole-codebase review only and changes no config.
Moving a tool to a stricter mode in an existing repo is a config change that needs approval; [`retrofit.md`](../../references/retrofit.md) describes how, with the [ratchets](#ratchets) below. A new
pack adopts the Gate and CI report rows from day one; see [Gate and CI report setup](#gate-and-ci-report-setup).

## Tools and rule IDs

| Rule IDs | Tool and setting | Mode |
| --- | --- | --- |
| Formatting | `ruff format` | Gate |
| Core lint | ruff `E`, `F`, `I`, `B`, `UP`, `SIM` | Gate |
| `C-SMALL` | ruff `C90` (cyclomatic complexity) | Gate |
| `C-SMALL`, `C-PARAMS` | ruff `PLR0912`, `PLR0913`, `PLR0915`. These count size, which is a smell, not a finding, so they never fail CI. | Report |
| `C-TODO` | ruff `FIX`. It flags every `TODO` and `FIXME`, so ruff's `TD` format rules add nothing. | Gate |
| `C-DEAD` | ruff `ERA001`, which can mistake a prose comment for code; suppress one with `# noqa: ERA001` and a reason. `vulture`, noisy on framework-registered names and pydantic fields. | Gate (ruff); report (`vulture`) |
| `D-EDGE` | `import-linter` `forbidden` contracts, or an AST import test. import-linter also catches indirect import chains, which a direct-import test misses. | Gate |
| Type safety | `pyright` with `typeCheckingMode = "standard"` and `strict = ["src"]`: strict on production code, standard on tests. In the two repos measured so far, untyped third-party libraries caused few strict errors; most came from the repo's own code: unannotated lambdas, empty literals, `Any` narrowing, and untyped `dict` handling (in one, 40 of 43 errors). For an untyped library, add its stubs package, or keep it behind one adapter module with a per-line ignore that gives the reason. In an existing repo, ratchet it; see [Ratchets](#ratchets). | Gate |
| Unused dependencies | `deptry` | CI report |
| `C-DRY` | `jscpd` | CI report |
| Coverage | `pytest-cov`, posted on the PR as before and after. Happy-path tests that cover each boundary and failure once usually reach about 80%, so expect that level; a drop points to untested behaviour. No `fail_under`: chasing a number past that level is how agents pad the suite, against `T-HAPPY`. | CI report |
| `T-HAPPY`, `T-ONCE` | `mutmut` 3.x on hotspot modules only; see [Mutation testing](#mutation-testing) | Report |
| `T-TREE` | pytest `--import-mode=importlib`, so mirrored test files can share basenames. Tests that import helper modules by bare name then need `pythonpath = ["tests"]` in `[tool.pytest.ini_options]`. | Gate |

## Gate and CI report setup

For a new Python pack. These settings and commands were smoke-tested on one repository; a project with no violations passes them as written. Pin every GitHub Action to a commit SHA.

```toml
[dependency-groups]
dev = ["ruff", "pyright", "pytest", "pytest-cov", "deptry"]

[tool.ruff.lint]
select = ["E", "F", "I", "B", "UP", "SIM", "C90", "FIX", "ERA001"]

[tool.ruff.lint.mccabe]
max-complexity = 10

[tool.pyright]
typeCheckingMode = "standard"
strict = ["src"]

[tool.pytest.ini_options]
addopts = ["--import-mode=importlib", "--cov=<package>", "--cov-report=term", "--cov-report=xml"]
pythonpath = ["tests"]
```

Gate commands, in this order. They are the definition of done, character-identical in `AGENTS.md`, `acceptance.md`, and CI:

```bash
uv sync --locked
uv run ruff format --check .
uv run ruff check .
uv run pyright
uv run pytest
```

Add `uv run lint-imports` and `import-linter` to the dev group when the pack's architecture has layering rules; write them as `forbidden` contracts under `[tool.importlinter]`. `pythonpath` is what lets tests import helper modules by bare name; without it, `importlib` mode fails to collect them.

CI report steps, after the gate steps in the same job. They never fail the job. The coverage upload needs the job or workflow to grant `permissions: {contents: read, code-quality: write}`, plus `pull-requests: read` when CI also runs on branch pushes. Run the workflow on pull requests and on pushes to the default branch (`on: {pull_request: {}, push: {branches: [main]}}`): the PR's coverage comparison uses the default branch's last upload as its baseline, so without the push trigger there is nothing to compare against:

```yaml
- name: Coverage
  if: github.event_name != 'pull_request' || github.event.pull_request.head.repo.full_name == github.repository
  uses: actions/upload-code-coverage@2b21a77928be8d5168c2b9581a67f2adbebacc52 # v1.4.4
  with:
    file: coverage.xml
    language: Python
    label: code-coverage/pytest
    fail-on-error: false
  continue-on-error: true
- name: Unused dependencies
  continue-on-error: true
  run: uv run deptry . --known-first-party <package>
- name: Duplication
  continue-on-error: true
  run: npx --yes jscpd <source roots> <test roots>
```

Add `coverage.xml` and `.coverage` to `.gitignore`.

## Ratchets

For an existing repo whose violations do not fit one PR. Each ratchet gates new code at once and shrinks a recorded baseline. Tested with pyright 1.1.414 and later, and ruff 0.17.6.

- **pyright strict:** set `strict` at once to every production root, `["src"]` in a src layout or the package directories in a flat one, so every new file is strict; confirm pyright reports strict-only errors from each root before recording the baseline, and select `reportUnnecessaryTypeIgnoreComment = "error"`. Suppress each existing error with a per-line `# pyright: ignore[<rule>]` and a reason after it (`# pyright: ignore[reportUnknownVariableType]  gate baseline, see workflow.md`); a suppression that no longer suppresses anything then fails. The baseline is the count of those comments. The same comments cover a backlog of standard-mode errors, so no separate clean standard run is needed first. For a file with too many errors to annotate, `# pyright: basic` on its first line opts the whole file out; it lets new strict errors into that file unnoticed, so use it only as a stopgap and count it in the baseline.
- **A new ruff rule:** run `ruff check --add-noqa` with the new rule selected, then append a reason to each added comment (`# noqa: C901  gate baseline, see workflow.md`). Select `RUF100` so a suppression that no longer suppresses anything fails. The baseline is the count of those comments. Prefer this to `per-file-ignores`: a per-file entry also lets new violations into that file unnoticed, and ruff cannot detect a stale one.
- **The limit of both:** a per-line suppression also hides a new error of the same rule on that same line. Keep each comment to the one rule it baselines, and delete it when that line is next edited and fixed.
- **Coverage, `deptry`, `jscpd`:** CI report steps; no ratchet. For a driver loaded by URL rather than import (such as `postgresql+psycopg`), ignore it with a reason: `[tool.deptry.per_rule_ignores]` `DEP002 = ["psycopg"]`.

## Report-mode commands

Smoke-tested on two repositories: they leave the working tree and `uv.lock` unchanged. `vulture` and `deptry` exit non-zero when they report findings; that is not a failure. `jscpd` writes `jscpd-report.json`, whose `statistics` section gives the duplication percentage.

```bash
uv run --locked --with ruff ruff check . --no-fix --no-cache --extend-select C90,PLR0912,PLR0913,PLR0915,FIX,TD,ERA --output-format concise --exit-zero > "$OUT/ruff.txt"
uv run --locked pyright --outputjson > "$OUT/pyright.json"
uvx vulture <source roots> --min-confidence 60 > "$OUT/vulture.txt"
uv run --locked --with deptry deptry . --known-first-party <package> > "$OUT/deptry.txt" 2>&1
npx --yes jscpd --silent --reporters json --output "$OUT/jscpd" <source roots> <test roots>
COVERAGE_FILE="$OUT/.coverage" uv run --locked --with pytest-cov pytest -q -p no:cacheprovider --cov=<package> --cov-report=json:"$OUT/coverage.json"
grep -rn --include='*.py' -E '^\s*(async )?def test_' <test roots> > "$OUT/test-inventory.txt"
```

To check layering in report mode, write `forbidden` contracts in a scratch copy's `pyproject.toml` and run `uv run --with import-linter lint-imports`. A rule like "this package imports nothing else from the app" has no one-line form: list every sibling module in one `forbidden` contract.

## Mutation testing

Run `mutmut` only on the top source partitions, in a scratch copy, because it needs a `[tool.mutmut]` config and writes `mutants/` into the project root. Run `uv sync --locked` in the copy first. Scope it with `only_mutate`. mutmut runs the suite once to map tests to functions, then runs only the tests that reach each mutant's function. `pytest_add_cli_args_test_selection` shortens that first run, but a mutant that only an excluded test would kill then shows as surviving. Use it only for a slow suite, and treat survivors as suspect.

```toml
[tool.mutmut]
source_paths = ["src/"]
only_mutate = ["src/<package>/domain/rules.py"]
# Optional, for a slow suite only:
# pytest_add_cli_args_test_selection = ["tests/test_rules.py"]
```

```bash
uv run --with mutmut mutmut run
uv run --with mutmut mutmut results > "$OUT/mutmut.txt"
```

`only_mutate` takes paths or globs ending in `.py` or `*`; `paths_to_mutate` and `tests_dir` are deprecated. Two modules took 9 seconds with the selection set. A surviving mutant is a test gap only when the mutated behaviour matters, such as a refused value, not an error message's wording.

## Python specifics

- `D-ABS`: the interface is a `typing.Protocol`. Fakes for tests implement the same Protocol.
- `T-LIB`: use `@pytest.mark.parametrize` for input tables and fixtures in the nearest `conftest.py`.
  Each test directory's `conftest.py` holds the fixtures for that path; the root one holds only what every
  test needs.
- `T-NOLIB`: test the constraints you declare on pydantic models and every custom validator. Do not test
  that pydantic enforces a field's type.
- Suppressions: a per-line `# noqa: <code>` needs a reason after it. No blanket `noqa`.
