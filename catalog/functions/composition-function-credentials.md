---
type: Crossplane Core Concept
title: Composition function credentials
description: Pass Kubernetes Secret data to a composition function from a pipeline step, and use resolvePolicy Optional, added in Crossplane v2.5.0, to run the step when the Secret does not exist yet.
resource: https://docs.crossplane.io/v2.5/composition/compositions/
tags: [crossplane, core, composition, functions, credentials, secrets]
generated: { by: "process:crossplane-okf-generation", at: "2026-12-04T14:00:00Z" }
sources:
  - id: operation-credentials-crd
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/cluster/crds/ops.crossplane.io_operations.yaml#L78-L117'
    title: 'Operation step credentials schema without resolvePolicy'
  - id: credentials-crd
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/cluster/crds/apiextensions.crossplane.io_compositions.yaml#L124-L192'
    title: 'Composition step credentials schema'
  - id: credentials-type
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/apis/apiextensions/v1/composition_common.go#L152-L197'
    title: 'FunctionCredentials and CredentialResolvePolicy types'
  - id: credentials-resolution
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/controller/apiextensions/composite/composition_functions.go#L393-L416'
    title: 'Credential resolution in the function composer'
  - id: optional-credentials-e2e
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/test/e2e/apiextensions_compositions_test.go#L445-L448'
    title: 'End-to-end test for optional credentials'
  - id: docs-function-credentials
    resource: 'https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/composition/compositions.md#L944-L977'
    title: 'Function credentials'
  - id: docs-optional-credentials
    resource: 'https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/composition/compositions.md#L978-L1009'
    title: 'Optional credentials'
crossplane_release: v2.5.0
documentation_series: v2.5
source_repository: crossplane/crossplane
source_tag: v2.5.0
source_commit: 90f0698999e9537bc59774f1d9ba541ce112ba55
source_paths:
  - cluster/crds/apiextensions.crossplane.io_compositions.yaml
  - apis/apiextensions/v1/composition_common.go
  - internal/controller/apiextensions/composite/composition_functions.go
documentation_repository: crossplane/docs
documentation_commit: 53e8e17587287469a66248252f5a718a04e2efe5
documentation_paths:
  - content/v2.5/composition/compositions.md
feature_state: Stable by repository default
feature_state_basis: resolvePolicy is part of the non-deprecated apiextensions.crossplane.io/v1 Composition API, has no feature flag, and no selected source labels it Alpha, Beta, or Preview. The docs note "Crossplane v2.5 and later" is a release boundary, not a maturity label.
---

# Overview

A Composition pipeline step can pass credentials to its function, for example an
API token for an external system. Each entry in the step's `credentials` list
has a `name` and a `source`. With `source: Secret`, a `secretRef` (name and
namespace) is required, and Crossplane sends all data of that Secret to the
function in the RunFunctionRequest under the credential's
name.[^credentials-crd][^credentials-type][^docs-function-credentials]

By default every credential is required: if Crossplane cannot read the Secret,
the step fails and the function is not called.[^credentials-resolution][^docs-function-credentials]

# Optional credentials

Since Crossplane v2.5.0, each credential accepts `resolvePolicy`, either
`Required` (the default) or `Optional`.[^credentials-crd][^credentials-type][^docs-optional-credentials]

```yaml
    credentials:
    - name: api-creds
      source: Secret
      secretRef:
        namespace: crossplane-system
        name: api-credentials
      resolvePolicy: Optional
```

Adapted from the v2.5 Composition documentation.[^docs-optional-credentials]

With `Optional`:

- When the Secret does not exist, Crossplane calls the function without that
  credential and records a `Normal` event on the XR naming the missing
  Secret.[^credentials-resolution][^docs-optional-credentials]
- Once the Secret exists, Crossplane passes it to the function on the next
  reconcile.[^docs-optional-credentials][^optional-credentials-e2e]
- Only "not found" is tolerated. A permission error, or a Secret that exists but
  lacks the referenced key, still fails the step.[^credentials-crd][^credentials-resolution][^docs-optional-credentials]

The function itself must handle the credential being absent.[^docs-optional-credentials]
Typical uses are functions that work with or without a credential, or
environments where the Secret is provisioned after the Composition.[^credentials-type][^docs-optional-credentials]

# Limitations

- `resolvePolicy` exists only on Composition pipeline steps. Operation pipeline
  steps also take credentials, but their v2.5.0 schema has no `resolvePolicy`.[^operation-credentials-crd]
- Credentials are read from Secrets only; other sources are skipped.[^credentials-resolution]

# Relationships

Credentials are part of a [Composition](../core/composition.md) pipeline step
and are delivered to [composition functions](composition-functions.md). For
where Secrets should live and who may read them, see
[pipeline and security design](../composition-pipeline-and-security.md).

[^credentials-crd]: [Composition step credentials schema](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/cluster/crds/apiextensions.crossplane.io_compositions.yaml#L124-L192)
[^credentials-type]: [FunctionCredentials and CredentialResolvePolicy types](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/apis/apiextensions/v1/composition_common.go#L152-L197)
[^credentials-resolution]: [Credential resolution in the function composer](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/controller/apiextensions/composite/composition_functions.go#L393-L416)
[^optional-credentials-e2e]: [End-to-end test for optional credentials](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/test/e2e/apiextensions_compositions_test.go#L445-L448)
[^docs-function-credentials]: [Function credentials](https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/composition/compositions.md#L944-L977)
[^docs-optional-credentials]: [Optional credentials](https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/composition/compositions.md#L978-L1009)
[^operation-credentials-crd]: [Operation step credentials schema without resolvePolicy](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/cluster/crds/ops.crossplane.io_operations.yaml#L78-L117)
