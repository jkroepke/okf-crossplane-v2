---
type: function
title: Select EnvironmentConfigs by an environment value
description: Take a selector label value from the environment with FromEnvironmentFieldPath, including values that another entry of the same step loads.
resource: https://github.com/crossplane-contrib/function-environment-configs
tags: [crossplane, function, environment-config, selector, beta]
generated: { by: "process:crossplane-okf-generation", at: "2026-12-26T17:30:00Z" }
sources:
  - id: matcher-type
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/input/v1beta1/composition_environment.go#L184-L237'
    title: 'Label matcher types and field-path policy'
  - id: packaged-matcher-enum
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/package/input/environmentconfigs.fn.crossplane.io_inputs.yaml#L94-L137'
    title: 'Packaged label matcher schema'
  - id: match-label-resolution
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L379-L409'
    title: 'Label value resolution'
  - id: requirements-from-incoming-environment
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L74-L91'
    title: 'Requirements from the incoming environment'
  - id: requirements-from-merged-environment
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L149-L161'
    title: 'Requirements recomputed from the merged environment'
  - id: skipped-selector
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L358-L374'
    title: 'Selector without label values makes no request'
  - id: unrequested-source-skipped
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L169-L175'
    title: 'Unrequested source is skipped'
  - id: cardinality
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L206-L233'
    title: 'Selector cardinality'
  - id: same-step-test
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn_test.go#L1065-L1185'
    title: 'Same-step environment selector test'
  - id: v0-7-2-matcher-types
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/5589092483aea1d65b9988f5116106585c4b516b/input/v1beta1/composition_environment.go#L184-L238'
    title: 'v0.7.2 label matcher types'
  - id: core-requirements-loop
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/xfn/required_resources.go#L67-L180'
    title: 'Crossplane v2.5.0 requirements loop'
source_repository: crossplane-contrib/function-environment-configs
source_tag: v0.9.4
source_commit: 79e2b57f4dfd49c11f25b67f6b467f992a65b800
source_paths: [input/v1beta1/composition_environment.go, package/input/environmentconfigs.fn.crossplane.io_inputs.yaml, fn.go, fn_test.go]
introduced_in: v0.8.0
supporting_sources:
  - repository: crossplane/crossplane
    commit: 90f0698999e9537bc59774f1d9ba541ce112ba55
    paths: [internal/xfn/required_resources.go]
feature_state: Beta
feature_state_basis: The matcher type belongs to environmentconfigs.fn.crossplane.io/v1beta1, the only served Input version.
---

# Overview

A selector label can take its value from the environment. Set the matcher
`type` to `FromEnvironmentFieldPath` and name the path in
`valueFromFieldPath`.[^matcher-type][^packaged-matcher-enum] The value may come
from an earlier pipeline step or from another EnvironmentConfig that the same
step loads.[^requirements-from-incoming-environment][^requirements-from-merged-environment]

Release v0.7.2 supported only `FromCompositeFieldPath` and
`Value`.[^v0-7-2-matcher-types]

# Example

This original example loads a cluster-wide default first and then the
EnvironmentConfig of the team that the default names.

```yaml
apiVersion: environmentconfigs.fn.crossplane.io/v1beta1
kind: Input
spec:
  environmentConfigs:
    - type: Reference
      ref:
        name: cluster-defaults        # data.team: platform
    - type: Selector
      selector:
        mode: Single
        matchLabels:
          - key: team
            type: FromEnvironmentFieldPath
            valueFromFieldPath: team
            fromFieldPathPolicy: Optional
```

# How the value is resolved

1. On each call the function first builds its resource requests from the
   environment in the incoming pipeline context.[^requirements-from-incoming-environment]
2. After it merges the EnvironmentConfigs it received, it builds the requests
   again from the merged environment. A label value that has just become known
   adds a request.[^requirements-from-merged-environment][^same-step-test]
3. Crossplane fetches what was requested and calls the function again until the
   requests no longer change.[^core-requirements-loop]

`fromFieldPathPolicy` decides what happens while the value is missing:

| Policy | Missing value |
|---|---|
| `Required` (default) | The function returns a fatal result.[^match-label-resolution] |
| `Optional` | That label is skipped.[^match-label-resolution] |

Use `Optional` when another entry of the same step supplies the value, because
the value does not exist on the first call.[^matcher-type] `Required` fits a
value that an earlier pipeline step has already written.

# Limitations

- **Partly filled selectors match more.** With `Optional`, labels that have a
  value are used and the others are left out, so a selector can match more
  EnvironmentConfigs than intended.[^matcher-type][^match-label-resolution]
  In `Single` mode a temporary extra match is fatal, so the narrower request
  never follows.[^cardinality] In `Multiple` mode, inferred: data from the wide
  match stays in the environment, because Crossplane passes the returned context
  to the next call.[^core-requirements-loop] Avoid combining a label that the
  same step resolves with other labels.
- **A value that never appears is silent.** When every label is skipped, the
  selector makes no request and the entry contributes nothing, even in
  `Single` mode.[^skipped-selector][^unrequested-source-skipped]
- **Values must be strings.** The path is read as a string. Another type counts
  as missing.[^match-label-resolution]
- **`defaultData` is not visible on the first call.** The first requests use
  only the incoming environment. When no entry produces a request, the function
  returns before it merges defaults.[^requirements-from-incoming-environment]
- **Chains are bounded.** Crossplane v2.5.0 fails the step when requests have
  not settled after five extra calls. Inferred: a chain in which each entry
  depends on the one before it can be at most five entries long.[^core-requirements-loop]

# Relationships

See the [Input reference](input.md) for all selector fields and
[selection and merge behavior](selection-and-merge.md) for matching, sorting,
and precedence.

[^matcher-type]: [Label matcher types and field-path policy](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/input/v1beta1/composition_environment.go#L184-L237)
[^packaged-matcher-enum]: [Packaged label matcher schema](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/package/input/environmentconfigs.fn.crossplane.io_inputs.yaml#L94-L137)
[^match-label-resolution]: [Label value resolution](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L379-L409)
[^requirements-from-incoming-environment]: [Requirements from the incoming environment](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L74-L91)
[^requirements-from-merged-environment]: [Requirements recomputed from the merged environment](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L149-L161)
[^skipped-selector]: [Selector without label values makes no request](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L358-L374)
[^unrequested-source-skipped]: [Unrequested source is skipped](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L169-L175)
[^cardinality]: [Selector cardinality](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L206-L233)
[^same-step-test]: [Same-step environment selector test](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn_test.go#L1065-L1185)
[^v0-7-2-matcher-types]: [v0.7.2 label matcher types](https://github.com/crossplane-contrib/function-environment-configs/blob/5589092483aea1d65b9988f5116106585c4b516b/input/v1beta1/composition_environment.go#L184-L238)
[^core-requirements-loop]: [Crossplane v2.5.0 requirements loop](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/xfn/required_resources.go#L67-L180)
