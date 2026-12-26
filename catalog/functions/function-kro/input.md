---
type: Crossplane Function Input
title: function-kro ResourceGraph input
description: Author Alpha ResourceGraph inputs with templates, external references, collections, conditions, readiness, status, and CEL expressions.
resource: https://github.com/crossplane-contrib/function-kro
tags: [crossplane, function, kro, resource-graph, cel, alpha]
generated: { by: "process:crossplane-okf-generation", at: "2026-12-26T19:15:00Z" }
sources:
  - id: input-type
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/input/v1alpha1/input.go#L13-L32'
    title: 'ResourceGraph input type'
  - id: packaged-schema
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/package/input/kro.fn.crossplane.io_resourcegraphs.yaml#L43-L170'
    title: 'Packaged ResourceGraph schema'
  - id: readme-expressions
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/README.md#L20-L65'
    title: 'ResourceGraph example'
  - id: readme-cel
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/README.md#L120-L133'
    title: 'CEL expression overview'
  - id: external-ref-metadata
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/package/input/kro.fn.crossplane.io_resourcegraphs.yaml#L67-L92'
    title: 'External reference name and selector schema'
  - id: xr-status-not-readable
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/engine.go#L236-L255'
    title: 'XR schema for CEL without status'
  - id: dynamic-kind-refused
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn.go#L183-L188'
    title: 'CEL in apiVersion or kind refused for ResourceGraph'
  - id: dimension-limit
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn.go#L133-L140'
    title: 'forEach dimension limit'
  - id: conditions-example
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/example/conditions/composition.yaml#L14-L45'
    title: 'Custom conditions example'
  - id: kro-resource-basics
    resource: 'https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/website/docs/docs/concepts/rgd/03-resource-basics.md#L12-L108'
    title: 'KRO v0.10.0 resource basics'
  - id: required-manifest-fields
    resource: 'https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/pkg/graphengine/compiler/context.go#L526-L551'
    title: 'KRO v0.10.0 required manifest fields'
  - id: kro-cel-expressions
    resource: 'https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/website/docs/docs/concepts/expressions/01-cel-expressions.md#L34-L114'
    title: 'KRO v0.10.0 CEL expressions'
source_repository: crossplane-contrib/function-kro
source_tag: v0.5.1
source_commit: ceff8b98fc9a963489e94c9ce8d64836eed7ddb8
source_paths: [input/v1alpha1/input.go, package/input/kro.fn.crossplane.io_resourcegraphs.yaml, README.md, engine.go, fn.go, example/conditions]
supporting_sources:
  - repository: kubernetes-sigs/kro
    tag: v0.10.0
    commit: 3bc58f0e76d9ed57c286696f178058752458134e
    paths: [website/docs/docs/concepts, pkg/graphengine/compiler/context.go]
release_status: Not verified (GitHub release flag unavailable)
selection_basis: Highest stable semantic-version tag for user-selected candidates
feature_state: Alpha
feature_state_basis: The Function input API is served only as kro.fn.crossplane.io/v1alpha1.
---

# Overview

`ResourceGraph` in `kro.fn.crossplane.io/v1alpha1` mirrors KRO's
ResourceGraphDefinition. Its generated CRD describes the input schema but is
never installed as a custom resource.[^input-type] The other accepted kind is
[`Graph`](graph-input.md).

This input API is **Alpha** because its served version is `v1alpha1`. That
applies to the input and to patterns that need it, not to the
[function package](package.md).

# Schema

The top-level `status` and `resources` fields are optional. `status` is an
object of CEL projections onto the XR status; `resources` is a list of resource
definitions.[^input-type][^packaged-schema] A `conditions` list under `status`
sets [custom XR conditions](custom-conditions.md).[^conditions-example]

| Resource field | Contract |
| --- | --- |
| `id` | Required identifier used by CEL references. |
| `template` | Kubernetes manifest to create. It needs `apiVersion`, `kind`, and a `metadata` object, which may be empty.[^required-manifest-fields] Exactly one of `template` or `externalRef` is required. |
| `externalRef` | Existing resource to read. Requires `apiVersion`, `kind`, and `metadata`. |
| `forEach` | List of single-entry iterator maps. Each expression produces an array, and several entries form a Cartesian product. |
| `includeWhen` | CEL expressions that must all be true for the resource to be included. They may read the XR and other resources. |
| `readyWhen` | CEL expressions that must all be true for the resource to be ready. In a collection, `each` is one item. |

Each `includeWhen` and `readyWhen` entry is one expression wrapped in
`${...}`.[^packaged-schema] A `forEach` with more dimensions than the function
allows, 10 by default, is a fatal error.[^dimension-limit]

# CEL expressions

Expressions read the XR through `schema` and other resources by
ID.[^readme-expressions][^readme-cel] A field that holds only one expression
takes the result with its CEL type. An expression inside a longer string must
return a string.[^kro-cel-expressions] KRO documents resource IDs and
templates in more detail.[^kro-resource-basics]

- Resources cannot read `schema.status`; the function removes the XR status
  from the CEL type of `schema`.[^xr-status-not-readable]
- `schema.context` holds the [function context](context-values.md) from earlier
  pipeline steps.[^readme-cel]
- `apiVersion` and `kind` must be literal in a ResourceGraph. CEL there is a
  fatal error. Use a [`Graph`](graph-input.md) when the kind must be
  computed.[^dynamic-kind-refused]

# External references

`externalRef.metadata` takes either `name` or `selector`. The schema states that
they are mutually exclusive but has no validation rule for it. `selector` is a
label selector or one CEL expression that returns one.[^external-ref-metadata]

A named reference without `namespace` uses the namespace of the XR. A selector
without `namespace` reads all namespaces, so set `namespace` to keep the read
scope small.[^external-ref-metadata]

# Relationships

See [graph evaluation](graph-evaluation.md) for how the function obtains
schemas, evaluates these fields, names desired resources, reports readiness,
and projects status.

[^input-type]: [ResourceGraph input type](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/input/v1alpha1/input.go#L13-L32)
[^packaged-schema]: [Packaged ResourceGraph schema](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/package/input/kro.fn.crossplane.io_resourcegraphs.yaml#L43-L170)
[^readme-expressions]: [ResourceGraph example](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/README.md#L20-L65)
[^readme-cel]: [CEL expression overview](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/README.md#L120-L133)
[^external-ref-metadata]: [External reference name and selector schema](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/package/input/kro.fn.crossplane.io_resourcegraphs.yaml#L67-L92)
[^xr-status-not-readable]: [XR schema for CEL without status](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/engine.go#L236-L255)
[^dynamic-kind-refused]: [CEL in apiVersion or kind refused for ResourceGraph](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn.go#L183-L188)
[^dimension-limit]: [forEach dimension limit](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn.go#L133-L140)
[^conditions-example]: [Custom conditions example](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/example/conditions/composition.yaml#L14-L45)
[^kro-resource-basics]: [KRO v0.10.0 resource basics](https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/website/docs/docs/concepts/rgd/03-resource-basics.md#L12-L108)
[^required-manifest-fields]: [KRO v0.10.0 required manifest fields](https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/pkg/graphengine/compiler/context.go#L526-L551)
[^kro-cel-expressions]: [KRO v0.10.0 CEL expressions](https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/website/docs/docs/concepts/expressions/01-cel-expressions.md#L34-L114)
