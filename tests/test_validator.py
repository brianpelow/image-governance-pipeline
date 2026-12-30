"""Tests for Pipeline Validator."""

from imagegov.core.config import PipelineConfig
from imagegov.validator.pipeline import PipelineValidator


def test_validate_registered_repo_passes() -> None:
    config = PipelineConfig(sample_mode=True)
    validator = PipelineValidator(config)
    result = validator.validate(
        "org/retail-banking-api", "FROM golden-ubuntu-22.04:v2.1\nRUN apt-get update\n"
    )
    assert result.service_id != ""
    assert result.can_build is True


def test_validate_unapproved_dockerfile_fails() -> None:
    config = PipelineConfig(sample_mode=True)
    validator = PipelineValidator(config)
    result = validator.validate(
        "org/retail-banking-api", "FROM ubuntu:latest\nRUN apt-get update\n"
    )
    assert result.can_build is False
    assert len(result.policy_violations) > 0


def test_validate_scan_results_clean_passes() -> None:
    config = PipelineConfig(sample_mode=True)
    validator = PipelineValidator(config)
    result = validator.validate_scan_results(
        service_id="SVC-12345",
        image_url="registry.example.com/test:sha-abc123",
        critical_cves=0,
        high_cves=2,
        secrets_found=False,
    )
    assert result.passed is True
    assert result.can_build is True


def test_validate_scan_results_critical_cve_fails() -> None:
    config = PipelineConfig(sample_mode=True)
    validator = PipelineValidator(config)
    result = validator.validate_scan_results(
        service_id="SVC-12345",
        image_url="registry.example.com/test:sha-abc123",
        critical_cves=1,
        high_cves=0,
        secrets_found=False,
    )
    assert result.can_build is False
    assert len(result.policy_violations) > 0


def test_validate_scan_results_secrets_fails() -> None:
    config = PipelineConfig(sample_mode=True)
    validator = PipelineValidator(config)
    result = validator.validate_scan_results(
        service_id="SVC-12345",
        image_url="registry.example.com/test:sha-abc123",
        critical_cves=0,
        high_cves=0,
        secrets_found=True,
    )
    assert result.can_build is False


def test_unreachable_registry_blocks_the_build() -> None:
    config = PipelineConfig(service_registry_url="http://127.0.0.1:9")
    result = PipelineValidator(config).validate("org/api", "FROM golden-rhel-9:v1\n")
    assert result.can_build is False
    assert "could not be reached" in result.failures[0]


def test_no_dockerfile_is_not_a_pass() -> None:
    result = PipelineValidator(PipelineConfig(sample_mode=True)).validate("org/api")
    assert result.can_build is False
