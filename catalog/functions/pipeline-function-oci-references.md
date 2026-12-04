---
type: Crossplane Core Concept
title: Reference functions by OCI digest in pipelines
description: Pin a Composition or Operation pipeline step to a function package digest with the Alpha function field of Crossplane v2.5.0, so each CompositionRevision carries its function version and upgrades can be canaried.
resource: https://docs.crossplane.io/v2.5/composition/composition-revisions/
tags: [crossplane, core, functions, composition, operations, packages, rollout, alpha]
generated: { by: "process:crossplane-okf-generation", at: "2026-12-04T13:00:00Z" }
sources:
  - id: invalid-pipeline-set
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/controller/apiextensions/revision/reconciler.go#L176-L185'
    title: 'CompositionRevision reconciler sets InvalidPipeline'
  - id: composition-step-function-field
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/cluster/crds/apiextensions.crossplane.io_compositions.yaml#L193-L214'
    title: 'Composition step function and functionRef fields'
  - id: composition-step-exactly-one
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/cluster/crds/apiextensions.crossplane.io_compositions.yaml#L307-L317'
    title: 'Composition step rule: exactly one of functionRef or function'
  - id: operation-step-function-field
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/apis/ops/v1alpha1/operation_types.go#L61-L78'
    title: 'Operation PipelineStep function field'
  - id: function-package-optional
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/cluster/crds/pkg.crossplane.io_functions.yaml#L86-L99'
    title: 'Function spec.package may be empty for external revisions'
  - id: function-external-revision-refs
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/apis/pkg/v1/function_types.go#L60-L72'
    title: 'Function status.externalRevisionRefs'
  - id: oci-references-flag
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/cmd/crossplane/core/core.go#L142'
    title: 'Alpha --enable-pipeline-oci-references flag'
  - id: oci-references-feature
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/features/features.go#L57-L61'
    title: 'EnableAlphaPipelineOCIReferences feature flag'
  - id: revision-creates-function-revisions
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/controller/apiextensions/revision/reconciler.go#L257-L300'
    title: 'CompositionRevision reconciler validates the pipeline and ensures FunctionRevisions'
  - id: invalid-pipeline-condition
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/apis/apiextensions/v1/conditions.go#L129-L131'
    title: 'CompositionRevision InvalidPipeline condition'
  - id: oci-e2e-composition
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/test/e2e/apiextensions_composition_functions_test.go#L54'
    title: 'End-to-end test for OCI-referenced Composition functions'
  - id: oci-e2e-operation
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/test/e2e/ops_operations_test.go#L417'
    title: 'End-to-end test for OCI-referenced Operation functions'
  - id: docs-roll-out-function-changes
    resource: 'https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/composition/composition-revisions.md#L126-L182'
    title: 'Roll out function changes'
  - id: docs-canary
    resource: 'https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/composition/composition-revisions.md#L184-L276'
    title: 'Canary a function upgrade'
  - id: docs-functions-managed-by-crossplane
    resource: 'https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/packages/functions.md#L73-L150'
    title: 'Functions managed by Crossplane and external revisions'
  - id: docs-operation-oci-reference
    resource: 'https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/operations/operation.md#L263-L315'
    title: 'Reference a function by OCI reference in an Operation'
  - id: rollout-design-v2
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/design/one-pager-controlled-rollout-of-composition-functions-v2.md#L1-L5'
    title: 'Controlled rollout of composition functions v2 one-pager (Draft)'
crossplane_release: v2.5.0
documentation_series: v2.5
source_repository: crossplane/crossplane
source_tag: v2.5.0
source_commit: 90f0698999e9537bc59774f1d9ba541ce112ba55
source_paths:
  - cluster/crds/apiextensions.crossplane.io_compositions.yaml
  - cluster/crds/pkg.crossplane.io_functions.yaml
  - apis/ops/v1alpha1/operation_types.go
  - apis/pkg/v1/function_types.go
  - internal/controller/apiextensions/revision/reconciler.go
documentation_repository: crossplane/docs
documentation_commit: 53e8e17587287469a66248252f5a718a04e2efe5
documentation_paths:
  - content/v2.5/composition/composition-revisions.md
  - content/v2.5/packages/functions.md
  - content/v2.5/operations/operation.md
feature_state: Alpha
feature_state_basis: The v2.5 documentation labels OCI references alpha and Crossplane lists --enable-pipeline-oci-references under Alpha Features, off by default. Operations are additionally served only as v1alpha1.
---

# Overview

A pipeline step that uses `functionRef` calls whatever version of the named
Function is active in the cluster. Upgrading that Function therefore changes
every CompositionRevision that uses it, including revisions XRs are pinned to
with the `Manual` update policy.[^docs-roll-out-function-changes]

Since Crossplane v2.5.0, a Composition or Operation pipeline step can instead
set `function` to a fully qualified OCI reference pinned by digest. The function
version then becomes part of the CompositionRevision, so the revision always
runs the same function code.[^composition-step-function-field][^operation-step-function-field][^docs-roll-out-function-changes]
The capability is **Alpha** and needs
`--enable-pipeline-oci-references`.[^oci-references-flag][^oci-references-feature][^docs-roll-out-function-changes]

# Schema

- `function` is a string of at most 512 characters. A CEL rule requires a
  registry, a repository and a digest, optionally with a tag, for example
  `xpkg.crossplane.io/crossplane-contrib/function-go-templating@sha256:...`.[^composition-step-function-field]
- Each step sets exactly one of `functionRef` and `function`. One pipeline can mix
  both kinds of step.[^composition-step-exactly-one][^operation-step-function-field][^docs-roll-out-function-changes]
- A `Function` may now have an empty `spec.package` when its revisions are
  managed outside the package manager, and lists those revisions in
  `status.externalRevisionRefs`.[^function-package-optional][^function-external-revision-refs]
- A CompositionRevision validates its pipeline and reports an `InvalidPipeline`
  condition when a step is invalid. Without the feature flag, a step that has no
  `functionRef` is invalid; with it, a `function` value must parse as a
  digest reference.[^revision-creates-function-revisions][^invalid-pipeline-set][^invalid-pipeline-condition]

# Behavior

- **No prior install.** For each digest a CompositionRevision references,
  Crossplane creates a FunctionRevision; revisions that reference the same
  digest share it. Different digests of one function run side by side, each with
  its own function pod.[^revision-creates-function-revisions][^docs-roll-out-function-changes]
- **Naming.** The revisions are grouped under a Function named after the package
  repository, for example `crossplane-contrib-function-go-templating`, the same
  name Crossplane uses for dependency installs.[^docs-functions-managed-by-crossplane]
- **Ownership.** The CompositionRevisions and Operations that reference a
  FunctionRevision own it, and Kubernetes garbage-collects it after the last
  owner is deleted.[^docs-roll-out-function-changes][^docs-functions-managed-by-crossplane]
- **External revisions.** The package manager pulls these packages and runs their
  pods but does not choose which is active; several external revisions of one
  Function can be active at once. A Function with only external revisions
  reports `HEALTHY` only when all of them are healthy and has no current
  revision.[^function-external-revision-refs][^docs-functions-managed-by-crossplane]
- **Mixed Functions.** A Function can have both a `spec.package` and external
  revisions. Steps that use `functionRef` call only the revision the package
  manager manages. If another package depends on a Function that has only
  external revisions, the package manager takes it over and sets
  `spec.package`.[^docs-functions-managed-by-crossplane]
- **Operations.** Crossplane installs the referenced function before it runs the
  Operation and retries the Operation until every OCI-referenced function is
  ready. These retries do not count toward the failure limit, so a wrong
  reference can retry forever.[^docs-operation-oci-reference]

The end-to-end suite covers OCI-referenced functions in Compositions and in
Operations.[^oci-e2e-composition][^oci-e2e-operation]

# Canary a function upgrade

The v2.5 documentation combines `function` with Composition revision labels:

1. A Composition labelled `channel: stable` references function-go-templating
   v0.13.1 by digest; most XRs select `channel: stable` through
   `spec.crossplane.compositionRevisionSelector`, canary XRs select
   `channel: canary`.
2. One edit changes the digest to v0.13.2 and the label to `channel: canary`.
   Crossplane creates a new CompositionRevision and FunctionRevision, so both
   function versions run and only canary XRs use the new one.
3. Changing the label back to `channel: stable` creates another revision with
   the v0.13.2 reference that the remaining XRs pick up.[^docs-canary]

With the `Manual` update policy, each XR stays on the revision, and therefore
the function version, that last composed it until its
`compositionRevisionRef` changes.[^docs-canary]

# Limitations

- If you later install such a Function yourself by setting `spec.package`, remove
  the owner references Crossplane added; otherwise deleting the owning pipeline
  resource can garbage-collect the Function.[^docs-functions-managed-by-crossplane]
- The controlled-rollout v2 one-pager at v2.5.0 is a `Draft`. This concept uses
  it only as historical context; every behavior above is backed by v2.5.0 code
  or v2.5 documentation.[^rollout-design-v2] The older proposal is covered by
  [Controlled rollout design for Composition Functions](../core/controlled-rollout-of-composition-functions-design.md).

# Relationships

The `function` field extends the step schema of [Composition](../core/composition.md)
and [operation functions](operation-functions.md), and changes how the
[Function package](package.md) tracks revisions. See
[composition functions](composition-functions.md) for the pipeline model.

[^composition-step-function-field]: [Composition step function and functionRef fields](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/cluster/crds/apiextensions.crossplane.io_compositions.yaml#L193-L214)
[^composition-step-exactly-one]: [Composition step rule: exactly one of functionRef or function](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/cluster/crds/apiextensions.crossplane.io_compositions.yaml#L307-L317)
[^operation-step-function-field]: [Operation PipelineStep function field](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/apis/ops/v1alpha1/operation_types.go#L61-L78)
[^function-package-optional]: [Function spec.package may be empty for external revisions](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/cluster/crds/pkg.crossplane.io_functions.yaml#L86-L99)
[^function-external-revision-refs]: [Function status.externalRevisionRefs](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/apis/pkg/v1/function_types.go#L60-L72)
[^oci-references-flag]: [Alpha --enable-pipeline-oci-references flag](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/cmd/crossplane/core/core.go#L142)
[^oci-references-feature]: [EnableAlphaPipelineOCIReferences feature flag](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/features/features.go#L57-L61)
[^revision-creates-function-revisions]: [CompositionRevision reconciler validates the pipeline and ensures FunctionRevisions](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/controller/apiextensions/revision/reconciler.go#L257-L300)
[^invalid-pipeline-condition]: [CompositionRevision InvalidPipeline condition](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/apis/apiextensions/v1/conditions.go#L129-L131)
[^oci-e2e-composition]: [End-to-end test for OCI-referenced Composition functions](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/test/e2e/apiextensions_composition_functions_test.go#L54)
[^oci-e2e-operation]: [End-to-end test for OCI-referenced Operation functions](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/test/e2e/ops_operations_test.go#L417)
[^docs-roll-out-function-changes]: [Roll out function changes](https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/composition/composition-revisions.md#L126-L182)
[^docs-canary]: [Canary a function upgrade](https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/composition/composition-revisions.md#L184-L276)
[^docs-functions-managed-by-crossplane]: [Functions managed by Crossplane and external revisions](https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/packages/functions.md#L73-L150)
[^docs-operation-oci-reference]: [Reference a function by OCI reference in an Operation](https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/operations/operation.md#L263-L315)
[^rollout-design-v2]: [Controlled rollout of composition functions v2 one-pager (Draft)](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/design/one-pager-controlled-rollout-of-composition-functions-v2.md#L1-L5)
[^invalid-pipeline-set]: [CompositionRevision reconciler sets InvalidPipeline](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/controller/apiextensions/revision/reconciler.go#L176-L185)
