# Crossplane v2 OKF MCP server

This `uv`-managed Python application serves the Crossplane v2 Open Knowledge
Format catalog and provides read-only provider package and CRD tools.

`provider_crd_get_terraform_docs` returns the Terraform documentation content
together with its immutable repository, ref, and source path.

It is intentionally not a distributable Python package: the server retains its
small, flat module layout and is deployed by the repository's container image.

## Catalog source

The server loads the catalog with okf-mcp. `BUNDLE_URL` names a Git or archive
URL, optionally narrowed by `BUNDLE_SUBDIR` and `BUNDLE_REF`, or a local bundle
directory. A remote bundle is fetched at every start and cached below
`CACHE_DIR/bundles`; when the fetch fails, the cached copy is served. Without
`BUNDLE_URL`, `DB_PATH` names a DuckDB catalog built with `okf ingest`.

`MCP_TRANSPORT` selects `streamable-http` (default, used by the container) or
`stdio`, which the Claude Code plugin and the Qwen Code extension use to start
the server as a child process.

To run against the working tree:

```shell
BUNDLE_URL=../catalog CACHE_DIR=/tmp/okf-cache MCP_HOST=127.0.0.1 uv run python server.py
```

## Response budgets

`catalog_tools.py` provides `crossplane_search` and `crossplane_read`. It
splits each concept at its level-one and level-two headings, ranks the sections
with BM25, and returns one section at a time without footnote definitions
unless the caller asks for sources. The index is built in memory from the
loaded catalog on first use and again after `okf_refresh`; it needs no
extension and no model.

`response_budget.py` keeps `provider_crd_get_definition` below
`CRD_DEFINITION_MAX_CHARS` and `provider_crd_get_terraform_docs` below
`TERRAFORM_DOCS_MAX_CHARS` (default for both: 24000; `0` disables the limit).
`CRD_EXAMPLES_MAX` (default: 10) limits `provider_crd_get_examples`.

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
