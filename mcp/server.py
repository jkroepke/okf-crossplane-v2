from __future__ import annotations

import asyncio
import os
import sys
import tempfile
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path
from typing import Any

from mcp.server.transport_security import TransportSecuritySettings
from okf_mcp import server as upstream
from starlette.requests import Request
from starlette.responses import JSONResponse

from catalog_tools import DEFAULT_READ_TOKENS, DEFAULT_SEARCH_LIMIT, CatalogTools
from fetch_cache import FetchCache
from git_source import GitSourceCache
from github_source import GitHubSourceClient
from provider_crd_tools import ProviderCRDTools


def env_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    normalized = raw.strip().lower()
    if normalized in {"1", "true", "yes", "on"}:
        return True
    if normalized in {"0", "false", "no", "off"}:
        return False
    raise ValueError(f"{name} must be a boolean, received {raw!r}")


def env_csv(name: str) -> list[str]:
    return [value.strip() for value in os.getenv(name, "").split(",") if value.strip()]


def env_positive_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        value = int(raw)
    except ValueError as error:
        raise ValueError(
            f"{name} must be a positive integer, received {raw!r}"
        ) from error
    if value < 1:
        raise ValueError(f"{name} must be a positive integer, received {raw!r}")
    return value


async def run_blocking(
    function: Callable[..., dict[str, Any]], *args: object
) -> dict[str, Any]:
    """Run blocking source work outside the Streamable HTTP event loop."""
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(blocking_work_pool, partial(function, *args))


def ensure_writable_directory(path: Path) -> Path:
    """Create and verify the directory used for persistent source snapshots."""
    probe_path: Path | None = None
    try:
        path.mkdir(parents=True, exist_ok=True)
        descriptor, probe = tempfile.mkstemp(prefix=".write-probe-", dir=path)
        os.close(descriptor)
        probe_path = Path(probe)
    except OSError as error:
        raise RuntimeError(f"CACHE_DIR must be writable: {path}") from error
    finally:
        if probe_path is not None:
            probe_path.unlink(missing_ok=True)
    return path


cache_dir = ensure_writable_directory(
    Path(os.environ.get("CACHE_DIR", "/data/cache")).resolve()
)
bundle_name = os.environ.get("BUNDLE_NAME", "crossplane-v2-okf")
blocking_work_pool = ThreadPoolExecutor(
    max_workers=env_positive_int("MCP_BLOCKING_WORKERS", 4),
    thread_name_prefix="mcp-source",
)
fetch_cache = FetchCache(
    ttl_seconds=float(os.environ.get("FETCH_CACHE_TTL_SECONDS", "300")),
    max_entries=int(os.environ.get("FETCH_CACHE_MAX_ENTRIES", "512")),
)
git_source_cache = GitSourceCache(
    cache_dir=cache_dir,
    timeout=float(os.environ.get("GITHUB_GIT_TIMEOUT", "30")),
    git_base_url=os.environ.get("GITHUB_GIT_URL", "https://github.com"),
)
github_source = GitHubSourceClient(
    base_url=os.environ.get("GITHUB_API_URL", "https://api.github.com"),
    timeout=float(os.environ.get("GITHUB_API_TIMEOUT", "15")),
    cache=fetch_cache,
    token=os.environ.get("GITHUB_TOKEN"),
    source_cache=git_source_cache,
)
provider_crds = ProviderCRDTools(
    github_source,
    github_raw_url=os.environ.get(
        "GITHUB_RAW_URL", "https://raw.githubusercontent.com"
    ),
    timeout=float(os.environ.get("GITHUB_API_TIMEOUT", "15")),
    cache=fetch_cache,
    token=os.environ.get("GITHUB_TOKEN"),
    source_cache=git_source_cache,
    # About 6,000 tokens. Set to 0 to always return the complete definition.
    max_definition_chars=int(os.environ.get("CRD_DEFINITION_MAX_CHARS", "24000")),
    # The examples that are most directly about the resource come first.
    max_examples=int(os.environ.get("CRD_EXAMPLES_MAX", "10")),
    max_terraform_docs_chars=int(os.environ.get("TERRAFORM_DOCS_MAX_CHARS", "24000")),
)


def bundle_source() -> str:
    """The catalog to serve: a Git or archive URL, a directory, or a DuckDB file.

    ``BUNDLE_URL`` may carry ``BUNDLE_SUBDIR`` and ``BUNDLE_REF``. Without it,
    ``DB_PATH`` names a catalog that ``okf ingest`` built beforehand.
    """
    source = os.environ.get("BUNDLE_URL", "").strip()
    if not source:
        return os.environ.get("DB_PATH", "/data/catalog.duckdb")
    if not upstream.R.is_remote(source):
        return source
    options = [
        f"{key}={value}"
        for key, value in (
            ("subdir", os.environ.get("BUNDLE_SUBDIR", "").strip()),
            ("branch", os.environ.get("BUNDLE_REF", "").strip()),
        )
        if value
    ]
    return f"{source}#{'&'.join(options)}" if options else source


def load_bundle(source: str) -> None:
    """Load the catalog, fetching a remote one again at every start.

    okf-mcp keeps the last fetched copy below ``CACHE_DIR``. When the fetch
    fails, that copy is served instead, so the server survives a restart
    without network access.
    """
    upstream.reg.cache_dir = str(cache_dir / "bundles")
    upstream.reg.refresh_remote = True
    try:
        upstream.reg.add(bundle_name, source)
    except Exception as error:
        if not upstream.R.is_remote(source):
            raise RuntimeError(
                f"Cannot load the OKF bundle {source}: {error}"
            ) from error
        print(
            f"Fetching {source} failed ({error}); trying the cached copy",
            file=sys.stderr,
        )
        upstream.reg.refresh_remote = False
        upstream.reg.add(bundle_name, source)


load_bundle(bundle_source())

mcp = upstream.mcp

# Maintenance and analysis tools from okf-mcp that an answering agent does not
# need. Each advertised tool costs every client about 150 tokens of context
# before the first question. ``okf_refresh`` and ``okf_diff`` also clone the
# bundle repository on every call, which an unauthenticated public endpoint
# should not offer to every client. Set MCP_DISABLED_TOOLS to an empty string
# to advertise all of them.
DEFAULT_DISABLED_TOOLS = (
    "okf_computations,okf_trust,okf_impact,okf_sql,okf_diff,okf_refresh,okf_doctor"
)
disabled_tools = (
    env_csv("MCP_DISABLED_TOOLS")
    if "MCP_DISABLED_TOOLS" in os.environ
    else DEFAULT_DISABLED_TOOLS.split(",")
)
for disabled_tool in disabled_tools:
    mcp.remove_tool(disabled_tool)

context_default_max_tokens = env_positive_int("OKF_CONTEXT_DEFAULT_MAX_TOKENS", 2000)


def catalog_version() -> object:
    """Changes when ``okf_refresh`` replaces the loaded catalog."""
    bundle = upstream.reg.get(bundle_name)
    return id(bundle.con), bundle.fetched_at


def load_catalog_rows() -> list[dict[str, Any]]:
    with upstream.reg.lock:
        cursor = upstream.reg.get(bundle_name).con.execute(
            "SELECT path, type, title, description, tags, frontmatter, body "
            "FROM okf_concept WHERE reserved = FALSE ORDER BY path"
        )
        columns = [column[0] for column in cursor.description]
        return [dict(zip(columns, row, strict=True)) for row in cursor.fetchall()]


catalog = CatalogTools(load_catalog_rows, catalog_version)
# The MCP SDK 2.x takes the HTTP transport options as arguments of ``run``;
# they are no longer fields of ``mcp.settings``.
mcp_path = os.environ.get("MCP_PATH", "/mcp")
allowed_hosts = env_csv("MCP_ALLOWED_HOSTS")
allowed_origins = env_csv("MCP_ALLOWED_ORIGINS")
transport_options: dict[str, Any] = {
    "host": os.environ.get("MCP_HOST", "0.0.0.0"),
    "port": int(os.environ.get("MCP_PORT", "8000")),
    "streamable_http_path": mcp_path,
    "json_response": env_bool("MCP_JSON_RESPONSE", True),
    "stateless_http": env_bool("MCP_STATELESS_HTTP", True),
    "transport_security": TransportSecuritySettings(
        enable_dns_rebinding_protection=bool(allowed_hosts),
        allowed_hosts=allowed_hosts,
        allowed_origins=allowed_origins,
    ),
}


@mcp.tool(structured_output=False)
def crossplane_search(query: str, limit: int = DEFAULT_SEARCH_LIMIT) -> str:
    """Find the catalog sections that best answer a Crossplane v2 question.

    Pass a question or keywords. Returns up to ``limit`` ranked sections, each
    as a ``path#section`` reference with a one-line excerpt, in about 500
    tokens. Read a result with ``crossplane_read``.
    """
    return catalog.search(query, limit)


@mcp.tool(structured_output=False)
def crossplane_read(
    ref: str,
    max_tokens: int = DEFAULT_READ_TOKENS,
    include_sources: bool = False,
) -> str:
    """Read one catalog concept or one of its sections as Markdown.

    ``ref`` is a ``path#section`` reference from ``crossplane_search``, or a
    concept path to read from the top. The answer stays within ``max_tokens``
    and lists the sections it left out. Set ``include_sources`` to add the
    commit-pinned source links behind each claim.
    """
    return catalog.read(ref, max_tokens, include_sources)


if "okf_context" not in disabled_tools:
    mcp.remove_tool("okf_context")

    @mcp.tool()
    def okf_context(
        start: str | None = None,
        depth: int = 1,
        max_tokens: int = context_default_max_tokens,
        bundle: str | None = None,
        rank: str = "ppr",
        query: str | None = None,
    ) -> dict[str, Any]:
        """Pack several whole concepts about one topic into one Markdown blob.

        Pass ``query`` (a question) or ``start`` (a concept path or name). The
        catalog index and the most relevant concepts fill ``max_tokens``. This
        is the largest answer the server gives; for one fact, use
        ``crossplane_search`` and ``crossplane_read``.
        """
        with upstream.reg.lock:
            result = upstream.R.context(
                upstream.reg, start, depth, max_tokens, bundle, rank, query
            )
        # The omitted and seed lists add about 1,300 tokens that the caller
        # did not budget for.
        return {
            "text": result["text"],
            "included": result["included"],
            "est_tokens": result["est_tokens"],
        }


@mcp.tool()
async def get_versions(name: str) -> dict[str, Any]:
    """Resolve an OSS source and list its available versions.

    The name can be a short package name such as ``provider-aws`` or
    ``function-go-templating``, an ``account/package`` reference, or a full
    ``xpkg.upbound.io/account/package:version`` reference. The returned
    ``provider`` is the canonical OSS GitHub repository. Pass that value to
    the provider CRD tools with ``versions.latest`` or a listed recent stable
    version. Counts summarize additional historical and prerelease tags.
    """
    return await run_blocking(github_source.get_versions, name)


@mcp.tool()
async def provider_crd_search(
    provider_name: str,
    provider_version: str,
    crd_search_term: str,
) -> dict[str, Any]:
    """Search CRDs in one explicit provider package version.

    The search term is a case-insensitive shell wildcard matched against the
    group, kind, group/kind, and Kind.group identities.
    """
    return await run_blocking(
        provider_crds.search, provider_name, provider_version, crd_search_term
    )


@mcp.tool()
async def provider_crd_get_definition(
    provider_name: str,
    provider_version: str,
    crd_name: str,
    path: str | None = None,
) -> dict[str, Any]:
    """Get one provider CRD definition as YAML from an explicit package version.

    ``crd_name`` accepts Kind, group/Kind, group/version/Kind, or a YAML fragment
    containing apiVersion and kind. Optionally select a subtree with a dotted
    path such as ``.spec`` or ``.spec.versions[0]``. A definition larger than
    the response budget is returned without field descriptions and with deep
    objects collapsed; ``definition_reduced`` then says what to select next.
    """
    return await run_blocking(
        provider_crds.get_definition, provider_name, provider_version, crd_name, path
    )


@mcp.tool()
async def provider_crd_get_examples(
    provider_name: str,
    provider_version: str,
    crd_name: str,
) -> dict[str, Any]:
    """Get the locations of YAML examples in an immutable provider source snapshot.

    Every YAML document under ``examples/`` and ``examples-generated/`` is
    considered. Examples in a file named after the kind come first, examples
    of other services that only use the resource come last, and a long list is
    cut with ``truncated`` set. Each result includes the zero-based indexes of
    matching documents when a file contains multiple YAML documents. When no
    API version is included in ``crd_name``, the latest served CRD API version
    is selected.
    """
    return await run_blocking(
        provider_crds.get_examples, provider_name, provider_version, crd_name
    )


@mcp.tool()
async def provider_crd_get_terraform_docs(
    provider_name: str,
    provider_version: str,
    crd_name: str,
    section: str | None = None,
) -> dict[str, Any]:
    """Get Terraform documentation content and source metadata for an Upjet CRD.

    The provider Makefile selects the Terraform repository and version. The
    generated controller identifies the exact Terraform resource name. The
    response includes the immutable repository, ref, path, and document
    content. A long document is cut after the sections that fit, and
    ``content_sections`` names all of them; pass one as ``section``, for
    example ``Argument Reference``, to read it.
    """
    return await run_blocking(
        provider_crds.get_terraform_docs,
        provider_name,
        provider_version,
        crd_name,
        section,
    )


@mcp.custom_route("/healthz", methods=["GET"], include_in_schema=False)
async def healthz(_: Request) -> JSONResponse:
    return JSONResponse(
        {
            "status": "ok",
            "bundle": bundle_name,
            "mcp_path": mcp_path,
        }
    )


if __name__ == "__main__":
    # ``stdio`` lets an agent start the server as a child process, as the
    # Claude Code plugin and the Qwen Code extension do. The container serves
    # Streamable HTTP.
    transport = os.environ.get("MCP_TRANSPORT", "streamable-http").strip().lower()
    if transport == "stdio":
        mcp.run(transport="stdio")
    elif transport == "streamable-http":
        mcp.run(transport="streamable-http", **transport_options)
    else:
        raise ValueError(
            f"MCP_TRANSPORT must be stdio or streamable-http, received {transport!r}"
        )
