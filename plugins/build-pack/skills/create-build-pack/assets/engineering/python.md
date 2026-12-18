# Python language pack

Maps the rule IDs in [`code-quality.md`](code-quality.md) to the Python tools and settings that enforce
them. A rule a tool enforces needs no review finding: fix the tool output instead. Rules not listed here
are judgment rules.

Two modes. **Gate**: the tool runs in CI and the definition of done. **Report**: the tool runs ad hoc
(`uv run --with <tool> ...`) during a whole-codebase review and changes no config. Moving a tool from
report to gate is a config change that needs approval.

## Tools and rule IDs

| Rule IDs | Tool and setting | Mode |
| --- | --- | --- |
| Formatting | `ruff format` | Gate |
| Core lint | ruff `E`, `F`, `I`, `B`, `UP`, `SIM` | Gate |
| `C-SMALL` | ruff `C90` (cyclomatic complexity) | Gate |
| `C-SMALL`, `C-PARAMS` | ruff `PLR0912`, `PLR0913`, `PLR0915`. These count size, which is a smell, not a finding, so they never fail CI. | Report |
| `C-TODO` | ruff `FIX`, `TD` | Gate |
| `C-DEAD` | ruff `ERA001`; `vulture`. Expect noise from framework-registered names and pydantic fields. | Gate (ruff); report (`vulture`) |
| `D-EDGE` | `import-linter` `forbidden` contracts, or an AST import test. import-linter also catches indirect import chains, which a direct-import test misses. | Gate |
| Type safety | `pyright` with `typeCheckingMode = "standard"` and `strict = ["src"]`: strict on production code, standard on tests. In the two repos measured so far, untyped third-party libraries caused few strict errors; most came from the repo's own code: unannotated lambdas, empty literals, `Any` narrowing, and untyped `dict` handling (in one, 40 of 43 errors). For an untyped library, add its stubs package, or keep it behind one adapter module with a per-line ignore that gives the reason. In an existing repo, run this as a report until the baseline is cleared. | Gate (new); report (retrofit) |
| Unused dependencies | `deptry` | Report |
| `C-DRY` | `jscpd` | Report |
| Coverage | `pytest-cov`. A `fail_under` gate pushes agents to add tests, against `T-HAPPY`, so coverage only shows what runs. | Report |
| `T-HAPPY`, `T-ONCE` | `mutmut` 3.x on hotspot modules only; see [Mutation testing](#mutation-testing) | Report |
| `T-TREE` | pytest `--import-mode=importlib`, so mirrored test files can share basenames. Tests that import helper modules by bare name then need `pythonpath = ["tests"]` in `[tool.pytest.ini_options]`. | Gate |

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
