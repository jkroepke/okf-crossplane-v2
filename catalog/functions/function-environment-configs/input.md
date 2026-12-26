---
type: functioninput
title: function-environment-configs Input v1beta1
description: Default environment data, ordered EnvironmentConfig references or selectors, cardinality, sorting, and resolution.
resource: https://github.com/crossplane-contrib/function-environment-configs
tags: [crossplane, function, environment-config, schema, beta]
generated: { by: "process:crossplane-okf-generation", at: "2026-12-26T17:45:00Z" }
sources:
  - id: default-data-and-source-list
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/input/v1beta1/composition_environment.go#L24-L51'
    title: 'Default data and source list'
  - id: reference-selector-cardinality-and-sorting-types
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/input/v1beta1/composition_environment.go#L97-L182'
    title: 'Reference, selector, cardinality, and sorting types'
  - id: label-value-sources-and-field-resolution-policy
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/input/v1beta1/composition_environment.go#L184-L251'
    title: 'Label value sources and field-resolution policy'
  - id: optional-field-path-matchers-and-all-skipped-selector-behavior
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L345-L409'
    title: 'Optional field-path matchers and all-skipped selector behavior'
  - id: resolution-policy-and-unsupported-resolve-option
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/input/v1beta1/composition_environment.go#L53-L85'
    title: 'Resolution policy and unsupported resolve option'
  - id: runtime-tofieldpath-input
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/input/v1beta1/composition_environment.go#L115-L118'
    title: 'Runtime toFieldPath input'
  - id: response-ttl-field
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/input/v1beta1/input.go#L25-L28'
    title: 'Response ttl field'
  - id: v0-7-2-packaged-schema
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/5589092483aea1d65b9988f5116106585c4b516b/package/input/environmentconfigs.fn.crossplane.io_inputs.yaml#L70-L165'
    title: 'v0.7.2 packaged schema without toFieldPath'
  - id: packaged-input-schema-source-properties
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/package/input/environmentconfigs.fn.crossplane.io_inputs.yaml#L163-L166'
    title: 'Packaged toFieldPath property'
source_repository: crossplane-contrib/function-environment-configs
source_tag: v0.9.4
source_commit: 79e2b57f4dfd49c11f25b67f6b467f992a65b800
source_paths:
  - input/v1beta1/input.go
  - input/v1beta1/composition_environment.go
  - fn.go
  - package/input/environmentconfigs.fn.crossplane.io_inputs.yaml
feature_state: Beta
feature_state_basis: The packaged schema serves and stores environmentconfigs.fn.crossplane.io/v1beta1.
---

# Schema

`spec.defaultData` is the initial schemaless environment. `spec.environmentConfigs` is an ordered list of sources whose selected data overrides defaults.[^default-data-and-source-list]

| Field | Meaning |
|---|---|
| `environmentConfigs[].type` | `Reference` or `Selector`; defaults to `Reference`. |
| `ref.name` | Exact EnvironmentConfig name for a reference. |
| `selector.mode` | `Single` or `Multiple`; defaults to `Single`. |
| `selector.minMatch` | Minimum accepted matches in Multiple mode. |
| `selector.maxMatch` | Maximum retained matches after sorting in Multiple mode. |
| `selector.sortByFieldPath` | Ascending sort path; defaults to `metadata.name`. |
| `selector.matchLabels[]` | Label `key` plus a `type`: `FromCompositeFieldPath` (default), [`FromEnvironmentFieldPath`](environment-field-selectors.md), or literal `Value`. |
| `selector.matchLabels[].fromFieldPathPolicy` | `Required` by default; `Optional` skips the label when its field path has no value. |
| `toFieldPath` | Path in the environment under which the selected data is placed. |
| `policy.resolution` | `Required` by default; `Optional` permits a missing named reference. |

The top-level `ttl` field, next to `spec`, sets the
[response TTL](response-ttl.md).[^response-ttl-field]

A field-path matcher is Required by default, and a missing value is fatal. With
`fromFieldPathPolicy: Optional` on the matcher, a missing value skips that
label; if every label is skipped, the source generates no resource request.
This is separate from `policy.resolution`, which only covers missing named
references.[^reference-selector-cardinality-and-sorting-types][^label-value-sources-and-field-resolution-policy][^optional-field-path-matchers-and-all-skipped-selector-behavior][^resolution-policy-and-unsupported-resolve-option]

The former native `policy.resolve` option is not exposed; the function resolves sources on every invocation.[^resolution-policy-and-unsupported-resolve-option]

# Destination path

`environmentConfigs[].toFieldPath` places the selected data beneath a path
instead of at the root of the environment.[^runtime-tofieldpath-input][^packaged-input-schema-source-properties]
The packaged schema of v0.7.2 omitted this field although the function
supported it. The selected release includes it, so package-validated input may
use it.[^v0-7-2-packaged-schema][^packaged-input-schema-source-properties]

# Stale source comments

Some inherited comments say resolved references are written to
`spec.environmentConfigRefs` and consumed through environment patches. The
released function writes only pipeline context; it does not update XR spec.
Follow [selection and merge behavior](selection-and-merge.md), not those
historical comments.

[^default-data-and-source-list]: [Default data and source list](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/input/v1beta1/composition_environment.go#L24-L51)
[^reference-selector-cardinality-and-sorting-types]: [Reference, selector, cardinality, and sorting types](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/input/v1beta1/composition_environment.go#L97-L182)
[^label-value-sources-and-field-resolution-policy]: [Label value sources and field-resolution policy](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/input/v1beta1/composition_environment.go#L184-L251)
[^optional-field-path-matchers-and-all-skipped-selector-behavior]: [Optional field-path matchers and all-skipped selector behavior](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L345-L409)
[^resolution-policy-and-unsupported-resolve-option]: [Resolution policy and unsupported resolve option](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/input/v1beta1/composition_environment.go#L53-L85)
[^runtime-tofieldpath-input]: [Runtime toFieldPath input](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/input/v1beta1/composition_environment.go#L115-L118)
[^response-ttl-field]: [Response `ttl` field](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/input/v1beta1/input.go#L25-L28)
[^v0-7-2-packaged-schema]: [v0.7.2 packaged schema without `toFieldPath`](https://github.com/crossplane-contrib/function-environment-configs/blob/5589092483aea1d65b9988f5116106585c4b516b/package/input/environmentconfigs.fn.crossplane.io_inputs.yaml#L70-L165)
[^packaged-input-schema-source-properties]: [Packaged `toFieldPath` property](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/package/input/environmentconfigs.fn.crossplane.io_inputs.yaml#L163-L166)
