---
type: Crossplane Function Input
title: function-kro Graph input
description: Author the Alpha Graph input with computed values, nested graphs, computed kinds, and XR status patches.
resource: https://github.com/crossplane-contrib/function-kro
tags: [crossplane, function, kro, graph, cel, alpha]
generated: { by: "process:crossplane-okf-generation", at: "2026-12-26T18:15:00Z" }
sources:
  - id: graph-type
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/input/v1alpha1/input.go#L34-L45'
    title: 'Graph input type'
  - id: graph-schema
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/package/input/kro.fn.crossplane.io_graphs.yaml#L43-L207'
    title: 'Packaged Graph schema'
  - id: graph-readme
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/README.md#L67-L97'
    title: 'Graph input usage'
  - id: graph-example
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/example/graph/composition.yaml#L14-L164'
    title: 'Two-tier Graph example'
  - id: graph-example-render
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/example/graph/README.md#L18-L46'
    title: 'Graph example render walkthrough'
  - id: schema-node
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/engine.go#L51-L78'
    title: 'XR added as the schema node'
  - id: graph-differences
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L62-L78'
    title: 'Graph input differences from upstream KRO'
  - id: computed-kind-scope
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L55-L55'
    title: 'Scope of a computed kind'
  - id: readiness-gating
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/kro/graphengine/executor/crossplane.go#L94-L120'
    title: 'Readiness gating for every input'
  - id: composed-name
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/kro/graphengine/executor/crossplane.go#L122-L128'
    title: 'Composed names of nested nodes'
  - id: patch-capture
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/kro/graphengine/executor/crossplane.go#L343-L399'
    title: 'XR status patch checks and merge'
  - id: graph-tests
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn_test.go#L4181-L4362'
    title: 'Computed value and nested graph tests'
  - id: patch-tests
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn_test.go#L5234-L5586'
    title: 'Status patch tests'
  - id: computed-kind-tests
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn_test.go#L5587-L5748'
    title: 'Computed kind tests'
  - id: kro-graph-nodes
    resource: 'https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/website/docs/docs/concepts/graph/02-nodes.md#L7-L42'
    title: 'KRO v0.10.0 Graph nodes'
  - id: required-manifest-fields
    resource: 'https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/pkg/graphengine/compiler/context.go#L526-L551'
    title: 'KRO v0.10.0 required manifest fields'
  - id: kro-graph-modifiers
    resource: 'https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/website/docs/docs/concepts/graph/03-modifiers.md#L12-L33'
    title: 'KRO v0.10.0 modifiers by node kind'
  - id: kro-graph-scopes
    resource: 'https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/website/docs/docs/concepts/graph/04-scopes-and-nesting.md#L61-L86'
    title: 'KRO v0.10.0 scoping rules'
  - id: kro-graph-readiness
    resource: 'https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/website/docs/docs/concepts/graph/03-modifiers.md#L71-L77'
    title: 'KRO v0.10.0 Graph readiness does not gate'
  - id: kro-dynamic-types
    resource: 'https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/website/docs/docs/concepts/graph/02-nodes.md#L241-L271'
    title: 'KRO v0.10.0 dynamic types'
source_repository: crossplane-contrib/function-kro
source_tag: v0.5.1
source_commit: ceff8b98fc9a963489e94c9ce8d64836eed7ddb8
source_paths: [input/v1alpha1/input.go, package/input/kro.fn.crossplane.io_graphs.yaml, README.md, example/graph, engine.go, fn_test.go, kro/graphengine/executor/crossplane.go, patches/UPSTREAM_DIFFERENCES.md]
introduced_in: v0.5.0
supporting_sources:
  - repository: kubernetes-sigs/kro
    tag: v0.10.0
    commit: 3bc58f0e76d9ed57c286696f178058752458134e
    paths: [website/docs/docs/concepts/graph, pkg/graphengine/compiler/context.go]
release_status: Not verified (GitHub release flag unavailable)
selection_basis: Highest stable semantic-version tag for user-selected candidates
feature_state: Alpha
feature_state_basis: The Function input API is served only as kro.fn.crossplane.io/v1alpha1.
---

# Overview

`Graph` is the second input kind of `kro.fn.crossplane.io/v1alpha1`. It mirrors
KRO's Graph API and holds a list of `nodes`.[^graph-type][^graph-readme] Use it
instead of a [ResourceGraph](input.md) when you need a value computed once,
nested groups, or a kind chosen by an expression.

# Nodes

Each node has an `id` of letters and digits that starts with a letter, and
exactly one of these fields:[^graph-schema][^kro-graph-nodes]

| Field | Purpose in function-kro |
| --- | --- |
| `template` | Compose a resource. It needs `apiVersion`, `kind`, and a `metadata` object, which may be empty.[^required-manifest-fields] |
| `ref` | Read an existing resource by `name` or `selector`. |
| `def` | Compute a value without a resource. |
| `graph` | Nest another list of `nodes` under this ID. |
| `patch` | Set fields in the status of the XR. |

KRO documents which modifiers each kind accepts: `graph` accepts none, `ref`
does not accept `forEach`, and `patch` does not accept
`readyWhen`.[^kro-graph-modifiers]

# Example

This example is adapted from the function-kro README and its graph example
(Apache-2.0). It sizes a Deployment from one computed value and reports its
replicas on the XR.[^graph-readme][^graph-example]

```yaml
apiVersion: kro.fn.crossplane.io/v1alpha1
kind: Graph
nodes:
  - id: settings
    def:
      replicas: '${schema.spec.environment == "prod" ? 3 : 1}'
  - id: backend
    graph:
      nodes:
        - id: workload
          template:
            apiVersion: apps/v1
            kind: Deployment
            metadata: {}
            spec:
              replicas: ${settings.replicas}
              # selector and pod template omitted
          readyWhen:
            - ${workload.status.?readyReplicas.orValue(0) == workload.spec.replicas}
  - id: xrStatus
    patch:
      apiVersion: plattform.example.com/v1alpha1
      kind: App
      metadata:
        name: ${schema.metadata.name}
      status:
        readyReplicas: ${backend.workload.status.?readyReplicas.orValue(0)}
```

# Behavior

- **XR access.** The function adds the XR as a node named `schema`, so
  expressions read `${schema.spec...}` as in a ResourceGraph. A Graph cannot
  define its own `schema` node. Upstream KRO Graphs have no such
  variable.[^schema-node][^graph-differences]
- **Nested graphs.** A nested node may read nodes of the enclosing graph. Other
  nodes reach it through the graph ID, such as `backend.workload`. One
  expression cannot mix nodes of both levels.[^kro-graph-scopes] The composed
  resource name joins the IDs with `-`, such as
  `backend-workload`.[^composed-name][^graph-tests]
- **Readiness.** `readyWhen` holds back new dependents, as in a ResourceGraph.
  In upstream KRO a Graph does not wait for `readyWhen`, so an existing KRO
  Graph can behave differently here.[^readiness-gating][^graph-example-render][^kro-graph-readiness]
- **Computed kinds.** `apiVersion` and `kind` may be expressions. The function
  requests no schema for such a node, and KRO does not check its expressions
  against one.[^computed-kind-tests][^kro-dynamic-types]
- **Status patches.** A patch must target the XR and may set only `status`.
  Anything else is fatal. Several patches are merged.[^patch-capture][^patch-tests]
  A patch that still waits for data keeps writing the values it can
  render.[^graph-differences]

# Limitations

- **Changing a computed kind leaves the old resource behind.** The composed
  resource name stays the same, so Crossplane creates the new resource and
  stops tracking the old one. It is deleted only together with the
  XR.[^graph-differences]
- **A computed kind gets the scope of the XR**, namespaced or
  cluster-scoped.[^computed-kind-scope]
- KRO's own Graph controller, its feature gate, and its ServiceAccount
  settings do not apply; the packaged input has only `nodes`.[^graph-schema]

# Relationships

The [upstream example](https://github.com/crossplane-contrib/function-kro/tree/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/example/graph)
composes a two-tier web application with two nested graphs and status
patches.[^graph-example] See [graph evaluation](graph-evaluation.md) for schema
requests, names, waiting, and failures.

[^graph-type]: [Graph input type](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/input/v1alpha1/input.go#L34-L45)
[^graph-schema]: [Packaged Graph schema](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/package/input/kro.fn.crossplane.io_graphs.yaml#L43-L207)
[^graph-readme]: [Graph input usage](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/README.md#L67-L97)
[^graph-example]: [Two-tier Graph example](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/example/graph/composition.yaml#L14-L164)
[^graph-example-render]: [Graph example render walkthrough](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/example/graph/README.md#L18-L46)
[^schema-node]: [XR added as the schema node](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/engine.go#L51-L78)
[^graph-differences]: [Graph input differences from upstream KRO](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L62-L78)
[^computed-kind-scope]: [Scope of a computed kind](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L55-L55)
[^readiness-gating]: [Readiness gating for every input](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/kro/graphengine/executor/crossplane.go#L94-L120)
[^composed-name]: [Composed names of nested nodes](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/kro/graphengine/executor/crossplane.go#L122-L128)
[^patch-capture]: [XR status patch checks and merge](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/kro/graphengine/executor/crossplane.go#L343-L399)
[^graph-tests]: [Computed value and nested graph tests](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn_test.go#L4181-L4362)
[^patch-tests]: [Status patch tests](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn_test.go#L5234-L5586)
[^computed-kind-tests]: [Computed kind tests](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn_test.go#L5587-L5748)
[^kro-graph-nodes]: [KRO v0.10.0 Graph nodes](https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/website/docs/docs/concepts/graph/02-nodes.md#L7-L42)
[^required-manifest-fields]: [KRO v0.10.0 required manifest fields](https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/pkg/graphengine/compiler/context.go#L526-L551)
[^kro-graph-modifiers]: [KRO v0.10.0 modifiers by node kind](https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/website/docs/docs/concepts/graph/03-modifiers.md#L12-L33)
[^kro-graph-scopes]: [KRO v0.10.0 scoping rules](https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/website/docs/docs/concepts/graph/04-scopes-and-nesting.md#L61-L86)
[^kro-graph-readiness]: [KRO v0.10.0 Graph readiness does not gate](https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/website/docs/docs/concepts/graph/03-modifiers.md#L71-L77)
[^kro-dynamic-types]: [KRO v0.10.0 dynamic types](https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/website/docs/docs/concepts/graph/02-nodes.md#L241-L271)
