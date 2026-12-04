# Function Model

* [Crossplane Functions](overview.md) - Understand the two function roles and their shared package and protocol.
* [Function package](package.md) - Install a composition-capable or operation-capable function package.

# Composition Functions

* [Composition functions](composition-functions.md) - Continuously reconcile XRs through ordered Composition pipelines.
* [Composition function credentials](composition-function-credentials.md) - Pass Secret data to a function, with v2.5.0 `resolvePolicy: Optional` for Secrets that may not exist yet.
* [Reference functions by OCI digest](pipeline-function-oci-references.md) - Alpha v2.5.0 pipeline steps pinned to a function package digest, for per-revision function versions and canary upgrades.
* [Composition Functions specification](composition-function-specification.md) - Normative contract for serving, desired state, packaging, and runtime assumptions.

* [function-environment-configs](function-environment-configs/index.md) - Select and merge EnvironmentConfigs into pipeline context.
* [function-go-templating](function-go-templating/index.md) - Render desired resources from Go templates in a composition pipeline.
* [function-sequencer](function-sequencer/index.md) - Gate dependent desired resources with declared readiness sequencing and XR Events.
* [function-auto-ready](function-auto-ready/index.md) - Determine desired composed-resource readiness from observed resources.
* [function-kro](function-kro/index.md) - Evaluate KRO-style YAML and CEL resource graphs in a Composition pipeline.
* [EnvironmentConfig, Go templating, and readiness pipeline](environment-config-pipeline.md) - Order the three functions by their context and desired-resource dependencies.

# Operation Functions

* [Operation functions](operation-functions.md) - Run Alpha once-to-completion operational pipelines.
* [Scheduled and watched Operations](scheduled-and-watched-operations.md) - Trigger operation pipelines on schedules or resource changes.
