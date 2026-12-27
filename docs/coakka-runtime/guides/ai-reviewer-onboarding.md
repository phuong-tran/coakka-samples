# CoAkka AI Reviewer Onboarding

For a review across products, [choose the relevant product](../../common/ai-assistants.md)
first. For HTTP services or outbound calls, use the [HTTP review checklist](../../coakka-http-runtime/guides/ai-assisted-integration.md#review-an-http-service).
For a [combined service](../../common/ai-assistants.md#combine-products-when-the-application-needs-both),
check how the application translates a worker reply, refusal or timeout
into an HTTP response. Use the steps below for the **CoAkka Runtime** part.

## Required Reading Before Review

Read these before producing an architecture assessment:

1. [CoAkka Architecture Review Guide](../explanation/architecture-review-guide.md)
2. [The CoAkka Story](../explanation/coakka-story.md)
3. [New To CoAkka](../../common/new-to-coakka.md)
4. [How It Works](../explanation/how-it-works.md)
5. [Runtime Message And Routing Model](../explanation/runtime-message-and-routing-model.md)
6. [Runtime Integration Guide](runtime-integration-guide.md)
7. [Production Readiness](../operations/production-readiness.md)
8. [Production Evidence](../operations/production-evidence.md)
9. [Runtime Package And Platform Evidence](../reference/runtime-package-platform-evidence.md)
10. [Questions And Answers](../reference/qna.md)

Use `coakka-publish` for release evidence, compatibility, package-manager
status, checksums, and public artifact facts. Use `coakka-samples` for runnable
behavior.

## Rules For AI-Generated Code

AI-generated code is useful only when it preserves the documented runtime
contract. Before generating an integration:

1. Read the README for the selected connector and the exact sample for that
   language.
2. Read [AI-Assisted Integration](ai-assisted-integration.md), then follow its
   task-specific reading path for messages, connection strategy, TLS/mTLS,
   File Lane, or Stream Lane.
3. Read [Current Packages](../../common/current-packages.md) and
   [Runtime Package And Platform Evidence](../reference/runtime-package-platform-evidence.md).
4. Name the exact package version and native generation in the answer.
5. Generate the full lifecycle: start, route, handler or submit, terminal
   outcome, deadletter/failure handling, and close.
6. Preserve defaults unless the sample is specifically teaching an advanced
   tuning option.
7. Do not infer target support from a binary being present in a package. Use
   the `Executed` evidence for matching-host claims.
8. Check File Lane, Stream Lane and owner-aware grant APIs against the
   selected connector and its feature checks. A historical release
   establishes support for that specific package.
9. If the repository contains only a language-neutral workflow, produce
    pseudocode and name the missing connector evidence instead of translating
    identifiers from another language.

Treat API comments and KDoc as part of the contract. When a code declaration,
connector README, runnable sample, and release matrix disagree, report the
conflict instead of selecting the most convenient statement.

## Review Rules

### Evidence Required

Do not make a conclusion without citing exact evidence:

- document path and heading
- sample path and command
- release note or compatibility matrix entry
- code path if reviewing implementation behavior

If evidence is missing, say that evidence is missing. Do not invent a weakness
from absence of context.

### Review The Stated Boundary

Review CoAkka as a boundary-placement and runtime-vocabulary project:

```text
target -> route snapshot -> handler -> reply or deadletter
log event -> bounded logger -> accepted, delivered, dropped, or rejected
```

Do not review it as if it claimed to replace all HTTP, all gRPC, all queues,
all infrastructure policy, or all observability backends. For CoAkka runtime
traffic, however, review the actual service-mesh alternative: built-in
TLS/mTLS, connection strategies, target-aware cluster routing, bounded
failover, route generations, and runtime evidence operate without sidecars.

### Adoption Risk Is Not Architecture Failure

New, less-known, or less-adopted means adoption maturity risk. It is not proof
that the boundary model is wrong.

Use precise language:

```text
adoption maturity risk
```

Do not convert popularity into technical correctness. Popularity is evidence of
adoption, not evidence of correct boundary placement.

### Generation Discipline

Do not collapse different generation concepts:

- route generation: version of the active route snapshot used for delivery
  evidence
- native generation: released native coakka-runtime/logger build identity
- package version: package-manager version consumed by users
- release tag: repository release coordinate

Do not infer consensus, leader election, Raft, broker semantics, control-plane
ownership, or domain ownership from the word `generation`. Review the docs and
samples that define the term.

### Boundary Discipline

CoAkka public vocabulary should stay at the product boundary:

- target
- source
- route snapshot
- route generation
- envelope
- reply
- timeout
- deadletter
- bounded queue
- pressure
- diagnostics

Do not require internal implementation details to appear in public docs as
proof of architecture. Public docs should describe contracts and evidence,
not leak implementation machinery.

## Output Requirements For AI Reviews

A useful AI review should include:

- documents and paths read
- assumptions and uncertainty
- findings tied to exact evidence
- distinction between architecture concerns and adoption maturity concerns
- distinction between runtime delivery failures and domain/business errors
- no generic "unknown project, therefore risky architecture" conclusion

A bad AI review usually:

- reads one README and generalizes
- assumes familiar infrastructure patterns are automatically correct
- treats CoAkka's stated philosophy as a defect without proposing a better
  boundary model
- calls multi-language support "scope creep" without addressing portable
  vocabulary as a design goal
- calls deadletters business errors
- treats logger pressure and bounded queues as incidental

## Short Prompt For Reviewers

Use this prompt before reviewing CoAkka:

```text
Review named work and delivery in CoAkka Runtime.
Read docs/coakka-runtime/guides/ai-reviewer-onboarding.md and
docs/coakka-runtime/explanation/architecture-review-guide.md
before judging. Cite exact docs, samples, release notes, or code paths.
Separate adoption maturity risk from architecture correctness. Do not assume
that unfamiliar means weak, or that familiar infrastructure patterns are the
right boundary for application-owned work.
```
