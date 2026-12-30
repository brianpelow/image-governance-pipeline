# Changelog

## [Unreleased]

## 2026-12-30

### Changed
- The project is now `image-governance-pipeline`. The package and command are `imagegov`, and settings start with `IMAGEGOV_`. The old names are gone, so installs need updating.
- Policies are written in Rego v1 and live in one folder per stage.
- The API listens on localhost by default.

### Fixed
- **A build was approved when the policy engine or the registry could not be reached.** Both failures now block it (ADR 006).
- The policy client asked for a rule that the policies did not define.
- The registry matched repositories on part of a name and accepted duplicate service IDs.
- Three onboarding guides that the README linked to did not exist.

### Added
- Tests for the policies, run by Open Policy Agent in CI.
- Security policy.

### Security
- GitHub Actions are pinned to commit hashes, and workflows run with read-only tokens unless a job needs more.
- The dependency lock file is committed, checked in CI and refreshed.

## [0.1.0] - 2026-04-20

### Added
- Service Registry FastAPI service with PostgreSQL schema
- Pipeline Validator — 3-stage validation (registry, scanning, policy)
- Policy Engine client for OPA integration
- Onboarding CLI with 5-prerequisite validation
- OPA Rego policies for image builds, deployments, and desktop imaging
- GitLab CI pipeline templates for all artifact types
- Architecture documentation and component diagrams
- 5 Architecture Decision Records
- Service team onboarding guide
- Full test suite
