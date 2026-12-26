---
type: Crossplane Function
title: function-kro
description: Run KRO-style YAML and CEL resource graphs as a Crossplane Composition pipeline step.
resource: https://github.com/crossplane-contrib/function-kro
tags: [crossplane, function, composition, kro, cel]
generated: { by: "process:crossplane-okf-generation", at: "2026-12-26T18:15:00Z" }
sources:
  - id: package-metadata
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/package/crossplane.yaml#L2-L6'
    title: 'Function package metadata'
  - id: pipeline-usage
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/README.md#L11-L65'
    title: 'Embedded KRO and ResourceGraph pipeline usage'
  - id: graph-usage
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/README.md#L67-L97'
    title: 'Graph input usage'
  - id: selected-dependencies
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/go.mod#L7-L12'
    title: 'Selected dependencies'
  - id: upstream-differences
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L1-L5'
    title: 'How function-kro differs from upstream KRO'
  - id: collection-limit-flags
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/main.go#L22-L24'
    title: 'Feature gate and collection limit flags'
  - id: kro-versioned-docs
    resource: 'https://github.com/kubernetes-sigs/kro/tree/3bc58f0e76d9ed57c286696f178058752458134e/website/docs'
    title: 'KRO v0.10.0 documentation tree'
source_repository: crossplane-contrib/function-kro
source_tag: v0.5.1
source_commit: ceff8b98fc9a963489e94c9ce8d64836eed7ddb8
source_paths: [README.md, package/crossplane.yaml, go.mod, main.go, patches/UPSTREAM_DIFFERENCES.md]
supporting_sources:
  - repository: kubernetes-sigs/kro
    tag: v0.10.0
    commit: 3bc58f0e76d9ed57c286696f178058752458134e
    paths: [website/docs]
release_status: Not verified (GitHub release flag unavailable)
selection_basis: Highest stable semantic-version tag for user-selected candidates
feature_state: Not stated by selected sources
---

# Overview

`function-kro` is packaged as a Crossplane `Function` named `function-kro`. A
Composition pipeline step passes it one of two inputs: a
[`ResourceGraph`](input.md) or a [`Graph`](graph-input.md).[^package-metadata][^pipeline-usage][^graph-usage]

The selected release is `v0.5.1` at
`ceff8b98fc9a963489e94c9ce8d64836eed7ddb8`, the highest semantic-version tag without a
prerelease suffix. The previously documented v0.3.0 was marked as a prerelease
on GitHub. Whether v0.5.1 carries the same mark could not be verified, so check
the release page before you treat it as stable. Package feature state is
**Not stated by selected sources**.

# KRO dependency

The release depends on `github.com/kubernetes-sigs/kro`
`v0.10.0`.[^selected-dependencies] KRO terminology and documented expression
semantics in this catalog use only the matching documentation at commit
`3bc58f0e76d9ed57c286696f178058752458134e`.[^kro-versioned-docs]

KRO is embedded; composition authors do not install the standalone KRO
controller.[^pipeline-usage] The README claims full feature parity, but the
repository also lists where the behavior differs from upstream KRO. Read
[graph evaluation](graph-evaluation.md) before you move a
ResourceGraphDefinition or a KRO Graph.[^pipeline-usage][^upstream-differences]
CRD generation, permissions, and the lifecycle of the upstream controller do
not apply to function-kro.

# Pipeline placement

Place the function in `spec.pipeline` and reference the installed Function
object by name. Both inputs use `kro.fn.crossplane.io/v1alpha1`.[^pipeline-usage][^graph-usage]

The process flags `--rgd-max-collection-size` (default 1000) and
`--rgd-max-collection-dim-size` (default 10) limit `forEach`
collections.[^collection-limit-flags]

The selected source does not provide an immutable package image reference or a
package-installation command, so this catalog does not invent one.

# Relationships

See [graph evaluation](graph-evaluation.md) for schemas, resource names,
readiness, external references, and XR status.

[^package-metadata]: [Function package metadata](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/package/crossplane.yaml#L2-L6)
[^pipeline-usage]: [Embedded KRO and ResourceGraph pipeline usage](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/README.md#L11-L65)
[^graph-usage]: [Graph input usage](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/README.md#L67-L97)
[^selected-dependencies]: [Selected dependencies](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/go.mod#L7-L12)
[^upstream-differences]: [How function-kro differs from upstream KRO](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L1-L5)
[^collection-limit-flags]: [Feature gate and collection limit flags](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/main.go#L22-L24)
[^kro-versioned-docs]: [KRO v0.10.0 documentation tree](https://github.com/kubernetes-sigs/kro/tree/3bc58f0e76d9ed57c286696f178058752458134e/website/docs)
