# Maintain the client, CLI, and documentation

Use a Python environment with development and documentation dependencies:

```sh
python -m pip install -e 'packages/bsm-api-client[dev,docs]'
python -m pip install -e 'packages/bsm-cli[dev]'
pre-commit run --all-files
pytest
python scripts/generate_models.py --check
python scripts/generate_client.py packages/bsm-api-client/src/bsm_api_client/generated/openapi.json --check
python -m sphinx -W --keep-going -b html docs/source docs/_build/html
```

## Separation of Responsibilities

- `packages/bsm-api-client` owns typed HTTP/WebSocket transport, auth/session handling, and OpenAPI contract models.
- `packages/bsm-cli` owns command-line argument parsing, terminal output, and user interaction via `bsm-api-client`. Keep business logic in the backend and transport logic in `bsm-api-client`.

## Docstrings, Generated Code & Testing

Native Sphinx docstrings start with a short purpose sentence. Add `:param name:`, `:returns:`, `:yields:`, `:raises Error:`, or `:ivar name:` for meaningful behavior. Keep annotated types in signatures. Put longer runnable examples in guides; never put real credentials or tokens in examples or tests.

`generate_models.py` adds model descriptions from OpenAPI. `generate_client.py` normalizes generated Google fields through `sphinx_docstrings.py`. Do not hand-edit generated descriptions or client files; change the schema or generator and regenerate.

**Prefer integration tests where possible** (exercising real client transport, contract round-trips, and CLI execution), supplemented by focused unit tests in `packages/bsm-api-client/tests` and `packages/bsm-cli/tests` for pure logic, error responses, and edge cases. Reuse `bsm-test-utils` fixtures and archive builders (`create_server_zip`, `create_mcworld`, `create_resource_pack`, etc.) rather than duplicating ad-hoc test data. CI tests supported minimum/maximum Python versions only.

## AI-Assisted Contributions

AI tools are allowed, provided you remain fully responsible for every line submitted: read and understand all generated code, be able to explain it in review, test and verify it locally yourself, keep changes scoped, and disclose substantial AI assistance in the PR description when relevant without putting chat-specific language in commits, comments, or docs.

## Pull Requests & Commits

- Branch from `dev` and target `dev`.
- Use Conventional Commits for commit messages and PR titles (`<type>(<optional-scope>)<!>: <lowercase concise summary>`, with `!` for breaking changes).
- Structure PR descriptions with `## Summary`, `## Breaking Changes` (when applicable), and `## Verification`.

The root `.readthedocs.yaml` builds this Sphinx site. Create/connect the Read the Docs project separately; repository configuration does not publish a site on its own. The older Markdown contract/generation notes remain linked from the repository README.
