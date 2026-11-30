GPT: Q26 — Supplementary Investigation Specification

Baseline: explorative-math commit 505613a7d4674285ad508be2ebc5c886f6d51cac

Status: PROPOSED, with analytically derived known-answer fixtures.

Preserve existing Q20, Q25, Q26, preregistrations, implementation, and run records unchanged.

Q26-A — Separate measurement coordinates

Record independently:

* Geometric rank.
* Available operation kinds.
* Minimum sufficient subset of operation kinds.
* Minimum sequential composition depth.
* Minimum total operation applications.
* Construction dependency graph.
* Reachable-set cardinality.
* Missing target members.
* Additional reached members.
* Unresolved equivalence readings.

For branching constructions, distinguish maximum dependency-path depth from total operation applications.

Do not substitute one coordinate for another.

Q26-B — Operation classification

Before examining target closure, declare three candidate classifications:

1. Operations acting on diagrams.
2. Operations acting on groups or group actions.
3. Operations acting on point sets.

Record operations that occupy more than one classification without forcing exclusive assignment.

Test whether regrouping preserves reachable sets, construction histories, depth, and residual membership.

A classification fixed before execution is not automatically invariant.

Q26-C — Known-answer controls

K01: Distinct operation counts with identical eventual reachability.

K02: Arbitrarily increasing sequential depth on a one-dimensional substrate.

K03: Equivalent transformations represented as separate operations and as one parameterized operation.

K04: Equal target and reached cardinalities with unequal membership.

K05: Identical operation collections applied in different orders, with distinguishable results.

K06: Independent construction histories reaching equivalent objects.

Retain all outcomes, including failures to distinguish.

Q20 — Ordered composition

Represent constructions as dependency graphs rather than only unordered collections of rule kinds.

Enumerate fixed-order compositions and explicitly declare repetition limits, branching permissions, and stopping conditions.

Compare each reachable set against the existing bounded reference.

Record order-dependent differences without assuming they are defects.

Q25 — Non-convex branch

Retain the proposed rank-3 investigation independently.

Declare the fourth operation kind before execution.

Develop a reader that supports self-intersecting faces.

Separate failure of geometric construction from failure of the measurement instrument.

Do not use the arbitrary-operation depth counterexample as evidence against the specific Wythoff rank-bound question.

Acceptance conditions

A zero cardinality difference is not sufficient evidence of target closure.

Where reference membership is unavailable, record COUNT_MATCH and membership UNRESOLVED.

Where equivalence is not established, preserve both constructions.

Every rank-bound reading must declare the operation menu, classification, target domain, measurement resolution, and whether the bound could have failed under those conditions.

No existing repository records are overwritten.

Runtime: Python standard library only. Execution isolated and offline. Original contributions CC0.
