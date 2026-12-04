# Provider development SDK

* [Start with provider-template](start-here.md) - Choose the hand-written provider route, pin the template snapshot, and replace its sample surfaces deliberately.
* [Managed-resource API contracts](managed-resource-apis.md) - Define a modern managed resource and keep authored API inputs separate from generated code and CRDs.
* [Provider configuration and credentials](provider-configuration.md) - Wire namespaced and cluster-scoped configuration, typed usage tracking, and provider-specific credential handling.
* [ProviderConfig deletion protection](provider-config-deletion-protection.md) - Keep a ProviderConfig until managed resources finish deleting, with the crossplane-runtime v2.5.0 usage finalizer.
* [Managed reconciler and external client](managed-reconciler.md) - Implement the typed connector and idempotent Observe, Create, Update, Delete, and Disconnect lifecycle.
* [Generate, test, build, and package](generate-test-package.md) - Run the template's pinned generation and review gates, build the runtime image, and produce an xpkg.
