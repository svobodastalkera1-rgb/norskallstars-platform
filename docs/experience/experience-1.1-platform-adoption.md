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

Typed lesson projections preserve marker presence for bound releases and omit
both fields on legacy releases. Web and Android advertise
`X-NorskAllstars-Experience: experience-1.1` from their shared HTTP transports.
The server checks capability after authentication and resolves the pinned
release before returning dependent content or changing its learning state.
Missing, repeated or unrecognized advertisements cannot opt in. Unsupported
clients receive HTTP 409 `client_update_required` in the standard error
envelope. Account-level aggregates, catalog and enrollment summary metadata,
and recording erasure remain available. These paths do not deliver dependent
lesson content. API responses and client fetches retain the existing no-store
policy. The clients render localized episode and practice labels in authored
block order without changing focus, adding motion, or duplicating activities.

The operator still accepts only schema `1.0.0` for explicitly bound imports.
The binding remains out of band. Marker validation rejects reserved marker
keys recursively outside authored blocks. Legacy snapshots are exempt.
Keep bound releases staged pending independent runtime acceptance. Verify
PostgreSQL, browser and device compatibility, the learning-equivalence
vectors, and normative publication before requesting Owner merge review.
Real payload import is a separate pending gate.

## Local evidence for the import checkpoint

The targeted Backend run passed 54 tests, including the shared positive vectors
up to the write boundary, late-marker rejection before writes, and existing
transcript and projection-budget checks. Ten database integration cases were
deselected. Docker was stopped and starting it required operator credentials.
Web passed 34 component tests, one tooling test and the production build.
These checks do not establish client conformance or PostgreSQL acceptance.


## Synthetic interoperability R2

All 13 inventory hashes matched. The exact marked ZIP SHA-256 is
`934048fa13338ea1c05849baad574b5a29d2a66b80eb4d9e18334da4c68b4471`.
All archives were explicitly synthetic and release-ineligible. Both media
members matched the existing inventoried synthetic media byte-for-byte.
The archives stayed outside the Git index.

The local probe used the normal archive validator, importer and lesson
projection. The SQL session was stubbed and object writes for accepted
synthetic inputs used temporary local storage. The checks below describe
that boundary, with PostgreSQL and HTTP verification still separate.

| Shared vector | R2 result |
| --- | --- |
| presence | DTO omits absent fields and preserves explicit false. |
| reset-independent | DTO preserves true for canonical, practice and absent scope. Client rendering pending. |
| scope-isolated | Practice appears only on its authored block. |
| late-invalid | All seven archives rejected before the write transaction or any object call. |
| repeated-activity | Both occurrences retain position and independent markers. Only one activity DTO exists. Client interaction and credit checks pending. |
| children-and-resources | Reused audio retains exact transcript and different block scopes. Global activity and stimulus DTOs omit both markers. |
| legacy-pin | Legacy input stages without a semantic binding and its lesson DTO omits markers. Existing database enrollment pin verification pending. |
| immutable-retry | Exact retry returns the staged identity. Repack, omitted binding and changed semantic digest fail without additional row writes in the probe. |
| delivery-paths | HTTP compatibility, cache, replay and direct routes pending. The staged-release publication restriction stays in effect. |
| learning-equivalence | Marked and unmarked inputs yield equal synthetic policies and equivalent lesson DTOs after removing marker fields and normalizing the lesson revision for comparison. Attempts, grading, placement, progress and reading credit still need runtime comparison. |

No discrepancy was found in the covered R2 fixture checks. The remaining
vectors need delivery and client implementation plus isolated runtime evidence.


## Delivery checkpoint

The R2 inventory was reverified and the exact marked ZIP exercised through the
application HTTP router. With SQL and authentication stubbed, two capable
lesson requests succeeded and seven requests lacking capability returned
HTTP 409 and no-store. Denial covered pinned enrollment detail, direct lesson
and media, translation, placement, history and replay start. The earlier
import, retry, legacy and DTO results were reproduced. No discrepancy was
observed at these boundaries. Restoring a real session, exercising
PostgreSQL persistence and comparing learner state remain independent
acceptance tasks.

The prior hosted Backend audit flagged filelock and the Web audit flagged
cross-spawn and minimatch. Android CodeQL stopped during Kotlin Compose plugin
resolution before analysis. These findings remain open and checks remain
mandatory.

## PR 43 dependency follow-up, 2026-12-17

The branch retains the delivery regressions from 85df8a5 and the light scene
contrast adjustment from 6b7ca8c. Local strict backend and low-threshold Web
audits passed with refreshed locks. Web contract regeneration produced no
tracked changes. The Web build, 35 unit tests, four tooling tests and 23
database-independent Experience checks passed. Five database-backed cases
were outside that targeted run. On 4464416 one Android CodeQL job passed and
one failed resolving the Compose marker. Maven Central served the pinned
2.4.20 marker. Preserve the plugin and require fresh hosted analysis,
browser and device results and Owner review before merge.
