# AGENTS.md

Guidance for AI coding agents working on _deptry_. Human contributors should read
[`docs/contributing.md`](docs/contributing.md), which also contains the project's policy on AI-assisted contributions.

## Project overview

_deptry_ is a CLI that detects unused, missing and transitive dependencies in Python projects. It is a hybrid
Python/Rust package built with [maturin](https://www.maturin.rs/):

- `python/deptry/`: Python package (CLI, config, dependency getters, violations, reporters).
- `src/`: Rust extension exposed to Python as `deptry.rust` (import extraction, file discovery). Its Python type stubs
  live in `python/deptry/rust.pyi` and must be kept in sync with the Rust signatures.
- `tests/unit/`: fast unit tests.
- `tests/functional/`: end-to-end tests that build a wheel and run `deptry` against projects in `tests/fixtures/`.
- `docs/`: user documentation (built with Zensical).

## Setup and commands

Always use `uv` (never bare `pip` or `python`) and the `just` recipes:

```bash
uv sync                # install the environment (also builds the Rust extension)
just check             # pre-commit (ruff, mypy, cargo fmt/clippy, lock checks) + deptry on itself
just test-unit         # fast; run after every change
just test-functional   # slow: builds a wheel and creates virtualenvs; run before finishing
just docs-test         # strict docs build; run when touching docs/
```

- After changing Rust code in `src/`, rebuild the extension before running Python tests:
  `uv sync --reinstall-package deptry`.
- Run a subset of functional tests in parallel with `uv run pytest tests/functional -n auto --dist loadgroup -k <pattern>`.

## Conventions

- Bug fixes and features must include tests. Prefer unit tests; add a functional test (and a fixture project in
  `tests/fixtures/`) when the behaviour depends on a real project layout or dependency manager.
- Functional tests use `inline-snapshot` for CLI output; update snapshots deliberately and review the resulting diff.
- Python code is fully typed and checked with `mypy --strict`; do not add `# type: ignore` without an error code.
- Ruff is the linter and formatter (line length 120). Rust must pass `cargo fmt` and `cargo clippy -D warnings`.
- User-facing changes (new options, behaviour changes) must be documented in `docs/` (`usage.md`, `configuration.md`,
  `rules-violations.md`, ...).
- Do not edit `CHANGELOG.md` or `docs/changelog.md`; maintainers write the changelog at release time.
- Do not modify `uv.lock` or `Cargo.lock` unless the task is about dependencies.
- Never edit files under `tests/fixtures/` to make a failing test pass unless the fixture itself is wrong.

## Pull requests

- Keep changes small and focused on one issue.
- Fill in `.github/pull_request_template.md` and disclose that the change was made with AI assistance, as required by
  the contributing guide.
- The human submitting the PR must review, understand and be able to explain every change.
