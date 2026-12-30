# Contributing

## Development setup

```bash
git clone https://github.com/brianpelow/image-governance-pipeline
cd image-governance-pipeline
uv sync --all-extras
uv run pytest
```

## Adding OPA policies

1. Add Rego policy to policies/<domain>/
2. Add tests to policies/policies_test.rego
3. Test with: opa test policies/
4. Document the policy in docs/adr/ if it represents a significant decision

## Standards

- All PRs require passing CI
- Test coverage must not decrease
- OPA policies must have corresponding test cases
- Update CHANGELOG.md for user-facing changes
