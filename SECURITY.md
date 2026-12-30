# Security policy

## Reporting a vulnerability

Open a [private security advisory](https://github.com/brianpelow/image-governance-pipeline/security/advisories/new) rather than a public issue. Expect a first response within seven days.

## Scope

This is a reference design. The registry API keeps its data in memory, has no login and listens on localhost. Put authentication and a database in front of it before using it for anything real.

The policies decide whether an image may be built, registered or deployed. Protect changes to `policies/` the way you protect production access. If the registry or Open Policy Agent cannot be reached, the build is blocked.

Sample mode (`--sample` or `IMAGEGOV_SAMPLE=1`) skips both and must never be set in a pipeline.

## Supported versions

Fixes go to the `main` branch. There are no maintained release branches.
