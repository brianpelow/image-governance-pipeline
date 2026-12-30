# image-governance-pipeline

> A reference design for policy-gated image builds: a service registry, Open Policy Agent policies and a build validator that fail closed.

![CI](https://github.com/brianpelow/image-governance-pipeline/actions/workflows/ci.yml/badge.svg)
![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.12+-green.svg)

## Overview

Container images, VM images and desktop images are usually built by different tools with different controls. This repository puts them behind one six-stage flow, so an auditor can ask the same question of each and get the same kind of answer.

It is a generic reference built from public tools and public standards. It does not describe any organization's systems.

## The six stages

```
1. TRIGGER     Git push, schedule or manual dispatch
2. VALIDATE    Registry lookup and build policy
3. BUILD       Automation runner executes the build
4. SCAN        Vulnerability and secret scans, then scan policy
5. REGISTER    Push to the artifact registry, record in the service registry
6. DEPLOY      Deployment policy, then GitOps or endpoint management
```

This repository implements the checks in stages 2 and 4, the registry for stage 5, and the policy for stage 6. Triggering, building, scanning and deploying are done by your CI system and are not included.

## What is here

| Component | Where | What it does |
|-----------|-------|--------------|
| Service registry | `src/imagegov/registry/api.py` | Owners, tiers, SLOs and images. In-memory; add a database before real use |
| Build validator | `src/imagegov/validator/` | Decides whether a build may start and whether an image may be registered |
| Policies | `policies/` | Rego v1 rules for builds, scans, deployments and desktop images, with tests |
| CLI | `imagegov` | `register`, `status`, `onboard`, `validate` |

## Quick start

```bash
pip install git+https://github.com/brianpelow/image-governance-pipeline

# Try it with sample data, no servers needed
imagegov validate --repo org/api --dockerfile ./Dockerfile --sample

# Run the real thing: OPA and the registry in two terminals
opa run --server policies/
python -m imagegov.registry.api

imagegov register --name api --owner team@example.com --repo org/api --tier 1
imagegov validate --repo org/api --dockerfile ./Dockerfile
```

`validate` exits 1 when a build is blocked. If the registry or OPA cannot be reached, the build is blocked too. See [ADR-006](docs/adr/006-no-decision-is-a-denial.md).

## Configuration

| Variable | Description | Default |
|----------|-------------|---------|
| `IMAGEGOV_REGISTRY_URL` | Service registry | `http://localhost:8001` |
| `IMAGEGOV_POLICY_URL` | OPA server | `http://localhost:8181` |
| `IMAGEGOV_HOST` | Address the registry binds to | `127.0.0.1` |
| `IMAGEGOV_SAMPLE` | Set to `1` for sample data | off |

The registry has no authentication. Put it behind a proxy that authenticates before you expose it.

## Documentation

- [Architecture](docs/architecture/overview.md)
- [Decision records](docs/adr/README.md)
- [Onboarding a service](docs/onboarding/01-register-service.md)

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

Apache 2.0
