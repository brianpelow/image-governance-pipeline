# ADR-006: No decision is a denial

**Status**: Accepted
**Date**: 2026-12-30

## Context

The policy client asked OPA for `/v1/data/image_build/allow`, which returns a boolean, and then read it as an object. Every live call failed. The client caught the failure and used a local mock, which had no deployment rules at all, so every deployment was allowed. The registry client did the same: when the registry was down it invented a registration with scanning switched on. `register_image` returned success when nothing was stored. Two Rego rules could not fire: one searched for `latest` with `in` on a string, and one compared versions as text.

## Decision

1. An unreachable policy engine, an unloaded package or a malformed answer raises an error, and the validator records a failure.
2. An unreachable registry blocks the build.
3. Local rules run only in sample mode, which is off unless `--sample` or `IMAGEGOV_SAMPLE=1` is set.
4. Missing scan results are a denial.
5. Policies use Rego v1 syntax and are tested with `opa test` in CI.

## Consequences

The registry and the policy engine are now hard dependencies of every build, as ADR-005 intended. Run both with the availability you need from the pipeline.
