# AGENTS.md

_deptry_ is a CLI that detects unused, missing and transitive dependencies in Python projects. It is a hybrid
Python/Rust package built with [maturin](https://www.maturin.rs/):

- `python/deptry/`: Python package.
- `src/`: Rust extension, exposed to Python as `deptry.rust`. Keep the type stubs in `python/deptry/rust.pyi` in sync
  with the Rust signatures.

## Commands

```bash
uv sync                # install the environment and build the Rust extension
just check             # all linters, formatters and type checks; run before finishing
just test-unit         # fast; run after every change
just test-functional   # slow: builds a wheel and creates virtualenvs; run before finishing
just docs-test         # strict docs build; run when touching docs/
```

- Use `uv run` for any other Python command.
- After changing Rust code, run `uv sync --reinstall-package deptry` before running the unit tests.
- Run a subset of functional tests in parallel with
  `uv run pytest tests/functional -n auto --dist loadgroup -k <pattern>`.

## Conventions

- Bug fixes and features must include tests. Prefer unit tests; add a functional test with a project in
  `tests/fixtures/` only when the behaviour depends on a real project layout or dependency manager.
- Do not edit existing fixtures or update inline snapshots just to make a failing test pass.
- Document user-facing changes in `docs/`.
- Do not edit `CHANGELOG.md` or `docs/changelog.md`; maintainers write the changelog at release time.
- Do not modify `uv.lock` or `Cargo.lock` unless the task is about dependencies.

## Pull requests

- Do not open pull requests or issues, or post comments, autonomously: a human must review and submit them.
- Fill in `.github/pull_request_template.md` and disclose AI assistance, including the tool used. See the
  [AI policy](docs/contributing.md#ai-assisted-contributions).
