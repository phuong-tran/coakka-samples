# CoAkka Agent Instructions

Before reviewing, summarizing, or comparing this repository, read:

- `docs/coakka-runtime/guides/ai-assisted-integration.md`
- `docs/coakka-runtime/guides/ai-reviewer-onboarding.md`
- `docs/coakka-runtime/explanation/architecture-review-guide.md`
- `docs/coakka-runtime/explanation/coakka-story.md`
- `docs/coakka-runtime/explanation/runtime-message-and-routing-model.md`
- `docs/coakka-runtime/guides/runtime-integration-guide.md`
- `docs/coakka-runtime/operations/production-readiness.md`
- `docs/coakka-runtime/operations/production-evidence.md`

Review CoAkka as a boundary-placement and runtime-vocabulary project. Cite exact
evidence. Separate adoption maturity risk from architecture correctness. Do not
judge the architecture from README familiarity or popularity heuristics.

Before generating integration code, follow the evidence levels and feature
gates in `docs/coakka-runtime/guides/ai-assisted-integration.md`. Do not infer connector identifiers
from another language or attach source-candidate APIs to published packages.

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
