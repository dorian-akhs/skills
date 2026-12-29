---
name: swarm-features
description: "Deliver a batch of features in ordered releases. Use when Dorian asks for Swarm Features or autonomous multi-feature delivery using auto-grill, to-spec, to-tickets and Sol-high feature-loop workers."
---

# Swarm Features

Coordinate the batch on Astra. Keep planning, decisions, specifications, ticketing and integration oversight on Astra. Assign implementation and code repairs to Sol with high reasoning effort. Resolve available models before dispatch and record concrete versions. Respect any model versions the user requested. If the required family is missing, continue independent preparation and report the routing blocker.

Dorian defines an explicit Swarm Features request as a request to run auto-grill, to-spec, to-tickets and feature-loop together. Apply their workflow instructions from the linked files. If the host requires separate invocation of a dependency, identify it before starting the batch. During automatic discovery alone, wait for an explicit batch request before starting these user-only workflows.

## Establish the batch

1. Read project instructions, domain terms, current decisions, code, tests and tracker configuration. Reconcile stale plans with shipped behavior. Resolve the delivery branch and its actual base, including stacked PRs. Record the initial SHA, current edits and work that belongs to others.
2. Enumerate the requested features and their acceptance criteria. Preserve release order. If only a feature list was supplied, group by dependencies and show the proposed order. Keep a ledger with release, feature, grill, spec, ticket IDs, dependencies, worker, checks, review verdict and delivery.
3. Locate the sibling skills named below in the active skill source. Read each at its stage, including the references it requires. If the session catalog omits a sibling, check the configured global Skillshare source and project skill directories.

## Plan each feature on Astra

- Run [auto-grill](../auto-grill/SKILL.md) with an independent Astra challenger. Supply facts and the complete decision log after each round. Keep distinct questions, rounds, outcomes and GRILL.md for each feature even when one challenger covers multiple related features. Choose reversible defaults within delegated scope. Identify choices for later owner validation and any genuinely blocking decisions.
- Use [to-spec](../to-spec/SKILL.md) with that report and repository evidence. Include unhappy paths, existing data, external boundaries and observable acceptance tests. For this autonomous workflow, Astra answers the test-seam checkpoint in to-spec and the granularity, merge, split and blocking-edge questions in to-tickets with the independent challenger. Record that review before publication. Preserve explicit user gates.
- Check what the spec step actually published. Run [to-tickets](../to-tickets/SKILL.md) for any missing coverage. Reuse existing tickets. Record real dependencies, including cross-feature edges, and review granularity with the challenger. Follow the configured tracker. For file-based tracking keep a separate file per ticket under the feature's issues directory.
- Before dispatch, map every requested behavior to a ticket and a test or a named manual check. Report the release scope and any material assumptions.

## Implement and integrate

Use [feature-loop](../feature-loop/SKILL.md) as coordinator. Follow its setup, independent reviews, bounded repairs, state and delivery rules. For one requested PR covering the batch, keep a fixed parent baseline and run the combined independent review and delivery once after the last release passes its own checks. For independently released PRs, run a separate loop per delivery.

Work one release at a time. Dispatch only unblocked tickets. Within a release, parallelize disjoint ownership and agree shared contracts first. Give each Sol-high worker the checkout, baseline, local instructions, relevant spec, decision log, ticket IDs, acceptance tests, existing edits to protect and explicit file ownership. Require actual test results, decisions, changed paths and limitations. Workers return to the coordinator. Keep PR creation and review counters with the parent.

Integrate each release, inspect the combined changes and run its acceptance checks before starting the next. Resolve regressions in the same scope. Record evidence and preserve partial work across interruptions. Recheck the target branch for concurrent changes before final review. Include interaction tests across releases, migrations, failure paths and existing callers. Use disposable fixtures for external effects. Respect the user's browser and service permissions.

## Deliver

After feature-loop acceptance, verify the pushed head, PR base and any stack relationships. Keep review, publication, CI and manual validation statuses distinct. Provide the requested report with implemented journeys, ticket coverage, test evidence, residual limitations, deferred decisions and links. Use the user's specified destination and verify its contents. Keep private run artifacts out of application commits. Merge or deploy only when separately requested.
