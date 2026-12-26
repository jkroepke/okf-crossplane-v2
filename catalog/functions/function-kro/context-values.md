---
type: Crossplane Function
title: Read function context in function-kro
description: Read values that earlier pipeline steps wrote to the function context, such as EnvironmentConfig data, through schema.context in CEL.
resource: https://github.com/crossplane-contrib/function-kro
tags: [crossplane, function, kro, context, environment-config, cel, alpha]
generated: { by: "process:crossplane-okf-generation", at: "2026-12-26T18:45:00Z" }
sources:
  - id: context-schema
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn.go#L119-L131'
    title: 'Function context exposed as schema.context'
  - id: context-copy
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn.go#L149-L162'
    title: 'Context values decoded for CEL'
  - id: context-readme
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/README.md#L120-L133'
    title: 'CEL expression overview'
  - id: context-example
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/example/context/composition.yaml#L10-L73'
    title: 'EnvironmentConfig context example'
  - id: context-example-notes
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/example/context/README.md#L3-L16'
    title: 'Bracket syntax and null values'
  - id: context-tests
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn_test.go#L3720-L3978'
    title: 'Context value and null value tests'
  - id: graph-context-test
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn_test.go#L5138-L5233'
    title: 'Context in a Graph input'
  - id: missing-data-errors
    resource: 'https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/pkg/graphengine/runtime/errors.go#L23-L64'
    title: 'KRO v0.10.0 missing-data errors'
  - id: not-renderable
    resource: 'https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L9-L23'
    title: 'Existing resource that cannot be rendered fails the run'
source_repository: crossplane-contrib/function-kro
source_tag: v0.5.1
source_commit: ceff8b98fc9a963489e94c9ce8d64836eed7ddb8
source_paths: [fn.go, fn_test.go, README.md, example/context, patches/UPSTREAM_DIFFERENCES.md]
introduced_in: v0.4.0
supporting_sources:
  - repository: kubernetes-sigs/kro
    tag: v0.10.0
    commit: 3bc58f0e76d9ed57c286696f178058752458134e
    paths: [pkg/graphengine/runtime/errors.go]
release_status: Not verified (GitHub release flag unavailable)
selection_basis: Highest stable semantic-version tag for user-selected candidates
feature_state: Alpha
feature_state_basis: Reading the context requires a kro.fn.crossplane.io/v1alpha1 input.
---

# Overview

CEL expressions read the function context through `schema.context`. The context
holds what earlier pipeline steps wrote, so a graph can use values from an
EnvironmentConfig or another function without copying them into the
XR.[^context-schema][^context-readme] It works in both the
[ResourceGraph](input.md) and the [Graph](graph-input.md)
input.[^context-tests][^graph-context-test]

# Example

This original example puts
[function-environment-configs](../function-environment-configs/index.md) first
and reads its result from the key `apiextensions.crossplane.io/environment`.

```yaml
pipeline:
  - step: environment
    functionRef:
      name: function-environment-configs
    input:
      apiVersion: environmentconfigs.fn.crossplane.io/v1beta1
      kind: Input
      spec:
        environmentConfigs:
          - type: Reference
            ref:
              name: cluster-defaults
  - step: resources
    functionRef:
      name: function-kro
    input:
      apiVersion: kro.fn.crossplane.io/v1alpha1
      kind: ResourceGraph
      resources:
        - id: settings
          template:
            apiVersion: v1
            kind: ConfigMap
            metadata: {}
            data:
              region: ${schema.context["apiextensions.crossplane.io/environment"].region}
```

A key with dots or slashes needs the bracket form. A plain key can use
`schema.context.custom.replicas`.[^context-example-notes][^context-tests] The
repository has a
[runnable example](https://github.com/crossplane-contrib/function-kro/tree/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/example/context)
with the same step order.[^context-example]

# Missing and null values

| Context | Result |
| --- | --- |
| The value of the context key is `null` | A resource that reads a field below it waits.[^context-schema][^context-tests] |
| A field below the key is `null` | `null` is rendered into the resource.[^context-example-notes][^context-tests] |
| The key or field does not exist | Inferred: the resource waits, because KRO treats a missing key as data that is not available yet.[^missing-data-errors] |

A waiting resource that already exists cannot be rendered, which fails the whole
run.[^not-renderable] Inferred: removing a context value that a live resource
reads blocks the XR. Use CEL's optional syntax with a default where a value may
be absent.

# Types

- Context values have no schema, so the function cannot find a misspelled key
  or a wrong type before it runs.[^context-schema]
- Whole numbers are decoded as integers, so integer math such as
  `schema.context.custom.replicas + 1` works.[^context-copy][^context-tests]

# Relationships

The step that writes the context must come before function-kro in the pipeline.
See the [EnvironmentConfig pipeline](../environment-config-pipeline.md) for
ownership of the shared environment key, and
[graph evaluation](graph-evaluation.md) for waiting and failures.

[^context-schema]: [Function context exposed as schema.context](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn.go#L119-L131)
[^context-copy]: [Context values decoded for CEL](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn.go#L149-L162)
[^context-readme]: [CEL expression overview](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/README.md#L120-L133)
[^context-example]: [EnvironmentConfig context example](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/example/context/composition.yaml#L10-L73)
[^context-example-notes]: [Bracket syntax and null values](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/example/context/README.md#L3-L16)
[^context-tests]: [Context value and null value tests](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn_test.go#L3720-L3978)
[^graph-context-test]: [Context in a Graph input](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/fn_test.go#L5138-L5233)
[^missing-data-errors]: [KRO v0.10.0 missing-data errors](https://github.com/kubernetes-sigs/kro/blob/3bc58f0e76d9ed57c286696f178058752458134e/pkg/graphengine/runtime/errors.go#L23-L64)
[^not-renderable]: [Existing resource that cannot be rendered fails the run](https://github.com/crossplane-contrib/function-kro/blob/ceff8b98fc9a963489e94c9ce8d64836eed7ddb8/patches/UPSTREAM_DIFFERENCES.md#L9-L23)
