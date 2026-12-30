# Architecture Overview

## The 6-stage control flow

Every artifact build passes through the same 6 stages regardless of type.

```
TRIGGER
  |
  v
VALIDATE -----> FAIL if: repo not registered, scanning disabled, policy violation
  |
  v
BUILD
  |
  v
SCAN ---------> FAIL if: critical CVE, secret detected, OPA policy violation
  |
  v
REGISTER
  |
  v
DEPLOY
```

## Component responsibilities

| Component | Responsibility | Technology |
|-----------|---------------|------------|
| Service Registry | Service ownership, SLOs, dependencies | FastAPI, in-memory store in this reference |
| Policy Engine | Rego policy evaluation, build authorization | OPA |
| Pipeline Validator | Step 2 orchestration | Python |
| CI system | Pipeline orchestration, audit trail | Any CI system |
| Automation runner | Build execution (Podman/Packer/DISM) | For example Ansible |
| Artifact Registry | Image storage, RBAC, layer deduplication | Harbor/ECR |

## Artifact type comparison

| Stage | Container | Linux VM | Desktop |
|-------|-----------|----------|---------|
| Trigger | Git push | Git push | Patch Tuesday |
| Build tool | Podman | Packer | DISM |
| Scan | Trivy + Gitleaks | Trivy | SCAP + OPA |
| Deploy | ArgoCD / K8s | Terraform | Endpoint management |

## Step 2 (VALIDATE) detail

Two API calls must succeed, and any failure to get an answer blocks the build:

```
1. GET /api/repos/{org}/{repo}     -> FAIL if repo not registered
                                   -> FAIL if scanning is not enabled
2. POST /v1/data/image_build       -> FAIL if denied, or if no decision comes back
```

## Step 5 (REGISTER) detail

```
1. Push image to artifact registry (with layer deduplication)
2. POST /api/services/{service_id}/images -> record metadata
```
