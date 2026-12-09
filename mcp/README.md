# Crossplane v2 OKF MCP server

This `uv`-managed Python application serves the Crossplane v2 Open Knowledge
Format catalog and provides read-only provider package and CRD tools.

`provider_crd_get_terraform_docs` returns the Terraform documentation content
together with its immutable repository, ref, and source path.

It is intentionally not a distributable Python package: the server retains its
small, flat module layout and is deployed by the repository's container image.

## Response budgets

`catalog_tools.py` provides `crossplane_search` and `crossplane_read`. It
splits each concept at its level-one and level-two headings, ranks the sections
with BM25, and returns one section at a time without footnote definitions
unless the caller asks for sources. The index is built in memory from the
DuckDB catalog on first use; it needs no extension and no model.

`definition_budget.py` keeps `provider_crd_get_definition` below
`CRD_DEFINITION_MAX_CHARS` (default: 24000; `0` disables the limit).

`MCP_DISABLED_TOOLS` lists the upstream `okf-mcp` tools that are not
advertised. `OKF_CONTEXT_DEFAULT_MAX_TOKENS` (default: 2000) sets the default
budget of `okf_context`.

## GitHub authentication

Set `GITHUB_TOKEN` to authenticate GitHub API and raw-source requests. This is
optional; without it, the server continues to use unauthenticated requests.

## Provider source cache

Git tag listings use the GitHub API. Provider source files are fetched through
Git as shallow, immutable bare repositories below `CACHE_DIR` (default:
`/data/cache`), isolated by repository and requested tag. CRD definitions,
examples, and Terraform metadata are then read from that local snapshot.

Set `GITHUB_GIT_URL` (default: `https://github.com`) to use another Git host
and `GITHUB_GIT_TIMEOUT` (default: 30 seconds) to bound a Git fetch.

Provider-source work runs in a bounded thread pool so one cold-cache request
does not block MCP health checks or unrelated clients. Set
`MCP_BLOCKING_WORKERS` (default: 4) to tune its concurrency.

## Development

Run commands from this directory:

```shell
uv sync
uv run python -m unittest discover -s tests -v
uv run ty check .
uv run ruff check .
uv run ruff format --check .
```

To refresh the resolved dependency versions after changing `pyproject.toml`, run
`uv lock` and commit the resulting `uv.lock`.
