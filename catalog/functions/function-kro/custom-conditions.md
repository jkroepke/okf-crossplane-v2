---
type: Crossplane Function
title: Set custom XR conditions with function-kro
description: Declare XR conditions in a ResourceGraph with runtime.newCondition, including reserved types, waiting data, and warnings.
resource: https://github.com/crossplane-contrib/function-kro
tags: [crossplane, function, kro, conditions, status, cel, alpha]
generated: { by: "process:crossplane-okf-generation", at: "2026-12-26T19:15:00Z" }
sources:
  - id: author-conditions
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn.go#L633-L685'
    title: 'Custom conditions set on the XR'
  - id: conditions-example
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/example/conditions/composition.yaml#L14-L85'
    title: 'Custom conditions example'
  - id: conditions-example-notes
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/example/conditions/README.md#L3-L38'
    title: 'Conditions example walkthrough'
  - id: conditions-differences
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L80-L92'
    title: 'Condition differences from upstream KRO'
  - id: missing-keys
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L101-L101'
    title: 'Missing condition keys are reported at evaluation'
  - id: rendered-counts-as-ready
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/kro/graphengine/executor/crossplane.go#L294-L309'
    title: 'Only declared readiness waits for creation'
  - id: conditions-tests
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn_test.go#L6013-L6333'
    title: 'Set, waiting, and warning condition tests'
  - id: graph-input-type
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/input/v1alpha1/input.go#L16-L45'
    title: 'ResourceGraph and Graph input types'
  - id: kro-new-condition
    resource: 'https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/website/docs/docs/concepts/rgd/04-status-conditions.md#L22-L49'
    title: 'KRO v0.10.0 runtime.newCondition'
  - id: kro-built-in-conditions
    resource: 'https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/website/docs/docs/concepts/rgd/04-status-conditions.md#L62-L92'
    title: 'KRO v0.10.0 built-in condition lookup'
  - id: kro-condition-lists
    resource: 'https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/website/docs/docs/concepts/rgd/04-status-conditions.md#L94-L128'
    title: 'KRO v0.10.0 one condition per collection item'
  - id: core-system-conditions
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/controller/apiextensions/composite/reconciler.go#L1170-L1184'
    title: 'Crossplane v2.5.0 ignores system conditions from functions'
  - id: core-fatal-conditions
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/controller/apiextensions/composite/reconciler.go#L882-L897'
    title: 'Crossplane v2.5.0 custom conditions after a fatal error'
source_repository: crossplane-contrib/function-kro
source_tag: v0.5.1
source_commit: ceff8b98fc9a963489e94c9ce8d64836eed7ddb8
source_paths: [fn.go, fn_test.go, kro/graphengine/executor/crossplane.go, input/v1alpha1/input.go, example/conditions, patches/UPSTREAM_DIFFERENCES.md]
introduced_in: v0.4.0
supporting_sources:
  - repository: kubernetes-sigs/kro
    tag: v0.10.0
    commit: 3bc58f0e76d9ed57c286696f178058752458134e
    paths: [website/docs/docs/concepts/rgd/04-status-conditions.md]
  - repository: crossplane/crossplane
    tag: v2.5.0
    commit: 90f0698999e9537bc59774f1d9ba541ce112ba55
    paths: [internal/controller/apiextensions/composite/reconciler.go]
release_status: Not verified (GitHub release flag unavailable)
selection_basis: Highest stable semantic-version tag for user-selected candidates
feature_state: Alpha
feature_state_basis: The conditions belong to the kro.fn.crossplane.io/v1alpha1 ResourceGraph input.
---

# Overview

A [ResourceGraph](input.md) can set its own conditions on the XR. Add a
`conditions` list under `status`; each entry is a CEL expression that returns a
condition from `runtime.newCondition`.[^conditions-example][^kro-new-condition]
The [`Graph`](graph-input.md) input has no `status` block, so this feature needs
a ResourceGraph.[^graph-input-type]

# Example

This example is adapted from the KRO documentation (Apache-2.0). It reports
whether a Deployment is available.[^kro-new-condition]

```yaml
apiVersion: kro.fn.crossplane.io/v1alpha1
kind: ResourceGraph
status:
  conditions:
    - |-
      ${runtime.newCondition({
        type: 'WorkloadAvailable',
        status: workload.?status.?availableReplicas.orValue(0) > 0 ? 'True' : 'False',
        reason: 'ReplicaCount',
        message: ''
      })}
resources:
  - id: workload
    template:
      apiVersion: apps/v1
      kind: Deployment
      metadata: {}
      # spec omitted
```

`type` and `status` are required, and `status` is `'True'`, `'False'`, or
`'Unknown'`.[^kro-new-condition] KRO also allows an entry to return a list, for
example one condition per item of a `forEach` collection.[^kro-condition-lists]

# Behavior

- **Target.** Conditions are set on the composite resource
  only.[^author-conditions]
- **Reserved types.** Crossplane owns `Ready`, `Synced`, `Healthy`, `UpToDate`,
  and `Responsive`. The function leaves such a condition out and returns a
  warning.[^conditions-differences][^author-conditions][^conditions-tests]
  Crossplane v2.5.0 would ignore it as well.[^core-system-conditions]
- **Waiting data.** A condition whose data does not exist yet is left out, and
  Crossplane keeps the last value on the XR. The condition can therefore be
  stale.[^author-conditions][^conditions-tests] Give missing fields a default,
  as in the example, when the condition should show `False` instead.
- **Errors.** An expression that fails produces a warning. The other conditions
  are still set, and the run does not fail.[^conditions-tests] A missing
  required key is found only at this point.[^missing-keys]
- **Fatal runs.** When the pipeline returns a fatal result, Crossplane v2.5.0
  sets custom conditions that it did not receive in that run to
  `Unknown`.[^core-fatal-conditions]

# Built-in conditions

`runtime.condition(schema, '<type>')` reads KRO's built-in
conditions.[^kro-built-in-conditions] function-kro only approximates
them:[^conditions-differences][^author-conditions]

| Type | Value in function-kro |
| --- | --- |
| `GraphResolved` | Always `True`. |
| `ResourcesReady`, `Ready` | `True` when every included resource is ready. |
| `InstanceManaged` | Empty. |

Use `ResourcesReady` to combine the overall state with a check of your own. A
resource without `readyWhen` counts as ready as soon as it is rendered, even
before Crossplane creates it, so declare `readyWhen` on each resource that
matters.[^rendered-counts-as-ready]

A custom condition does not change the `Ready` condition of the XR, which
Crossplane sets itself.[^conditions-differences]

# Limitations

Condition expressions read `schema.spec` as plain JSON. A `date-time` field is
a string there, not a CEL timestamp.[^conditions-differences]

# Relationships

The repository has a
[runnable example](https://github.com/crossplane-contrib/function-kro/tree/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/example/conditions)
that renders locally with and without observed
resources.[^conditions-example-notes] See
[graph evaluation](graph-evaluation.md) for how readiness is determined.

[^author-conditions]: [Custom conditions set on the XR](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn.go#L633-L685)
[^conditions-example]: [Custom conditions example](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/example/conditions/composition.yaml#L14-L85)
[^conditions-example-notes]: [Conditions example walkthrough](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/example/conditions/README.md#L3-L38)
[^conditions-differences]: [Condition differences from upstream KRO](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L80-L92)
[^missing-keys]: [Missing condition keys are reported at evaluation](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L101-L101)
[^rendered-counts-as-ready]: [Only declared readiness waits for creation](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/kro/graphengine/executor/crossplane.go#L294-L309)
[^conditions-tests]: [Set, waiting, and warning condition tests](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn_test.go#L6013-L6333)
[^graph-input-type]: [ResourceGraph and Graph input types](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/input/v1alpha1/input.go#L16-L45)
[^kro-new-condition]: [KRO v0.10.0 runtime.newCondition](https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/website/docs/docs/concepts/rgd/04-status-conditions.md#L22-L49)
[^kro-built-in-conditions]: [KRO v0.10.0 built-in condition lookup](https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/website/docs/docs/concepts/rgd/04-status-conditions.md#L62-L92)
[^kro-condition-lists]: [KRO v0.10.0 one condition per collection item](https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/website/docs/docs/concepts/rgd/04-status-conditions.md#L94-L128)
[^core-system-conditions]: [Crossplane v2.5.0 ignores system conditions from functions](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/controller/apiextensions/composite/reconciler.go#L1170-L1184)
[^core-fatal-conditions]: [Crossplane v2.5.0 custom conditions after a fatal error](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/controller/apiextensions/composite/reconciler.go#L882-L897)
