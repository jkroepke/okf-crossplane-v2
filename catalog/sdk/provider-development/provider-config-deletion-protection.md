---
type: Crossplane Development Guide
title: ProviderConfig deletion protection while managed resources terminate
description: How crossplane-runtime v2.5.0 keeps a ProviderConfig available until its managed resources finish deleting, using a ProviderConfigUsage finalizer owned by the managed reconciler, and how providers configure or disable it.
resource: https://github.com/crossplane/crossplane-runtime
tags: [crossplane, sdk, provider-development, providerconfig, usage, deletion, finalizer]
generated: { by: "process:crossplane-okf-generation", at: "2026-12-04T14:30:00Z" }
sources:
  - id: provider-template-go-mod
    resource: 'https://github.com/crossplane/provider-template/blob/a74b386da0ec848036e16ff0a207c5a16bc9827f/go.mod#L1-L19'
    title: 'provider-template go.mod pins crossplane-runtime v2.3.3'
  - id: pcu-finalizer-const
    resource: 'https://github.com/crossplane/crossplane-runtime/blob/b078241b560079ff73f0ba66609199b7c83267a7/pkg/resource/providerconfig.go#L52-L54'
    title: 'ProviderConfigUsageFinalizer constant'
  - id: pcu-cleaner-interface
    resource: 'https://github.com/crossplane/crossplane-runtime/blob/b078241b560079ff73f0ba66609199b7c83267a7/pkg/resource/providerconfig.go#L167-L212'
    title: 'ProviderConfigUsageCleaner, CleanerFns and no-op cleaner'
  - id: pcu-tracker-protect-untrack
    resource: 'https://github.com/crossplane/crossplane-runtime/blob/b078241b560079ff73f0ba66609199b7c83267a7/pkg/resource/providerconfig.go#L290-L332'
    title: 'Namespaced tracker Protect and Untrack'
  - id: default-cleaner
    resource: 'https://github.com/crossplane/crossplane-runtime/blob/b078241b560079ff73f0ba66609199b7c83267a7/pkg/reconciler/managed/reconciler.go#L627-L689'
    title: 'Default cleaner chosen from managed-resource scope and scheme'
  - id: cleaner-option
    resource: 'https://github.com/crossplane/crossplane-runtime/blob/b078241b560079ff73f0ba66609199b7c83267a7/pkg/reconciler/managed/reconciler.go#L866-L884'
    title: 'WithProviderConfigUsageCleaner reconciler option'
  - id: protect-after-connect
    resource: 'https://github.com/crossplane/crossplane-runtime/blob/b078241b560079ff73f0ba66609199b7c83267a7/pkg/reconciler/managed/reconciler.go#L1271-L1285'
    title: 'Managed reconciler protects the usage after Connect'
  - id: untrack-after-finalizer
    resource: 'https://github.com/crossplane/crossplane-runtime/blob/b078241b560079ff73f0ba66609199b7c83267a7/pkg/reconciler/managed/reconciler.go#L1408-L1434'
    title: 'Managed reconciler releases the usage after removing its finalizer'
  - id: pc-reconciler-blocks
    resource: 'https://github.com/crossplane/crossplane-runtime/blob/b078241b560079ff73f0ba66609199b7c83267a7/pkg/reconciler/providerconfig/reconciler.go#L200-L247'
    title: 'ProviderConfig reconciler counts usages and blocks deletion'
  - id: pc-reconciler-release
    resource: 'https://github.com/crossplane/crossplane-runtime/blob/b078241b560079ff73f0ba66609199b7c83267a7/pkg/reconciler/providerconfig/reconciler.go#L303-L359'
    title: 'ProviderConfig reconciler releases usages whose owner is gone or finished'
  - id: pc-reconciler-orphans
    resource: 'https://github.com/crossplane/crossplane-runtime/blob/b078241b560079ff73f0ba66609199b7c83267a7/pkg/reconciler/providerconfig/reconciler.go#L274-L301'
    title: 'Orphaned usages are released and deleted'
  - id: non-gc-finalizers
    resource: 'https://github.com/crossplane/crossplane-runtime/blob/b078241b560079ff73f0ba66609199b7c83267a7/pkg/meta/meta.go#L206-L221'
    title: 'NonGCFinalizers ignores Kubernetes propagation finalizers'
  - id: pcu-design
    resource: 'https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/design/one-pager-providerconfigusage-deletion-protection.md#L1-L5'
    title: 'ProviderConfig deletion protection one-pager (Draft)'
source_repository: crossplane/crossplane-runtime
source_tag: v2.5.0
source_commit: b078241b560079ff73f0ba66609199b7c83267a7
source_paths:
  - pkg/resource/providerconfig.go
  - pkg/reconciler/managed/reconciler.go
  - pkg/reconciler/providerconfig/reconciler.go
  - pkg/meta/meta.go
feature_state: Not stated by selected sources
feature_state_basis: SDK behavior in crossplane-runtime v2.5.0 without a lifecycle label; it is on by default for providers built on that release.
---

# Overview

A ProviderConfig already refuses to finish deleting while ProviderConfigUsages
reference it.[^pc-reconciler-blocks] A usage, however, is owned by its managed
resource, so Kubernetes garbage collection could remove it while the managed
resource was still deleting its external resource, and the ProviderConfig with
its credentials could go first.[^pcu-cleaner-interface][^pcu-tracker-protect-untrack]

crossplane-runtime v2.5.0 closes that gap. The managed reconciler puts the
`finalizer.providerconfigusage.crossplane.io` finalizer on the usage and removes
it only after external teardown, so the ProviderConfig stays available until
its managed resources finish deleting.[^pcu-finalizer-const][^protect-after-connect][^untrack-after-finalizer]

# Behavior

1. After the external client connects, the managed reconciler calls `Protect`,
   which adds the finalizer to the managed resource's usage. A usage that is
   already being deleted is left alone and is protected again once it is
   recreated.[^protect-after-connect][^pcu-tracker-protect-untrack]
2. On deletion, the reconciler deletes the external resource, removes the managed
   resource finalizer, and then calls `Untrack` to remove the usage
   finalizer.[^untrack-after-finalizer][^pcu-tracker-protect-untrack]
3. The ProviderConfig reconciler also releases a terminating, protected usage
   when its owner is gone, was recreated with a new UID, or has finished
   teardown. It reads the owner from the API server, not the cache, and keeps
   blocking if it cannot read the owner.[^pc-reconciler-release]
4. "Finished teardown" means deleted with no finalizers left except the
   Kubernetes `foregroundDeletion` and `orphan` propagation finalizers.[^pc-reconciler-release][^non-gc-finalizers]
5. A usage without a controller reference, for example after a backup restore
   stripped it, is unprotected and deleted.[^pc-reconciler-orphans]

# Provider configuration

Protection is on by default. The reconciler builds a cleaner from the managed
resource's scope (legacy cluster-scoped or namespaced) and the single
ProviderConfigUsage kind of that scope registered in the manager's scheme, so
most providers need no code change.[^default-cleaner][^cleaner-option]

| Situation | What to do |
|---|---|
| The scheme registers exactly one usage kind for the scope | Nothing; the default cleaner is used.[^default-cleaner] |
| The scheme registers none or several usage kinds for the scope | The default is a no-op cleaner; pass `managed.WithProviderConfigUsageCleaner(...)` to enable protection.[^default-cleaner][^cleaner-option] |
| Protection must be off | Pass `managed.WithProviderConfigUsageCleaner(resource.NewNopProviderConfigUsageCleaner())`.[^pcu-cleaner-interface][^cleaner-option] |

The cleaner only locates the usage of a managed resource. It does not have to be
the tracker that records usages at the provider's connect site; a separately
built tracker with the same client and usage type behaves the
same.[^cleaner-option] `resource.ProviderConfigUsageCleanerFns` adapts plain
functions to the interface.[^pcu-cleaner-interface]

# Limitations

- The provider-template snapshot this catalog uses pins crossplane-runtime
  v2.3.3.[^provider-template-go-mod] Inferred: a provider generated from it gets
  this protection only after it moves to crossplane-runtime v2.5.0 or later.
- The ProviderConfigUsage deletion protection one-pager in Crossplane v2.5.0 is
  a `Draft` and is historical context only.[^pcu-design]

# Relationships

This extends the usage tracking in
[Provider configuration, credential extraction, and usage tracking](provider-configuration.md)
and adds a step to the [managed reconciler](managed-reconciler.md) lifecycle.
For the user-facing view of ProviderConfig selection and usages, see
[References and ProviderConfig](../../core/managed-resource-references-and-provider-config.md).

[^pcu-finalizer-const]: [ProviderConfigUsageFinalizer constant](https://github.com/crossplane/crossplane-runtime/blob/b078241b560079ff73f0ba66609199b7c83267a7/pkg/resource/providerconfig.go#L52-L54)
[^pcu-cleaner-interface]: [ProviderConfigUsageCleaner, CleanerFns and no-op cleaner](https://github.com/crossplane/crossplane-runtime/blob/b078241b560079ff73f0ba66609199b7c83267a7/pkg/resource/providerconfig.go#L167-L212)
[^pcu-tracker-protect-untrack]: [Namespaced tracker Protect and Untrack](https://github.com/crossplane/crossplane-runtime/blob/b078241b560079ff73f0ba66609199b7c83267a7/pkg/resource/providerconfig.go#L290-L332)
[^default-cleaner]: [Default cleaner chosen from managed-resource scope and scheme](https://github.com/crossplane/crossplane-runtime/blob/b078241b560079ff73f0ba66609199b7c83267a7/pkg/reconciler/managed/reconciler.go#L627-L689)
[^cleaner-option]: [WithProviderConfigUsageCleaner reconciler option](https://github.com/crossplane/crossplane-runtime/blob/b078241b560079ff73f0ba66609199b7c83267a7/pkg/reconciler/managed/reconciler.go#L866-L884)
[^protect-after-connect]: [Managed reconciler protects the usage after Connect](https://github.com/crossplane/crossplane-runtime/blob/b078241b560079ff73f0ba66609199b7c83267a7/pkg/reconciler/managed/reconciler.go#L1271-L1285)
[^untrack-after-finalizer]: [Managed reconciler releases the usage after removing its finalizer](https://github.com/crossplane/crossplane-runtime/blob/b078241b560079ff73f0ba66609199b7c83267a7/pkg/reconciler/managed/reconciler.go#L1408-L1434)
[^pc-reconciler-blocks]: [ProviderConfig reconciler counts usages and blocks deletion](https://github.com/crossplane/crossplane-runtime/blob/b078241b560079ff73f0ba66609199b7c83267a7/pkg/reconciler/providerconfig/reconciler.go#L200-L247)
[^pc-reconciler-release]: [ProviderConfig reconciler releases usages whose owner is gone or finished](https://github.com/crossplane/crossplane-runtime/blob/b078241b560079ff73f0ba66609199b7c83267a7/pkg/reconciler/providerconfig/reconciler.go#L303-L359)
[^pc-reconciler-orphans]: [Orphaned usages are released and deleted](https://github.com/crossplane/crossplane-runtime/blob/b078241b560079ff73f0ba66609199b7c83267a7/pkg/reconciler/providerconfig/reconciler.go#L274-L301)
[^non-gc-finalizers]: [NonGCFinalizers ignores Kubernetes propagation finalizers](https://github.com/crossplane/crossplane-runtime/blob/b078241b560079ff73f0ba66609199b7c83267a7/pkg/meta/meta.go#L206-L221)
[^pcu-design]: [ProviderConfig deletion protection one-pager (Draft)](https://github.com/crossplane/crossplane/blob/90f0698999e9537bc59774f1d9ba541ce112ba55/design/one-pager-providerconfigusage-deletion-protection.md#L1-L5)
[^provider-template-go-mod]: [provider-template go.mod pins crossplane-runtime v2.3.3](https://github.com/crossplane/provider-template/blob/a74b386da0ec848036e16ff0a207c5a16bc9827f/go.mod#L1-L19)
