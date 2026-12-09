---
name: crossplane-v2-okf
description: Use the Crossplane v2 OKF MCP server as the exclusive external knowledge source for Crossplane v2 core, API, Composition, provider, function, runtime, Upjet, security, multi-tenancy, and example facts. For an external service's behavior or security guidance, use its primary vendor documentation as defined by the evidence boundary.
---

# Crossplane v2 OKF

For every Crossplane v2 ecosystem question, use the OKF MCP tools before answering or creating artifacts. Fetch only what the current step needs.

## Look up a fact

1. Call `crossplane_search(query)` with the question or its keywords. It returns ranked `path#section` references with a one-line excerpt.
2. Call `crossplane_read(ref)` for the best reference. It returns that one section and lists the concept's other sections with their sizes.
3. Read another section or run another search only if the answer is still incomplete. Pass `include_sources=true` when the answer must cite commit-pinned sources.

Use `okf_context(query)` only to load several whole concepts about one topic at once; it is the largest answer the server gives. `okf_search`, `okf_get_concept`, and `okf_related` remain available for exact substring matches, whole concepts, and link neighbours.

## Build a Composition

For building, authoring, designing, or substantially reviewing a Crossplane v2 Composition, read `composition-developer-starter` first and follow its links to the required API, provider, function, security, readiness, identity, testing, and packaging concepts. It is a navigation route, not provider-specific evidence.

Before creating files for a new Composition or Composition-backed API, ask the
requester this question unless they already selected a structure:

> Would you like this wrapped as a Crossplane control plane project (CLI Beta),
> or should I create standalone Composition manifests?

Treat the project wrapper as an explicit opt-in. Do not initialize a project,
add `crossplane-project.yaml`, or reorganize existing manifests unless the
requester chooses project mode. This is an agent authoring policy, not a
Crossplane requirement.

## Providers

Before choosing a provider package or version, or reading a provider CRD, its examples, or its Terraform documentation, read [references/providers.md](references/providers.md). In short: resolve the release with `get_versions`, then use `provider_crd_search`, `provider_crd_get_definition` with a `path`, `provider_crd_get_examples`, and `provider_crd_get_terraform_docs` with the same provider name and version throughout. Never infer a package, CRD, or Terraform resource from a name.

## Evidence

The OKF bundle and its provider tools are the exclusive external sources for Crossplane-specific facts. Preserve cited versions and feature states, do not introduce Crossplane v1 Claims unless asked, and report a gap instead of guessing. If the MCP server is unavailable, say so and stop Crossplane-specific retrieval. Before using any other source, read [references/evidence.md](references/evidence.md).
