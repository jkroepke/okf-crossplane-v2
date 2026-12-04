---
type: Crossplane Core Concept
title: CompositionRevision garbage collection
description: Limit unused CompositionRevisions with spec.unusedRevisionHistoryLimit and the Alpha revision garbage collector of Crossplane v2.5.0, and know which revisions it always keeps.
resource: https://docs.crossplane.io/v2.5/composition/composition-revisions/
tags: [crossplane, core, composition, revisions, garbage-collection, alpha]
generated: { by: "process:crossplane-okf-generation", at: "2026-12-04T13:30:00Z" }
sources:
  - id: docs-roll-out-function-changes
    resource: 'https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/composition/composition-revisions.md#L126-L182'
    title: 'Roll out function changes'
  - id: limit-crd
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/cluster/crds/apiextensions.crossplane.io_compositions.yaml#L322-L333'
    title: 'Composition unusedRevisionHistoryLimit schema'
  - id: limit-type
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/apis/apiextensions/v1/composition_types.go#L82-L92'
    title: 'Composition UnusedRevisionHistoryLimit field'
  - id: gc-flag
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/cmd/crossplane/core/core.go#L143'
    title: 'Alpha --enable-composition-revision-gc flag'
  - id: gc-feature
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/features/features.go#L63-L66'
    title: 'EnableAlphaCompositionRevisionGC feature flag'
  - id: gc-wiring
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/controller/apiextensions/composition/reconciler.go#L79-L83'
    title: 'Composition reconciler installs the garbage collector only with the flag'
  - id: gc-algorithm
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/controller/apiextensions/composition/gc.go#L82-L146'
    title: 'Revision garbage collection algorithm'
  - id: gc-in-use
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/controller/apiextensions/composition/gc.go#L148-L220'
    title: 'Revisions treated as in use'
  - id: gc-e2e
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/test/e2e/apiextensions_compositions_test.go#L592-L594'
    title: 'End-to-end test for CompositionRevision garbage collection'
  - id: docs-gc
    resource: 'https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/composition/composition-revisions.md#L278-L339'
    title: 'Garbage collect unused revisions'
  - id: gc-design
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/design/one-pager-composition-revision-garbage-collection.md#L1-L5'
    title: 'Composition revision garbage collection one-pager (Draft)'
crossplane_release: v2.5.0
documentation_series: v2.5
source_repository: crossplane/crossplane
source_tag: v2.5.0
source_commit: 90f0698999e9537bc59774f1d9ba541ce112ba55
source_paths:
  - cluster/crds/apiextensions.crossplane.io_compositions.yaml
  - apis/apiextensions/v1/composition_types.go
  - internal/controller/apiextensions/composition/gc.go
  - internal/controller/apiextensions/composition/reconciler.go
documentation_repository: crossplane/docs
documentation_commit: 53e8e17587287469a66248252f5a718a04e2efe5
documentation_paths:
  - content/v2.5/composition/composition-revisions.md
feature_state: Alpha
feature_state_basis: The v2.5 documentation labels revision garbage collection alpha and Crossplane lists --enable-composition-revision-gc under Alpha Features, off by default. The unusedRevisionHistoryLimit field itself is always served by the Composition API.
---

# Overview

Crossplane creates a new CompositionRevision every time a Composition changes
and, by default, never deletes old ones.[^docs-gc] Crossplane v2.5.0 adds
`spec.unusedRevisionHistoryLimit` to Composition and an **Alpha** garbage
collector that deletes the oldest unused revisions beyond that limit. The
collector only runs when Crossplane starts with
`--enable-composition-revision-gc`, which is off by
default.[^limit-crd][^gc-flag][^gc-feature][^gc-wiring][^docs-gc]

# Schema

`unusedRevisionHistoryLimit` is an integer, minimum `0`, default `1`. `0` keeps
every revision. Changing the field does not create a new
CompositionRevision.[^limit-crd][^limit-type][^docs-gc]

```yaml
apiVersion: apiextensions.crossplane.io/v1
kind: Composition
metadata:
  name: example
spec:
  compositeTypeRef:
    apiVersion: example.org/v1alpha1
    kind: PlatformDB
  # Keep up to 3 unused revisions.
  unusedRevisionHistoryLimit: 3
  mode: Pipeline
  pipeline:
  # Removed for brevity
```

Adapted from the v2.5 CompositionRevision documentation.[^docs-gc]

# Behavior

With the flag on, Crossplane collects garbage each time it reconciles a
Composition.[^gc-wiring][^docs-gc] It never deletes:

- the latest revision of the Composition;
- any revision an XR references in `compositionRevisionRef`;
- the newest revision that matches any XR's `compositionRevisionSelector`;
- the newest revision that matches the XRD's `defaultCompositionRevisionSelector`.[^gc-algorithm][^gc-in-use][^docs-gc]

These kept revisions do not count toward the limit. From the remaining unused
revisions, Crossplane deletes the oldest until at most the limit
remain.[^gc-algorithm][^docs-gc] Because in-use revisions are always kept, a
newer revision can be deleted while an older one survives: with revisions 1–5,
an XR pinned to revision 1 by the `Manual` update policy, and the default limit,
Crossplane keeps 1, 4 and 5 and deletes 2 and 3.[^docs-gc] If Crossplane cannot
determine which revisions are in use, it deletes nothing.[^gc-algorithm]

The end-to-end suite exercises the garbage collector.[^gc-e2e]

# Upgrade note

After an upgrade to v2.5.0, every existing Composition gets the default limit of
`1`. The documentation advises setting a larger `unusedRevisionHistoryLimit`
before enabling the flag if more revisions must stay.[^docs-gc]

# Limitations

- The v2.5 page names the limit `revisionHistoryLimit` in one sentence; the
  served field is `unusedRevisionHistoryLimit`.[^docs-gc][^limit-crd]
- The garbage collection one-pager at v2.5.0 is a `Draft` and is historical
  context only; it is not used for any claim above.[^gc-design]

# Relationships

The field belongs to the [Composition](composition.md) API. Which revision an XR
uses is governed by the revision selector and update policy described in
[CompositeResourceDefinition v2](composite-resource-definition.md). Revisions
also pin function versions when steps use
[OCI digest references](../functions/pipeline-function-oci-references.md); a
FunctionRevision they own is garbage-collected once the last CompositionRevision
that references it is deleted.[^docs-roll-out-function-changes]

[^limit-crd]: [Composition unusedRevisionHistoryLimit schema](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/cluster/crds/apiextensions.crossplane.io_compositions.yaml#L322-L333)
[^limit-type]: [Composition UnusedRevisionHistoryLimit field](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/apis/apiextensions/v1/composition_types.go#L82-L92)
[^gc-flag]: [Alpha --enable-composition-revision-gc flag](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/cmd/crossplane/core/core.go#L143)
[^gc-feature]: [EnableAlphaCompositionRevisionGC feature flag](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/features/features.go#L63-L66)
[^gc-wiring]: [Composition reconciler installs the garbage collector only with the flag](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/controller/apiextensions/composition/reconciler.go#L79-L83)
[^gc-algorithm]: [Revision garbage collection algorithm](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/controller/apiextensions/composition/gc.go#L82-L146)
[^gc-in-use]: [Revisions treated as in use](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/internal/controller/apiextensions/composition/gc.go#L148-L220)
[^gc-e2e]: [End-to-end test for CompositionRevision garbage collection](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/test/e2e/apiextensions_compositions_test.go#L592-L594)
[^docs-gc]: [Garbage collect unused revisions](https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/composition/composition-revisions.md#L278-L339)
[^gc-design]: [Composition revision garbage collection one-pager (Draft)](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/design/one-pager-composition-revision-garbage-collection.md#L1-L5)
[^docs-roll-out-function-changes]: [Roll out function changes](https://github.com/crossplane/docs/blob/53e8e17587287469a66248252f5a718a04e2efe5/content/v2.5/composition/composition-revisions.md#L126-L182)
