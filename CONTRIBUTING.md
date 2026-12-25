# Contributing to BSM API Client & CLI

Thank you for contributing to `bsm-api-client` and `bsm-cli`! For detailed documentation and generator notes, also see [docs/source/contributing.md](docs/source/contributing.md).

## Getting Started

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -e 'packages/bsm-api-client[dev,docs]'
python -m pip install -e 'packages/bsm-cli[dev]'
pre-commit install
```

## Architecture & Standards

- **Separation of responsibilities**: Keep `packages/bsm-api-client` focused on typed HTTP/WebSocket transport, auth/session handling, and OpenAPI models. Keep `packages/bsm-cli` focused on CLI UX and invoking `bsm-api-client`.
- **Generated code**: Never hand-edit generated models or client files. Update `openapi.json` or the scripts under `scripts/` and regenerate.
- **Formatting, linting & typing**: All code must pass `black`, `isort`, `flake8`, and `mypy` via pre-commit.
- **Docstrings**: Use concise native Sphinx/reStructuredText docstrings without repeating type annotations.
- **Edge cases & reliability**: Account for network timeouts, HTTP error responses, auth/token expiry, missing/partial fields, exit codes, and Linux/Windows terminal differences. Never weaken dependency constraints or commit real credentials/tokens.

## Testing & Validation

**Prefer integration tests where possible** (exercising real client transport, contract round-trips, and CLI command execution), supplemented by focused unit tests in `packages/bsm-api-client/tests` and `packages/bsm-cli/tests` for pure logic, API error handling, and edge cases. Reuse `bsm-test-utils` helpers (such as server zip, world, and addon archive builders and shared fixtures) instead of building ad-hoc test fixtures.

```bash
pre-commit run --all-files
pytest
python scripts/generate_models.py --check
python scripts/generate_client.py packages/bsm-api-client/src/bsm_api_client/generated/openapi.json --check
python -m sphinx -W --keep-going -b html docs/source docs/_build/html
```

## AI-Assisted Contributions

AI tools are allowed when contributing to this repository, provided the following boundaries are respected:

- **Full contributor ownership**: You are responsible for every line of code, test, and documentation you submit.
- **Read and understand everything**: Review all AI-generated code line by line and be able to explain how it works during PR review.
- **Verify locally**: Run the linters, type checks, tests, and real CLI/client behavior locally yourself before opening a PR.
- **Keep changes focused**: Avoid unreviewed bulk changes or speculative refactors outside the scope of your PR.
- **Disclosure & clean history**: Note substantial AI assistance in the PR description when helpful for reviewers, and never include chat transcripts or prompt-specific language in commits, code comments, docstrings, or docs.
- **Licensing & security**: Respect project licensing and never include real credentials, tokens, or private data in prompts or submitted files.

## Pull Requests & Commits

- Branch from `dev` (`feature/...`, `fix/...`) and target `dev`.
- Prefer smaller, focused, logical commits over a single monolithic commit that bundles everything at once; each commit should represent one coherent unit of change.
- Format commit messages and PR titles using [Conventional Commits](https://www.conventionalcommits.org/): `<type>(<optional-scope>)<!>: <lowercase concise summary>` (use `!` for breaking changes).
- Structure PR descriptions with `## Summary`, `## Breaking Changes` (when applicable), and `## Verification`.
- Keep commits, PRs, comments, and docs strictly about what the code changes do and why.
