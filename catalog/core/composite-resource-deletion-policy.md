---
type: Crossplane Core Concept
title: Composition deletion policy
description: Choose how Crossplane deletes the XRs of a Composition with the Alpha Background, Foreground, and Pipeline deletion policies of Crossplane v2.5.0, including function-ordered teardown.
resource: https://docs.crossplane.io/v2.5/composition/compositions/
tags: [crossplane, core, composition, deletion, functions, alpha]
generated: { by: "process:crossplane-okf-generation", at: "2026-12-04T12:30:00Z" }
sources:
  - id: deletion-policy-crd
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/cluster/crds/apiextensions.crossplane.io_compositions.yaml#L79-L101'
    title: 'Composition deletionPolicy schema'
  - id: deletion-policy-type
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/apis/apiextensions/v1/composition_types.go#L56-L74'
    title: 'Composition DeletionPolicy field'
  - id: deletion-policy-flag
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/cmd/crossplane/core/core.go#L144'
    title: 'Alpha --enable-function-controlled-deletion flag'
  - id: deletion-policy-feature
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/features/features.go#L67-L70'
    title: 'EnableAlphaFunctionControlledDeletion feature flag'
  - id: deletion-dispatch
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/controller/apiextensions/composite/reconciler.go#L673-L715'
    title: 'XR reconciler deletion propagation checks and policy dispatch'
  - id: deletion-policy-record
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/controller/apiextensions/composite/reconciler.go#L786-L812'
    title: 'XR reconciler records the Composition deletion policy'
  - id: xr-status-deletion-policy
    resource: 'https://github.com/crossplane/crossplane-runtime/blob/b078241b560079ff73f0ba66609199b7c83267a7/pkg/xcrd/schemas.go#L290-L308'
    title: 'Generated XR status.crossplane.deletionPolicy schema'
  - id: deletion-e2e
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/test/e2e/apiextensions_composition_deletion_test.go#L67-L300'
    title: 'End-to-end tests for Composition deletion policies'
  - id: docs-deletion-policies
    resource: 'https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/composition/compositions.md#L388-L436'
    title: 'Control how Crossplane deletes composite resources'
  - id: docs-ordered-deletion
    resource: 'https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/composition/compositions.md#L436-L483'
    title: 'Delete composed resources in order'
  - id: docs-xr-deletion
    resource: 'https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/composition/composite-resources.md#L311-L382'
    title: 'Composite resource deletion'
  - id: docs-feature-flags
    resource: 'https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/get-started/install.md#L105-L121'
    title: 'Crossplane v2.5 feature flags'
  - id: docs-functions-skip-deletion
    resource: 'https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/composition/compositions.md#L145-L148'
    title: 'General note that functions do not run on XR deletion'
  - id: deletion-design
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/design/one-pager-function-controlled-deletion.md#L1-L5'
    title: 'Function-controlled deletion one-pager (Draft)'
crossplane_release: v2.5.0
documentation_series: v2.5
source_repository: crossplane/crossplane
source_tag: v2.5.0
source_commit: 90f0698999e9537bc59774f1d9ba541ce112ba55
source_paths:
  - cluster/crds/apiextensions.crossplane.io_compositions.yaml
  - apis/apiextensions/v1/composition_types.go
  - internal/controller/apiextensions/composite/reconciler.go
  - test/e2e/apiextensions_composition_deletion_test.go
supporting_source_repository: crossplane/crossplane-runtime
supporting_source_tag: v2.5.0
supporting_source_commit: b078241b560079ff73f0ba66609199b7c83267a7
documentation_repository: crossplane/docs
documentation_commit: 53e8e17587287469a66248252f5a718a04e2efe5
documentation_paths:
  - content/v2.5/composition/compositions.md
  - content/v2.5/composition/composite-resources.md
  - content/v2.5/get-started/install.md
feature_state: Alpha
feature_state_basis: The schema description and the v2.5 documentation label deletionPolicy alpha, and Crossplane lists --enable-function-controlled-deletion under Alpha Features, off by default.
---

# Overview

Since Crossplane v2.5.0, a [Composition](composition.md) can set
`spec.deletionPolicy` to control how Crossplane deletes the composite resources
(XRs) that use it.[^deletion-policy-crd][^docs-deletion-policies] The feature is
**Alpha**: Crossplane ignores the field unless it runs with
`--enable-function-controlled-deletion`, which is off by
default.[^deletion-policy-crd][^deletion-policy-flag][^deletion-policy-feature][^docs-feature-flags]

The field also exists on CompositionRevisions, so an XR deletes with the policy
of the revision it uses.[^deletion-policy-type][^deletion-policy-record]

# Policies

| Policy | What happens when an XR is deleted |
|---|---|
| `Background` (default, also used when unset) | Crossplane stops managing the XR right away. Kubernetes deletes the composed resources after the XR is gone. This is the behavior without the feature flag.[^deletion-policy-crd][^docs-deletion-policies] |
| `Foreground` | Crossplane deletes the composed resources itself and keeps the XR until they are gone. The function pipeline does not run.[^deletion-policy-crd][^docs-deletion-policies] |
| `Pipeline` | Crossplane keeps running the function pipeline. The functions decide when each composed resource is deleted by removing it from their desired state. The XR stays until its composed resources are gone.[^deletion-policy-crd][^docs-deletion-policies] |

The documentation recommends `Foreground` when the XR must outlive its composed
resources, and `Pipeline` when composed resources must go in a specific order or
a function must do work before they are deleted.[^docs-deletion-policies]

# Behavior

- **Recorded policy.** Crossplane writes the policy of the XR's Composition
  revision to `status.crossplane.deletionPolicy` and updates it when the
  Composition changes. On deletion it uses the recorded value; with nothing
  recorded it uses `Background`.[^deletion-policy-record][^xr-status-deletion-policy][^docs-xr-deletion]
- **Status while deleting.** The XR's `Ready` condition has reason `Deleting`,
  and its message says what Crossplane waits for, for example the function
  pipeline.[^deletion-dispatch][^docs-xr-deletion]
- **Pipeline deletion.** The observed XR carries `metadata.deletionTimestamp`,
  so a function can tell the XR is being deleted. Crossplane deletes a composed
  resource when the pipeline stops returning it. A composed resource stays in
  the observed state until Kubernetes has removed it, so a function can wait for
  one resource to disappear before it releases the next, for example a database
  before its network.[^docs-ordered-deletion]
- **Pipeline completion.** The XR finishes deleting only when the pipeline
  returns no composed resources and they are all gone. Not every function must
  handle deletion, but if none removes the composed resources, the XR never
  finishes deleting.[^deletion-policy-crd][^docs-ordered-deletion]
- **Nested XRs.** A child XR with the `Foreground` or `Pipeline` policy uses its
  own policy to delete its composed resources when its parent is
  deleted.[^docs-xr-deletion]
- **Observed state outside deletion.** With the flag on, a composed resource
  that Kubernetes is deleting stays in a function's observed state until it is
  gone, even when the XR itself is not being deleted.[^docs-ordered-deletion]

The end-to-end tests exercise the policies against a running
Crossplane.[^deletion-e2e]

# Example

```yaml
apiVersion: apiextensions.crossplane.io/v1
kind: Composition
metadata:
  name: example
spec:
  compositeTypeRef:
    apiVersion: example.crossplane.io/v1
    kind: XBucket
  deletionPolicy: Pipeline
  mode: Pipeline
  pipeline:
  # Removed for brevity
```

Adapted from the v2.5 Composition documentation.[^docs-deletion-policies]

# When the policy does not apply

- Legacy cluster-scoped XRs always use `Background`.[^deletion-policy-crd][^docs-xr-deletion]
- With `kubectl delete --cascade=orphan` or `--cascade=foreground`, Kubernetes
  decides what happens to the composed resources. For foreground propagation
  with a non-`Background` policy, Crossplane emits a warning event on the
  XR.[^deletion-dispatch][^docs-xr-deletion]
- Argo CD deletes with foreground propagation by default. The documentation
  recommends the `PrunePropagationPolicy=background` sync option and the
  `resources-finalizer.argocd.argoproj.io/background` Application finalizer so
  the policy applies.[^docs-xr-deletion] See also
  [Composition health in GitOps tools](composition-gitops-health.md).

# Limitations

- An XR stuck in `Deleting`, for example because a function fails or a composed
  resource cannot be deleted, stays until someone removes the
  `composite.apiextensions.crossplane.io` finalizer; Kubernetes then deletes the
  composed resources.[^docs-xr-deletion]
- The v2.5 Composition page still carries an older general note that functions
  do not run on XR deletion.[^docs-functions-skip-deletion] This catalog follows
  the implementation and the alpha deletion section: that note holds for
  `Background` and `Foreground`, not for `Pipeline`.[^deletion-policy-crd][^docs-ordered-deletion]
- The function-controlled deletion one-pager at v2.5.0 is marked `Draft`. It is
  historical context only and is not used for any claim above.[^deletion-design]

# Relationships

The policy is part of the [Composition](composition.md) API and changes how
[composition functions](../functions/composition-functions.md) are invoked
during deletion. It complements, and does not replace,
[Usage and ClusterUsage deletion protection](usages-and-clusterusages.md),
which blocks or orders deletion of individual resources. The
[composite resource model](composite-resource-model.md) describes how XRs and
composed resources relate.

[^deletion-policy-crd]: [Composition deletionPolicy schema](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/cluster/crds/apiextensions.crossplane.io_compositions.yaml#L79-L101)
[^deletion-policy-type]: [Composition DeletionPolicy field](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/apis/apiextensions/v1/composition_types.go#L56-L74)
[^deletion-policy-flag]: [Alpha --enable-function-controlled-deletion flag](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/cmd/crossplane/core/core.go#L144)
[^deletion-policy-feature]: [EnableAlphaFunctionControlledDeletion feature flag](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/features/features.go#L67-L70)
[^deletion-dispatch]: [XR reconciler deletion propagation checks and policy dispatch](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/controller/apiextensions/composite/reconciler.go#L673-L715)
[^deletion-policy-record]: [XR reconciler records the Composition deletion policy](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/controller/apiextensions/composite/reconciler.go#L786-L812)
[^xr-status-deletion-policy]: [Generated XR status.crossplane.deletionPolicy schema](https://github.com/crossplane/crossplane-runtime/blob/b078241b560079ff73f0ba66609199b7c83267a7/pkg/xcrd/schemas.go#L290-L308)
[^deletion-e2e]: [End-to-end tests for Composition deletion policies](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/test/e2e/apiextensions_composition_deletion_test.go#L67-L300)
[^docs-deletion-policies]: [Control how Crossplane deletes composite resources](https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/composition/compositions.md#L388-L436)
[^docs-ordered-deletion]: [Delete composed resources in order](https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/composition/compositions.md#L436-L483)
[^docs-xr-deletion]: [Composite resource deletion](https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/composition/composite-resources.md#L311-L382)
[^docs-feature-flags]: [Crossplane v2.5 feature flags](https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/get-started/install.md#L105-L121)
[^docs-functions-skip-deletion]: [General note that functions do not run on XR deletion](https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/composition/compositions.md#L145-L148)
[^deletion-design]: [Function-controlled deletion one-pager (Draft)](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/design/one-pager-function-controlled-deletion.md#L1-L5)
