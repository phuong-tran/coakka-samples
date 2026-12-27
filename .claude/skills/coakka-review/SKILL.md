---
name: coakka-review
description: Review CoAkka HTTP Runtime, Runtime and Logger integrations or compare their published packages and examples.
---

# CoAkka Review Skill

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
