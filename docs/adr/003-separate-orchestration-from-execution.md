# ADR-003: Separate orchestration from execution

**Status**: Accepted
**Date**: 2026-01-25

## Context

Image builds need orchestration (sequence, decisions, policy) and execution (running build commands). One tool doing both creates tight coupling.

## Decision

The CI system sequences the six stages, asks the policy engine for decisions and keeps the audit trail. A separate automation runner, for example Ansible, runs the artifact-specific build when CI tells it to.

## Consequences

Build playbooks are reusable and can be tested on their own, and the runner can be swapped without changing pipeline logic. Both systems must be up for a build to run, and debugging needs logs from both.
