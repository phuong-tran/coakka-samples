# CoAkka Agent Instructions

Start with `docs/common/ai-assistants.md`. Match the task to a product
before selecting packages or reviewing the design.

- HTTP routes, client calls to a URL, SSE and WebSocket use
  `docs/coakka-http-runtime/guides/ai-assisted-integration.md`.
  Check the negotiated protocol, client-visible result and shutdown.
- Named work, events, File Lane and Stream Lane use
  `docs/coakka-runtime/guides/ai-assisted-integration.md`.
  For Runtime architecture, follow the reading list in
  `docs/coakka-runtime/guides/ai-reviewer-onboarding.md`.
- Application logging and pressure use
  `docs/coakka-logger/guides/ai-assisted-integration.md`.
  Distinguish admission, queue reads, output success and durability.
- When an HTTP handler calls a Runtime target, trace both operations.
  The application maps business and delivery outcomes to HTTP responses.

Use `docs/common/current-packages.md`, the selected connector's release
record and a matching example. Cite exact paths and distinguish executed
checks from assumptions. Do not infer APIs from another language or apply
candidate code to a published package. Keep adoption risk separate from
technical findings.

## Local Verification And Release Synchronization

Run the applicable verification scripts locally. Keep GitHub Actions out of
the verification and release workflow, and do not require hosted check runs
for a locally verified merge.

After a release, reconcile the published artifact hashes, package ledger,
changelog, consumer guides, runnable pins and replay inputs in both
`coakka-publish` and `coakka-samples`. Project docs from the Core repository's
canonical `public-docs/`. Verify both checkouts locally, merge to `main`
and read back the remote heads before declaring synchronization complete.
Keep older downloads and their evidence attached to their original versions.
