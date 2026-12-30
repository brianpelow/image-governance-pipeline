"""Pipeline Validator — Step 2 of the control flow."""

from __future__ import annotations

from datetime import UTC, datetime

from imagegov.core.config import PipelineConfig
from imagegov.models.service import ValidationResult
from imagegov.policy.client import PolicyEngineClient, PolicyEngineError
from imagegov.registry.client import RegistryError, ServiceRegistryClient


class PipelineValidator:
    """
    Implements Step 2 (VALIDATE) of the 6-stage control flow.

    Makes three sequential checks before any build is permitted:
    1. Service is registered in Service Registry
    2. Security scanning is enabled for the repo
    3. Policy Engine approves the build request
    """

    def __init__(self, config: PipelineConfig) -> None:
        self.registry = ServiceRegistryClient(config)
        self.policy = PolicyEngineClient(config)

    def validate(self, repo_url: str, dockerfile: str = "") -> ValidationResult:
        """
        Run the full 3-step validation.
        Returns a ValidationResult — pipeline proceeds only if result.can_build is True.
        """
        result = ValidationResult(
            repo_url=repo_url,
            checked_at=datetime.now(UTC).isoformat(),
        )

        # API Call #1: Check if repo is registered
        try:
            service = self.registry.get_service_by_repo(repo_url)
        except RegistryError as exc:
            result.failures.append(str(exc))
            return result
        if service is None:
            result.failures.append(
                f"Repository '{repo_url}' is not registered in the Service Registry. "
                f"Register at: service-registry.example.com/register"
            )
            return result

        result.service_id = service.service_id

        # API Call #2: Check security scanning is enabled
        if not service.security_scanning_enabled:
            result.failures.append(
                f"Service {service.service_id} does not have security scanning enabled. "
                f"Enable SAST/secret scanning in your CI pipeline."
            )
            return result

        # API call 2: Policy Engine evaluation
        if not dockerfile.strip():
            result.failures.append("No Dockerfile was provided, so build policy was not checked.")
            return result
        try:
            allowed, violations = self.policy.check_image_build(service.service_id, dockerfile)
        except PolicyEngineError as exc:
            result.failures.append(str(exc))
            return result
        if not allowed:
            result.policy_violations.extend(violations or ["Policy denied the build"])
            return result

        result.passed = True
        return result

    def validate_scan_results(
        self,
        service_id: str,
        image_url: str,
        critical_cves: int,
        high_cves: int,
        secrets_found: bool,
    ) -> ValidationResult:
        """
        Run Step 4 (SCAN) policy validation.
        Called after Trivy and Gitleaks have completed.
        """
        result = ValidationResult(
            repo_url="",
            service_id=service_id,
            checked_at=datetime.now(UTC).isoformat(),
        )

        try:
            allowed, violations = self.policy.check_scan_results(
                image_url, critical_cves, high_cves, secrets_found
            )
        except PolicyEngineError as exc:
            result.failures.append(str(exc))
            return result

        if not allowed:
            result.policy_violations.extend(violations or ["Policy denied the image"])
            return result

        result.passed = True
        return result
