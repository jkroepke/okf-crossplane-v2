---
type: function
title: function-environment-configs response TTL
description: Set how long Crossplane may cache the response of function-environment-configs through the input or a process flag.
resource: https://github.com/crossplane-contrib/function-environment-configs
tags: [crossplane, function, environment-config, ttl, caching]
generated: { by: "process:crossplane-okf-generation", at: "2026-12-26T17:45:00Z" }
sources:
  - id: ttl-input-field
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/input/v1beta1/input.go#L25-L28'
    title: 'Input ttl field'
  - id: ttl-packaged-schema
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/package/input/environmentconfigs.fn.crossplane.io_inputs.yaml#L196-L202'
    title: 'Packaged ttl property and served version'
  - id: ttl-flag
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/main.go#L21'
    title: '--ttl flag'
  - id: ttl-flag-parsing
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/main.go#L32-L37'
    title: '--ttl parsed at startup'
  - id: ttl-flag-default
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/main.go#L45-L49'
    title: '--ttl default from the SDK'
  - id: ttl-precedence
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L48-L66'
    title: 'Flag TTL and input override'
  - id: ttl-readme
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/README.md#L363-L395'
    title: 'README response TTL guidance'
  - id: ttl-tests
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn_test.go#L1186-L1239'
    title: 'Input, invalid input, and flag TTL tests'
  - id: v0-7-2-fixed-ttl
    resource: 'https://github.com/crossplane-contrib/function-environment-configs/blob/5589092483aea1d65b9988f5116106585c4b516b/fn.go#L45'
    title: 'v0.7.2 fixed default TTL'
  - id: sdk-default-ttl
    resource: 'https://github.com/crossplane/function-sdk-go/blob/176ccd5428a608f823c8c7562ffb090ca2c166d5/response/response.go#L34-L48'
    title: 'function-sdk-go v0.7.1 DefaultTTL and response.To'
  - id: response-ttl-meaning
    resource: 'https://github.com/crossplane/function-sdk-go/blob/176ccd5428a608f823c8c7562ffb090ca2c166d5/proto/v1/run_function.proto#L274-L277'
    title: 'ResponseMeta ttl semantics'
  - id: core-pipeline-ttl
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/controller/apiextensions/composite/composition_functions.go#L514-L519'
    title: 'Crossplane v2.5.0 pipeline TTL selection'
source_repository: crossplane-contrib/function-environment-configs
source_tag: v0.9.4
source_commit: 79e2b57f4dfd49c11f25b67f6b467f992a65b800
source_paths: [input/v1beta1/input.go, package/input/environmentconfigs.fn.crossplane.io_inputs.yaml, main.go, fn.go, fn_test.go, README.md]
introduced_in: v0.9.0
supporting_sources:
  - repository: crossplane/function-sdk-go
    commit: 176ccd5428a608f823c8c7562ffb090ca2c166d5
    paths: [response/response.go, proto/v1/run_function.proto]
  - repository: crossplane/crossplane
    commit: 90f0698999e9537bc59774f1d9ba541ce112ba55
    paths: [internal/controller/apiextensions/composite/composition_functions.go]
feature_state: Beta (ttl input field); Not stated by selected sources (flag)
feature_state_basis: The ttl field belongs to environmentconfigs.fn.crossplane.io/v1beta1, the only served Input version. The flag is unlabelled.
---

# Overview

A function response carries a TTL. Crossplane may cache the response until it
expires and then calls the function again.[^response-ttl-meaning] Crossplane
v2.5.0 uses the smallest non-zero TTL returned by any step of the
pipeline.[^core-pipeline-ttl] Release v0.7.2 always returned the default of one
minute.[^v0-7-2-fixed-ttl][^sdk-default-ttl] The TTL is configurable from
v0.9.0.

# Settings

| Setting | Where | Behavior |
|---|---|---|
| `ttl` | Top level of the Input, next to `spec` | Go duration such as `30s`, `5m`, or `1h`. A valid value replaces the flag value. An invalid value is ignored.[^ttl-input-field][^ttl-precedence][^ttl-readme][^ttl-tests] |
| `--ttl` | Function process flag | Default for every request, one minute unless set. An invalid value stops the function from starting.[^ttl-flag][^ttl-flag-parsing][^ttl-flag-default][^sdk-default-ttl] |

```yaml
input:
  apiVersion: environmentconfigs.fn.crossplane.io/v1beta1
  kind: Input
  ttl: 5m
  spec:
    environmentConfigs:
      - type: Reference
        ref:
          name: cluster-defaults
```

# Behavior notes

- The input value is applied before the function selects anything, so it also
  covers a step without `environmentConfigs`.[^ttl-precedence][^ttl-tests]
- Invalid input values are ignored without a warning or a result. The step then
  uses the flag value.[^ttl-precedence][^ttl-tests]
- A longer `ttl` here has no effect on the pipeline while another step returns
  a shorter one.[^core-pipeline-ttl]

# Limitations

- The README shows the flag only for running the binary directly. The selected
  sources do not show how to pass it to an installed Function package.[^ttl-readme]
- The packaged schema has a default of `1m0s` for `ttl`. Whether Crossplane
  applies that default to inline Composition input is unresolved. It matters
  only when `--ttl` is changed.[^ttl-packaged-schema][^ttl-precedence]

# Relationships

The field extends the [Input](input.md). function-go-templating has a
[similar setting](../function-go-templating/response-ttl.md) with an extra XR
annotation. Crossplane's use of the pipeline TTL is covered in
[realtime composition reconciliation](../../core/realtime-composition-reconciliation.md).

[^ttl-input-field]: [Input `ttl` field](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/input/v1beta1/input.go#L25-L28)
[^ttl-packaged-schema]: [Packaged `ttl` property and served version](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/package/input/environmentconfigs.fn.crossplane.io_inputs.yaml#L196-L202)
[^ttl-flag]: [`--ttl` flag](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/main.go#L21)
[^ttl-flag-parsing]: [`--ttl` parsed at startup](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/main.go#L32-L37)
[^ttl-flag-default]: [`--ttl` default from the SDK](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/main.go#L45-L49)
[^ttl-precedence]: [Flag TTL and input override](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn.go#L48-L66)
[^ttl-readme]: [README response TTL guidance](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/README.md#L363-L395)
[^ttl-tests]: [Input, invalid input, and flag TTL tests](https://github.com/crossplane-contrib/function-environment-configs/blob/79e2b57f4dfd49c11f25b67f6b467f992a65b800/fn_test.go#L1186-L1239)
[^v0-7-2-fixed-ttl]: [v0.7.2 fixed default TTL](https://github.com/crossplane-contrib/function-environment-configs/blob/5589092483aea1d65b9988f5116106585c4b516b/fn.go#L45)
[^sdk-default-ttl]: [function-sdk-go v0.7.1 `DefaultTTL` and `response.To`](https://github.com/crossplane/function-sdk-go/blob/176ccd5428a608f823c8c7562ffb090ca2c166d5/response/response.go#L34-L48)
[^response-ttl-meaning]: [ResponseMeta ttl semantics](https://github.com/crossplane/function-sdk-go/blob/176ccd5428a608f823c8c7562ffb090ca2c166d5/proto/v1/run_function.proto#L274-L277)
[^core-pipeline-ttl]: [Crossplane v2.5.0 pipeline TTL selection](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/controller/apiextensions/composite/composition_functions.go#L514-L519)
