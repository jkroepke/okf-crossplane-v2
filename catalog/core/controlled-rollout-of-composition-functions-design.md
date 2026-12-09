---
type: Crossplane Core Concept
title: Controlled rollout design for Composition Functions
description: Historical design, Accepted at v2.3.3 and Superseded at v2.5.0, whose proposed Function-revision rollout fields are absent from the v2.3.3 through v2.5.0 releases; v2.5.0 instead ships Alpha OCI digest references.
resource: https://github.com/crossplane/crossplane/blob/v2.3.3/design/one-pager-controlled-rollout-of-composition-functions.md
tags: [crossplane, composition-functions, historical-design]
generated: { by: "process:crossplane-okf-generation", at: "2026-12-04T13:00:00Z" }
sources:
  - id: v2-5-0-pipeline-step-fields
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/cluster/crds/apiextensions.crossplane.io_compositions.yaml#L193-L214'
    title: 'v2.5.0 pipeline step function and functionRef fields'
  - id: v2-5-0-rollout-design-v2
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/design/one-pager-controlled-rollout-of-composition-functions-v2.md#L1-L5'
    title: 'v2.5.0 controlled rollout v2 one-pager (Draft)'
  - id: v2-5-0-design-superseded
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/design/defunct/one-pager-controlled-rollout-of-composition-functions.md#L1-L5'
    title: 'v2.5.0 design moved to defunct and marked Superseded by v2'
  - id: v2-3-3-design-title-reviewers-and-accepted-status
    resource: 'https://github.com/crossplane/crossplane/blob/09ffaea39ccaea0f80817e35b5bbd3632b4e7e0d/design/one-pager-controlled-rollout-of-composition-functions.md#L1-L6'
    title: 'v2.3.3 design title, reviewers, and Accepted status'
  - id: v2-3-3-design-proposal
    resource: 'https://github.com/crossplane/crossplane/blob/09ffaea39ccaea0f80817e35b5bbd3632b4e7e0d/design/one-pager-controlled-rollout-of-composition-functions.md#L46-L59'
    title: 'v2.3.3 design proposal'
  - id: v2-3-3-function-revision-fields
    resource: 'https://github.com/crossplane/crossplane/blob/09ffaea39ccaea0f80817e35b5bbd3632b4e7e0d/cluster/crds/pkg.crossplane.io_functions.yaml#L124-L139'
    title: 'v2.3.3 Function revision fields'
  - id: design-s-proposed-activerevisionlimit
    resource: 'https://github.com/crossplane/crossplane/blob/09ffaea39ccaea0f80817e35b5bbd3632b4e7e0d/design/one-pager-controlled-rollout-of-composition-functions.md#L71-L78'
    title: 'design''s proposed activeRevisionLimit'
  - id: v2-3-3-pipeline-function-reference-schema
    resource: 'https://github.com/crossplane/crossplane/blob/09ffaea39ccaea0f80817e35b5bbd3632b4e7e0d/cluster/crds/apiextensions.crossplane.io_compositions.yaml#L144-L152'
    title: 'v2.3.3 pipeline Function reference schema'
  - id: v2-3-3-controller-invocation
    resource: 'https://github.com/crossplane/crossplane/blob/09ffaea39ccaea0f80817e35b5bbd3632b4e7e0d/internal/controller/apiextensions/composite/composition_functions.go#L403-L409'
    title: 'v2.3.3 controller invocation'
  - id: design-s-proposed-revision-fields
    resource: 'https://github.com/crossplane/crossplane/blob/09ffaea39ccaea0f80817e35b5bbd3632b4e7e0d/design/one-pager-controlled-rollout-of-composition-functions.md#L117-L123'
    title: 'design''s proposed revision fields'
source_repository: crossplane/crossplane
source_commit: 09ffaea39ccaea0f80817e35b5bbd3632b4e7e0d
source_paths:
  - design/one-pager-controlled-rollout-of-composition-functions.md
selected_core_release: v2.3.3
selected_core_commit: 09ffaea39ccaea0f80817e35b5bbd3632b4e7e0d
design_status: Accepted
later_design_status: Superseded by v2 (crossplane v2.5.0)
later_core_release: v2.5.0
later_core_commit: 90f0698999e9537bc59774f1d9ba541ce112ba55
---

# Overview

This is **historical design context**, not a record of current behavior. The
document is marked `Accepted`, which shows that its proposal was accepted by
the listed reviewers; it does not show that the proposal was implemented,
released, or remains accurate.[^v2-3-3-design-title-reviewers-and-accepted-status]

The design explicitly proposes a controlled rollout mechanism for Composition
Functions. It does not itself declare that mechanism current or working.[^v2-3-3-design-proposal]

The selected-release [Composition API](composition.md) and the related
[Composition functions](../functions/composition-functions.md) concept record
the current pipeline behavior separately from this historical proposal.

# Design proposal and selected-release evidence

| Subject | What the design declares | What v2.3.3 source proves |
|---|---|---|
| Active Function revisions | Proposed `activeRevisionLimit` so multiple revisions could serve requests. | The Function schema exposes `revisionActivationPolicy` and `revisionHistoryLimit`; it does not establish `activeRevisionLimit` as a v2.3.3 API.[^v2-3-3-function-revision-fields][^design-s-proposed-activerevisionlimit] |
| Pipeline revision choice | Proposed `functionRevisionRef` and `functionRevisionSelector` on each pipeline step. | The pipeline schema establishes `functionRef.name`, and the composition controller invokes that name. It does not establish either proposed revision field or revision-selection behavior.[^v2-3-3-pipeline-function-reference-schema][^v2-3-3-controller-invocation][^design-s-proposed-revision-fields] |

Accordingly, this catalog does **not** describe controlled Function-revision
rollout as current or working in Crossplane v2.3.3. A claim of current behavior
needs selected-release code, a generated schema, a test, or matching stable
documentation—not an accepted design alone.

# Status at Crossplane v2.5.0

At v2.5.0 the one-pager is moved to `design/defunct/` and marked `Superseded by
[v2]`.[^v2-5-0-design-superseded] The v2 one-pager is a `Draft` and is likewise
historical context only.[^v2-5-0-rollout-design-v2]

The v2.5.0 pipeline step schema still has no `functionRevisionRef` or
`functionRevisionSelector`. It instead adds an Alpha `function` field that pins a
step to a function package digest.[^v2-5-0-pipeline-step-fields] That released
mechanism, including canary upgrades through CompositionRevision labels, is
described in
[Reference functions by OCI digest in pipelines](../functions/pipeline-function-oci-references.md).

# Limitations

The design review is pinned to the Crossplane `v2.3.3` release, where it contains
no prominent warning that it is partial, superseded, or inaccurate, but that
absence is not implementation evidence. This bounded review does not make a
roadmap claim; the later status is recorded in the section above.

[^v2-3-3-design-title-reviewers-and-accepted-status]: [v2.3.3 design title, reviewers, and Accepted status](https://github.com/crossplane/crossplane/blob/09ffaea39ccaea0f80817e35b5bbd3632b4e7e0d/design/one-pager-controlled-rollout-of-composition-functions.md#L1-L6)
[^v2-3-3-design-proposal]: [v2.3.3 design proposal](https://github.com/crossplane/crossplane/blob/09ffaea39ccaea0f80817e35b5bbd3632b4e7e0d/design/one-pager-controlled-rollout-of-composition-functions.md#L46-L59)
[^v2-3-3-function-revision-fields]: [v2.3.3 Function revision fields](https://github.com/crossplane/crossplane/blob/09ffaea39ccaea0f80817e35b5bbd3632b4e7e0d/cluster/crds/pkg.crossplane.io_functions.yaml#L124-L139) and [design's proposed activeRevisionLimit](https://github.com/crossplane/crossplane/blob/09ffaea39ccaea0f80817e35b5bbd3632b4e7e0d/design/one-pager-controlled-rollout-of-composition-functions.md#L71-L78)
[^design-s-proposed-activerevisionlimit]: [design's proposed activeRevisionLimit](https://github.com/crossplane/crossplane/blob/09ffaea39ccaea0f80817e35b5bbd3632b4e7e0d/design/one-pager-controlled-rollout-of-composition-functions.md#L71-L78)
[^v2-3-3-pipeline-function-reference-schema]: [v2.3.3 pipeline Function reference schema](https://github.com/crossplane/crossplane/blob/09ffaea39ccaea0f80817e35b5bbd3632b4e7e0d/cluster/crds/apiextensions.crossplane.io_compositions.yaml#L144-L152), [v2.3.3 controller invocation](https://github.com/crossplane/crossplane/blob/09ffaea39ccaea0f80817e35b5bbd3632b4e7e0d/internal/controller/apiextensions/composite/composition_functions.go#L403-L409), and [design's proposed revision fields](https://github.com/crossplane/crossplane/blob/09ffaea39ccaea0f80817e35b5bbd3632b4e7e0d/design/one-pager-controlled-rollout-of-composition-functions.md#L117-L123)
[^v2-3-3-controller-invocation]: [v2.3.3 controller invocation](https://github.com/crossplane/crossplane/blob/09ffaea39ccaea0f80817e35b5bbd3632b4e7e0d/internal/controller/apiextensions/composite/composition_functions.go#L403-L409)
[^design-s-proposed-revision-fields]: [design's proposed revision fields](https://github.com/crossplane/crossplane/blob/09ffaea39ccaea0f80817e35b5bbd3632b4e7e0d/design/one-pager-controlled-rollout-of-composition-functions.md#L117-L123)
[^v2-5-0-design-superseded]: [v2.5.0 design moved to defunct and marked Superseded by v2](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/design/defunct/one-pager-controlled-rollout-of-composition-functions.md#L1-L5)
[^v2-5-0-rollout-design-v2]: [v2.5.0 controlled rollout v2 one-pager (Draft)](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/design/one-pager-controlled-rollout-of-composition-functions-v2.md#L1-L5)
[^v2-5-0-pipeline-step-fields]: [v2.5.0 pipeline step function and functionRef fields](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/cluster/crds/apiextensions.crossplane.io_compositions.yaml#L193-L214)
