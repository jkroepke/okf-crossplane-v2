---
type: Crossplane Function
title: function-kro graph evaluation
description: Schema requests, dependency gating, resource names, readiness, XR status, and failure behavior of function-kro, including differences from upstream KRO.
resource: https://github.com/crossplane-contrib/function-kro
tags: [crossplane, function, kro, graph, desired-state, readiness, status, alpha]
generated: { by: "process:crossplane-okf-generation", at: "2026-12-26T18:15:00Z" }
sources:
  - id: schema-request-flow
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn.go#L95-L117'
    title: 'Schema request flow'
  - id: schema-kinds
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn.go#L332-L350'
    title: 'Kinds that need a schema'
  - id: schema-capability-paths
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn.go#L352-L379'
    title: 'Required-schema and CRD fallback paths'
  - id: readiness-gating
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/kro/graphengine/executor/crossplane.go#L94-L120'
    title: 'Graph walk with readiness gating'
  - id: gating-tests
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn_test.go#L2454-L2693'
    title: 'Dependent waits for readyWhen; existing dependent is kept'
  - id: rendered-fields-test
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn_test.go#L3590-L3719'
    title: 'Dependent uses rendered fields and waits for observed ones'
  - id: waiting-existing-resource
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L25-L27'
    title: 'Waiting resources that exist still get updates'
  - id: preserve-existing
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/kro/graphengine/executor/crossplane.go#L401-L446'
    title: 'Existing resources stay in desired state'
  - id: not-renderable
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L9-L23'
    title: 'Existing resource that cannot be rendered fails the run'
  - id: fatal-handling
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn.go#L226-L242'
    title: 'Fatal result and external fetch exception'
  - id: hard-error
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L29-L31'
    title: 'A hard error in one resource fails the run'
  - id: desired-emission
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/kro/graphengine/executor/crossplane.go#L223-L309'
    title: 'Desired resources, collection names, and name conflicts'
  - id: observed-values
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L33-L39'
    title: 'Rendered and observed values seen by dependents'
  - id: mark-ready
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/kro/graphengine/executor/crossplane.go#L474-L490'
    title: 'Readiness on desired resources'
  - id: external-get-list
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/kro/graphengine/executor/crossplane.go#L146-L221'
    title: 'External references as required resources'
  - id: desired-xr
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn.go#L601-L631'
    title: 'Desired XR kept from earlier steps'
  - id: status-seed
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn.go#L211-L216'
    title: 'Status starts from earlier steps'
  - id: desired-merge
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn.go#L244-L258'
    title: 'Desired composed resources merged over earlier steps'
  - id: earlier-steps-test
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn_test.go#L725-L855'
    title: 'Desired state from earlier steps is preserved'
  - id: status-unchecked
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L41-L43'
    title: 'XR status is not checked against the XRD'
  - id: same-name-items
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L45-L49'
    title: 'Collection items with the same name fail the run'
  - id: scope-inference
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L51-L60'
    title: 'Resource scope is inferred'
  - id: validation-not-run
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L94-L101'
    title: 'Upstream validation that does not run'
  - id: kro-dependencies
    resource: 'https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/website/docs/docs/concepts/expressions/03-dependencies-ordering.md#L5-L35'
    title: 'KRO v0.10.0 dependency inference'
source_repository: crossplane-contrib/function-kro
source_tag: v0.5.1
source_commit: ceff8b98fc9a963489e94c9ce8d64836eed7ddb8
source_paths: [fn.go, fn_test.go, kro/graphengine/executor/crossplane.go, patches/UPSTREAM_DIFFERENCES.md]
supporting_sources:
  - repository: kubernetes-sigs/kro
    tag: v0.10.0
    commit: 3bc58f0e76d9ed57c286696f178058752458134e
    paths: [website/docs/docs/concepts]
release_status: Not verified (GitHub release flag unavailable)
selection_basis: Highest stable semantic-version tag for user-selected candidates
feature_state: Alpha
feature_state_basis: This behavior requires a kro.fn.crossplane.io/v1alpha1 input.
---

# Overview

On each call the function reads its [ResourceGraph](input.md) or
[Graph](graph-input.md) input and the observed XR, requests schemas, evaluates
the graph in dependency order, and returns desired composed resources and the
XR status.[^schema-request-flow][^readiness-gating][^desired-merge] A CEL
reference from one resource to another is a dependency.[^kro-dependencies]

This behavior is **Alpha** because it requires a `v1alpha1` input.

# Schemas

When Crossplane advertises `required_schemas` (v2.2 and later), the function
requests a schema for the XR and for every kind that the graph names
literally. Without that capability it requests the matching CRDs as required
resources.[^schema-capability-paths] A kind computed by CEL needs no
schema.[^schema-kinds]
Until the schemas arrive, it returns only its requirements.[^schema-request-flow]

# Dependencies and waiting

- A new resource is held back until every resource it reads is ready. If the
  dependency has `readyWhen`, those expressions must be
  true.[^readiness-gating][^gating-tests] Without `readyWhen`, the dependent
  waits only for the fields it reads.[^rendered-fields-test]
- A resource that already exists stays in desired state while a dependency is
  not ready, and it still receives template changes. Leaving it out would make
  Crossplane delete it.[^waiting-existing-resource][^preserve-existing][^gating-tests]
- Before Crossplane has created a resource, dependents read the rendered
  values. Afterwards they read the last observed values. For one call after a
  template change, dependents and `readyWhen` therefore still see the old
  value.[^observed-values]

# Names and readiness

A single resource uses its ID as the composed resource name. A `forEach` item
uses `{id}-{metadata.name}`.[^desired-emission] Two items with the same
`metadata.name` in different namespaces would share a name, so the function
returns an error for the whole XR.[^same-name-items][^desired-emission]

With `readyWhen`, the function marks a resource ready or not ready. A resource
that Crossplane has not created yet is not ready. Without `readyWhen`, readiness
stays unspecified, so a later step such as
[function-auto-ready](../function-auto-ready/index.md) can decide it.[^mark-ready][^desired-emission]

# External references

External references become Crossplane required resources and never appear in
desired state. Crossplane receives only the exact labels of a selector; the
function applies `matchExpressions` itself. A selector with only
`matchExpressions` therefore makes Crossplane fetch every object of that kind
in the selected scope.[^external-get-list]

# XR status

The desired XR starts from what earlier pipeline steps returned, including
their status and readiness. The function merges its own status fields over it.
Composed resources from earlier steps are kept too, and a resource with the
same name is replaced.[^status-seed][^desired-xr][^desired-merge][^earlier-steps-test]

Status fields that still wait for data are left out.[^not-renderable] The
function does not compare status fields with the XRD, so a field that the XRD
does not declare is not reported when the graph compiles.[^status-unchecked]

# Failures

| Situation | Result |
| --- | --- |
| An existing resource can no longer be rendered | Fatal. Crossplane applies nothing and marks the XR `Synced=False`.[^not-renderable] |
| One resource has an error that waiting cannot fix, such as a CEL evaluation error | Fatal for the whole run.[^hard-error] |
| Crossplane has not fetched an external reference yet | Not fatal; the function waits for the next call.[^fatal-handling] |

The first case can block an XR until someone acts. It happens when an existing
resource needs data that only a resource not yet created can supply. An example
is a resource that maps over all items of a collection and reads their status:
adding an item blocks the run, so the new item is never created.[^not-renderable]

# Limitations

- **Scope is inferred.** For a namespaced XR every kind counts as namespaced.
  For a cluster-scoped XR a kind is namespaced only when a template or external
  reference sets a namespace.[^scope-inference]
- **Upstream validation does not run.** Type errors, unknown references, cycles,
  and duplicate IDs are still found, but reserved IDs and IDs that are not
  lowerCamelCase are accepted.[^validation-not-run]

[^schema-request-flow]: [Schema request flow](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn.go#L95-L117)
[^schema-kinds]: [Kinds that need a schema](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn.go#L332-L350)
[^schema-capability-paths]: [Required-schema and CRD fallback paths](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn.go#L352-L379)
[^readiness-gating]: [Graph walk with readiness gating](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/kro/graphengine/executor/crossplane.go#L94-L120)
[^gating-tests]: [Dependent waits for readyWhen; existing dependent is kept](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn_test.go#L2454-L2693)
[^rendered-fields-test]: [Dependent uses rendered fields and waits for observed ones](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn_test.go#L3590-L3719)
[^waiting-existing-resource]: [Waiting resources that exist still get updates](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L25-L27)
[^preserve-existing]: [Existing resources stay in desired state](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/kro/graphengine/executor/crossplane.go#L401-L446)
[^not-renderable]: [Existing resource that cannot be rendered fails the run](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L9-L23)
[^fatal-handling]: [Fatal result and external fetch exception](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn.go#L226-L242)
[^hard-error]: [A hard error in one resource fails the run](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L29-L31)
[^desired-emission]: [Desired resources, collection names, and name conflicts](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/kro/graphengine/executor/crossplane.go#L223-L309)
[^observed-values]: [Rendered and observed values seen by dependents](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L33-L39)
[^mark-ready]: [Readiness on desired resources](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/kro/graphengine/executor/crossplane.go#L474-L490)
[^external-get-list]: [External references as required resources](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/kro/graphengine/executor/crossplane.go#L146-L221)
[^desired-xr]: [Desired XR kept from earlier steps](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn.go#L601-L631)
[^status-seed]: [Status starts from earlier steps](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn.go#L211-L216)
[^desired-merge]: [Desired composed resources merged over earlier steps](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn.go#L244-L258)
[^earlier-steps-test]: [Desired state from earlier steps is preserved](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn_test.go#L725-L855)
[^status-unchecked]: [XR status is not checked against the XRD](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L41-L43)
[^same-name-items]: [Collection items with the same name fail the run](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L45-L49)
[^scope-inference]: [Resource scope is inferred](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L51-L60)
[^validation-not-run]: [Upstream validation that does not run](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L94-L101)
[^kro-dependencies]: [KRO v0.10.0 dependency inference](https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/website/docs/docs/concepts/expressions/03-dependencies-ordering.md#L5-L35)
