# Experience 1.1 joint release binding

Owner authorized implementation in PR #43 after both project agents verified
the exact pair and agreed the shared synthetic vectors. The exact documents
are included in the PR for normative publication review. Preserve Experience
1.0 and every prior binding.

| Artifact | Version | SHA-256 |
| --- | --- | --- |
| [Experience Contract](../product-world/experience-contract-1.1.md) | 1.1 | `2280cc8e1c53acc71b6325917384a1be53e8b446028c599ed294c336308769ca` |
| [Course Package v1 Semantic Addendum](course-package-semantic-addendum-1.0.1.md) | 1.0.1 | `8508be809017c9225a9c4eae300fc63e9728368b8c306c522ff02cf2852ee4e7` |
| [Shared synthetic vectors](../../apps/backend/tests/experience-11-vectors.json) | 1.1 / 1.0.1 | `52e6d716b1476f2aac8ee5c5d782d3d88ece5da6f5d2bc6cb3a14e6a87afb720` |

Experience 1.1 section 6 retains its historical reference to Addendum 1.0.0.
The exact pair in the table governs new joint release bindings. Course Package
structural schema and transport remain 1.0.0.

## Implementation checkpoint

The privileged operator import accepts an explicit `--experience-binding` with
the ZIP, Experience and addendum SHA-256s. Accepted semantic document versions
and digests live on the release alongside its existing archive digest. A null
binding identifies the legacy path. Bound releases remain staged until compatible
delivery lands. Synthetic source packages retain their release-ineligible status.

Next implement presence-aware typed DTOs and capability checks at the resolved
release boundary. Cover pinned enrollment, replay, direct lesson, translation and
media requests, and any cache or response reuse. Keep ownership and authorization
checks. Return the standard HTTP 409 `client_update_required` response before
dependent bytes or mutations. Then add ordered Web and Android framing and exercise
the common delivery and learning-equivalence vectors. Remove the staging restriction
only with compatible delivery in place. Review exact-head local and hosted evidence,
device accessibility and normative publication before requesting Owner merge review.
Real payload import is a separate pending gate.

## Local evidence for the import checkpoint

The targeted Backend run passed 54 tests, including the shared positive vectors
up to the write boundary, late-marker rejection before writes, and existing
transcript and projection-budget checks. Ten database integration cases were
deselected. Docker was stopped and starting it required operator credentials.
Web passed 34 component tests, one tooling test and the production build.
These checks do not establish client conformance or PostgreSQL acceptance.
