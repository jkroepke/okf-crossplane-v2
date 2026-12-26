---
type: function
title: EnvironmentConfig selection and merge behavior
description: Iterative resource requests, selector cardinality, sorting, deep-merge precedence, context output, and failure behavior.
resource: https://github.com/crossplane-contrib/function-environment-configs
tags: [crossplane, function, environment-config, context, merge]
generated: { by: "process:crossplane-okf-generation", at: "2026-12-26T17:30:00Z" }
sources:
  - id: requirement-construction-and-iteration-return
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L74-L91'
    title: 'Requirement construction and iteration return'
  - id: reference-and-selector-cardinality
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L206-L247'
    title: 'Reference and selector cardinality'
  - id: sorting-implementation
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L249-L343'
    title: 'Sorting implementation'
  - id: merge-inputs-and-precedence
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L115-L134'
    title: 'Merge inputs and precedence'
  - id: map-merge-order
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L432-L447'
    title: 'Map merge order'
  - id: merge-test
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn_test.go#L814-L934'
    title: 'Merge precedence test'
  - id: context-key-and-output-gvk
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L136-L147'
    title: 'Context key and output GVK'
  - id: destination-grouping-and-map-iteration
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L411-L430'
    title: 'Destination grouping and map iteration'
source_repository: crossplane-contrib/function-environment-configs
source_tag: v0.9.4
source_commit: 79e2b57f4dfd49c11f25b67f6b467f992a65b800
source_paths: [fn.go, fn_test.go]
feature_state: Beta
feature_state_basis: The function input and selected EnvironmentConfig API are v1beta1.
---

# Function iterations

Each configured source becomes a required-resource request named
`environment-config-<input-index>` for
`apiextensions.crossplane.io/v1beta1`, kind `EnvironmentConfig`, matched by name
or labels. The function returns requirements on every invocation; when results
are not yet present, it returns without writing environment context.[^requirement-construction-and-iteration-return]
Selectors that read a label from the environment can add requests on a later
call; see [selecting by an environment value](environment-field-selectors.md).

Reference mode accepts exactly one object. A required zero match or more than one returned object is fatal; an Optional zero match is skipped.[^reference-and-selector-cardinality]

Selector behavior is:

- `Single` requires exactly one returned object.
- `Multiple` validates `minMatch`, sorts ascending, then truncates to `maxMatch`.
- Sorting accepts consistently typed strings, integers, or floating-point values. Mixed or unsupported types error. Missing paths use the chosen type's zero value; if all paths are absent, incoming order remains.[^sorting-implementation]

# Merge precedence

The function recursively merges maps and replaces conflicting non-map values. Higher-precedence values are:

1. later selected EnvironmentConfigs over earlier selected EnvironmentConfigs;
2. selected EnvironmentConfig data over an incoming environment already present in request context;
3. that incoming environment over `defaultData`.[^merge-inputs-and-precedence][^map-merge-order][^merge-test]

Comments in the source state the reverse order for the last two. The code and
its test show that the incoming environment wins.[^merge-inputs-and-precedence][^map-merge-order][^merge-test]

The result is written at `apiextensions.crossplane.io/environment`. When the merged map has no GVK fields, the function adds `apiVersion: internal.crossplane.io/v1alpha1` and `kind: Environment` inside the context value.[^context-key-and-output-gvk]

For sources sharing one `toFieldPath`, source and sorted match order are
retained. Across distinct overlapping destination buckets, the implementation
iterates a Go map, so relative overwrite order is unspecified. Give each
`toFieldPath` a separate subtree.[^destination-grouping-and-map-iteration]

# Failure behavior

Invalid input, observed XR decoding, selector construction, returned-resource
decoding, selection, sorting, merging, or protobuf conversion produces a fatal
function result. Missing required resources during the normal requirements
iteration are not fatal until a returned result establishes a zero-match case
subject to the selected policy.[^requirement-construction-and-iteration-return][^reference-and-selector-cardinality][^sorting-implementation]

# Relationships

Later steps can consume the output through [function-go-templating](../function-go-templating/environment-source.md) or the Alpha [function-auto-ready CEL context source](../function-auto-ready/cel-health-checks.md).
See the [combined pipeline guide](../environment-config-pipeline.md) before a
later function also updates the reserved environment key; order determines the
winner at conflicting paths.

[^requirement-construction-and-iteration-return]: [Requirement construction and iteration return](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L74-L91)
[^reference-and-selector-cardinality]: [Reference and selector cardinality](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L206-L247)
[^sorting-implementation]: [Sorting implementation](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L249-L343)
[^merge-inputs-and-precedence]: [Merge inputs and precedence](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L115-L134)
[^map-merge-order]: [Map merge order](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L432-L447)
[^merge-test]: [Merge precedence test](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn_test.go#L814-L934)
[^context-key-and-output-gvk]: [Context key and output GVK](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L136-L147)
[^destination-grouping-and-map-iteration]: [Destination grouping and map iteration](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L411-L430)
