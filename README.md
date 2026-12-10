[![CI](https://github.com/jkroepke/okf-crossplane-v2/actions/workflows/ci.yaml/badge.svg?branch=main)](https://github.com/jkroepke/okf-crossplane-v2/actions/workflows/ci.yaml)
[![GitHub license](https://img.shields.io/github/license/jkroepke/okf-crossplane-v2)](https://github.com/jkroepke/okf-crossplane-v2/blob/main/LICENSE)
[![GitHub Repo stars](https://img.shields.io/github/stars/jkroepke/okf-crossplane-v2?style=flat&logo=github)](https://github.com/jkroepke/okf-crossplane-v2/stargazers)
[![BundleDex](https://bundledex.net/badge/okf-crossplane-v2.svg)](https://bundledex.net/bundles/okf-crossplane-v2/)

# Open Knowledge Format for Crossplane v2

This repository provides a structured knowledge catalog for the Crossplane v2 ecosystem using [Open Knowledge Format v0.3](https://github.com/open-knowledge-format/open-knowledge-format/blob/main/SPEC.md).

The goal is to make Crossplane concepts, APIs, providers, composition functions, documentation, and practical examples easier to discover and understand. The catalog is designed for both humans and knowledge-aware tools.

## Installation

The recommended setup installs the companion skill, the MCP server, and a copy of the catalog in one step. The MCP server runs locally over stdio, reads the catalog that was installed with it, and works offline. It needs [uv](https://docs.astral.sh/uv/getting-started/installation/) on the `PATH`; uv downloads Python 3.14 and the server dependencies on first start, which takes a few seconds.

### Claude Code

```shell
claude plugin install okf-crossplane-v2 --marketplace jkroepke/okf-crossplane-v2
```

Inside a session, `/plugin install okf-crossplane-v2 --marketplace jkroepke/okf-crossplane-v2` does the same. This needs Claude Code 2.1.275 or later. On older versions, run `claude plugin marketplace add jkroepke/okf-crossplane-v2` first, then `claude plugin install okf-crossplane-v2@okf-crossplane-v2`. Run `claude plugin update okf-crossplane-v2` to get the latest catalog.

### Qwen Code

Qwen Code works well with small local models such as Qwen served by Ollama or LM Studio.

```shell
qwen extensions install https://github.com/jkroepke/okf-crossplane-v2
```

Select `okf-crossplane-v2` when asked. Run `qwen extensions update okf-crossplane-v2` to get the latest catalog.

### Other agents: hosted MCP server

> [!WARNING]
> The public MCP server is a temporary early-access service for early adopters. Its availability is not guaranteed, and it may change or be removed without notice. For reliable or production use, use the local setup above or self-host the included container.

Codex and other agents can't yet start an MCP server that ships inside a plugin, so their plugin uses the hosted server. Install the companion skill and the hosted MCP server together as a plugin for every detected supported agent:

```shell
npx plugins add jkroepke/okf-crossplane-v2
```

Pass `--target codex` to install only in Codex. Restart the selected agents
after installation.

Alternatively, install the hosted OKF-aware MCP server globally:

```shell
npx add-mcp \
  https://crossplane.mcp.jkroepke.de/mcp \
  --name crossplane-v2-okf \
  --global
```

Then install the companion skill so the agent prefers this bundle over generic documentation providers for Crossplane v2 questions:

```shell
npx skills add jkroepke/okf-crossplane-v2 \
  --skill crossplane-v2-okf \
  --global
```

Both standalone installers detect supported agents and ask where the integration should be installed. Restart the selected agent after installation.

The public MCP health endpoint is available at `https://crossplane.mcp.jkroepke.de/healthz`.

## Self-hosting the MCP server

The included container loads `catalog/` from this repository as an [okf-mcp remote bundle](https://github.com/travisjakel/okf-mcp/issues/1#issuecomment-7290403153) and serves the `okf-mcp` tools over Streamable HTTP. Set `BUNDLE_URL`, `BUNDLE_REF`, and `BUNDLE_SUBDIR` to serve another Git repository, branch, or folder; `BUNDLE_URL` also accepts a local directory.

```shell
docker compose up --build --detach
```

To authenticate the server's GitHub requests, export `GITHUB_TOKEN` before
starting the container. The token is optional.

The local MCP endpoint is `http://127.0.0.1:8000/mcp`. Put it behind a TLS reverse proxy for `crossplane.mcp.jkroepke.de`.

The catalog is fetched again at container startup and cached in the `/data` volume. If the fetch fails and a cached copy exists, the server continues with that copy. To reload a running server, add `okf_refresh` to the advertised tools by removing it from `MCP_DISABLED_TOOLS`; it clones the repository on every call, so it is off by default.

The MCP tools are read-only, but the public endpoint has no application-level authentication. Apply request limits and access controls at the reverse proxy when required.

### Catalog tools for small context windows

The server adds two tools that answer in sections instead of whole concepts, so an agent with a small context window can look up one fact for well under 1,000 tokens:

- `crossplane_search(query, limit?)` ranks every catalog section with BM25 and returns the best `path#section` references with a one-line excerpt. It accepts a natural-language question.
- `crossplane_read(ref, max_tokens?, include_sources?)` returns one concept or one section as Markdown within `max_tokens` (default 1,500), and lists the sections it left out. Citations are omitted unless `include_sources` is set.

`okf_context` defaults to 2,000 tokens here (`OKF_CONTEXT_DEFAULT_MAX_TOKENS`) and returns only the text and the included concepts. `okf_list_bundles`, `okf_search`, `okf_get_concept`, and `okf_related` are served unchanged. The maintenance tools `okf_computations`, `okf_trust`, `okf_impact`, `okf_sql`, `okf_diff`, `okf_refresh`, and `okf_doctor` are not advertised by default; set `MCP_DISABLED_TOOLS` to a different comma-separated list, or to an empty string, to change that.

### Crossplane package tools

The server adds these tools backed by OSS GitHub repositories:

- `get_versions(name)` resolves an OSS provider or function repository and returns its canonical repository name, `versions.latest`, a compact list of recent stable versions, and tag counts. Pass the returned provider name to the CRD tools.
- `provider_crd_search(provider_name, provider_version, crd_search_term)` searches CRDs in one explicit provider package version. The search term supports case-insensitive shell-style wildcards.
- `provider_crd_get_definition(provider_name, provider_version, crd_name, path?)` returns the complete CRD definition as token-efficient YAML. Use a dotted path such as `.spec` or `.spec.versions[0]` to return only a subtree. A definition larger than `CRD_DEFINITION_MAX_CHARS` (default: 24000, `0` disables the limit) is returned without field descriptions and, if still too large, with deep objects collapsed; `definition_reduced` then names what was cut.
- `provider_crd_get_examples(provider_name, provider_version, crd_name)` returns GitHub repository paths for generated and handwritten examples. Without an API version, it selects the latest served CRD API version, for example `examples-generated/namespaced/ec2/v1beta2/route.yaml`. Files named after the kind come first and files of other services that only use the resource come last; at most `CRD_EXAMPLES_MAX` (default: 10, `0` disables the limit) are returned, with `count` and `truncated` set when the list was cut.
- `provider_crd_get_terraform_docs(provider_name, provider_version, crd_name, section?)` returns the Terraform provider repository, version, documentation path, and content. It reads the Crossplane provider Makefile and the generated controller mapping instead of inferring the Terraform resource name. A page larger than `TERRAFORM_DOCS_MAX_CHARS` (default: 24000, `0` disables the limit) is cut after the sections that fit, and `content_sections` lists every section; pass a name as `section` to read it.

`crd_name` accepts a Kind, `group/Kind`, `group/version/Kind`, or a YAML fragment containing `apiVersion` and `kind`.

Use an OSS GitHub repository name such as `crossplane-contrib/provider-upjet-aws` or `crossplane-contrib/function-go-templating`. A small set of historical package aliases is mapped to their known OSS source repositories; unmapped `upbound/...` names are rejected rather than guessed.

The CRD tools require an explicit provider version. The value `latest` is also supported and selects the highest stable semantic-version Git tag. Self-hosted deployments need outbound HTTPS access to `GITHUB_API_URL` and `GITHUB_RAW_URL`.

Successful remote fetches are cached in memory. Git tag listings use the configurable short `FETCH_CACHE_TTL_SECONDS` (default: 300 seconds); CRDs, definitions, examples, and Terraform metadata resolved at immutable Git tags are cached for 30 days. `FETCH_CACHE_MAX_ENTRIES` (default: 512) bounds memory use.

## Why this repository exists

Crossplane knowledge is distributed across many repositories and kinds of sources:

- Go API types and runtime implementations
- CustomResourceDefinitions and OpenAPI schemas
- package metadata
- tests and executable examples
- official Crossplane documentation
- community implementations and real-world composition examples

Upjet-based providers add another layer. Their Crossplane managed resources are generated from Terraform provider resources, while the Terraform documentation often contains more details about the underlying cloud APIs and configuration fields.

This repository connects these sources in one versioned catalog without replacing the original documentation.

## Knowledge structure

Knowledge is stored as small Markdown documents under [`catalog/`](catalog/index.md). Each document represents an independently useful concept and includes OKF metadata, provenance in `sources`, keyed claim footnotes, and relationships to related concepts.

Repository validation runs two checks. [`scripts/okf-validate.py`](scripts/okf-validate.py) is the OKF v0.3 reference validator, vendored from the [specification repository](https://github.com/open-knowledge-format/open-knowledge-format/blob/527e81aff55992be21507e97004286789126f88c/skills/okf-generate/scripts/validate.py) and run in strict mode, so any warning fails the build. `okf-ingest` also validates the catalog; it implements the v0.2 rules that v0.3 keeps, and it ingests the catalog for the MCP server.

If the task is to build a Crossplane v2 Composition, start with the
[Composition developer route](catalog/composition-developer-starter.md).
It routes agents through separate API/provider, pipeline/security, and
testing/packaging concepts without pretending that provider-specific schemas or
credentials are universal.

The catalog is intended to be:

- **Source-backed:** important statements link to source code, schemas, tests, examples, or official documentation.
- **Version-aware:** sources are tied to specific repository revisions.
- **Navigable:** overview documents connect related concepts without requiring readers to know the source repository layout.
- **Incremental:** providers, functions, services, documentation areas, and example repositories can be added in focused batches.

## License

This project is licensed under the [Apache License 2.0](LICENSE).
