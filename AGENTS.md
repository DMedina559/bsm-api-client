# BSM API Client & CLI — Agent & Contributor Guide

Follow [CONTRIBUTING.md](CONTRIBUTING.md) and [docs/source/contributing.md](docs/source/contributing.md) when modifying this repository.

This monorepo contains two packages under `packages/`:
- `packages/bsm-api-client`: Python HTTP/WebSocket SDK and generated OpenAPI models/client.
- `packages/bsm-cli`: Command-line interface consuming `bsm-api-client`.

## Architecture & Separation of Responsibilities

- Keep `bsm-api-client` focused on typed API transport, auth/session handling, and contract models — no CLI presentation logic.
- Keep `bsm-cli` focused on argument parsing, interactive/non-interactive terminal UX, and calling `bsm-api-client` — never bypass the API client or duplicate backend business logic.
- Keep CLI commands and API client behavior aligned with the backend Web API contract.

## Code Quality, Edge Cases & Standards

- Inspect existing modules, callers, and patterns before editing.
- Account for edge cases: network timeouts, HTTP error responses, auth/token expiry, missing/partial server fields, non-interactive CLI flags, exit codes, and Linux/Windows terminal behavior.
- Format and typecheck Python with `black`, `isort`, `flake8`, and `mypy` (configured in `.pre-commit-config.yaml`).
- Write concise native Sphinx/reStructuredText docstrings: one summary sentence and `:param:`, `:returns:`, `:yields:`, `:raises:`, `:ivar:` only when they clarify behavior (do not repeat type annotations).
- **Never hand-edit generated OpenAPI models or client methods**: `scripts/generate_models.py` and `scripts/generate_client.py` (with `sphinx_docstrings.py`) generate them from `packages/bsm-api-client/src/bsm_api_client/generated/openapi.json`. Update the schema or generator and regenerate.
- Never weaken dependency constraints, and never commit real credentials, tokens, or secrets.

## Testing & Verification

- **Prefer integration tests where possible** (exercising real client transport, contract round-trips, and CLI command execution), supplemented by focused unit tests in `packages/bsm-api-client/tests` and `packages/bsm-cli/tests` for pure logic, API error handling, and edge cases.
- Reuse `bsm-test-utils` helpers (such as `create_server_zip`, `create_mcworld`, `create_resource_pack`, and shared mock/fixture utilities) rather than duplicating ad-hoc test archives or mocks.
- Run before submitting:

```sh
pre-commit run --all-files
pytest
python scripts/generate_models.py --check
python scripts/generate_client.py packages/bsm-api-client/src/bsm_api_client/generated/openapi.json --check
python -m sphinx -W --keep-going -b html docs/source docs/_build/html
```

## Git, Commits & Pull Requests

- Branch from `dev` (`feature/...`, `fix/...`) and target `dev`.
- Prefer smaller, focused, logical commits over a single monolithic commit that bundles everything at once; each commit should represent one coherent unit of change.
- Use Conventional Commits for commit messages and PR titles (`<type>(<optional-scope>)<!>: <lowercase concise summary>`), with `!` for breaking changes.
- Format PR descriptions with `## Summary`, `## Breaking Changes` (when applicable), and `## Verification` (exact commands run).
- Keep commits, PRs, code comments, docstrings, and docs strictly about what the code changes do and why — never include chat-specific language or internal tracking references.
