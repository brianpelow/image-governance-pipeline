"""Client for the Open Policy Agent (OPA) data API."""

from __future__ import annotations

import httpx

from imagegov.core.config import PipelineConfig


class PolicyEngineError(RuntimeError):
    """No decision could be obtained. Callers must treat this as a denial."""


class PolicyEngineClient:
    """Asks OPA for a decision on each package's `allow` and `deny` rules.

    In sample mode the build and scan rules are evaluated locally, so the CLI can
    be tried without OPA. Outside sample mode an unreachable or unloaded policy
    raises PolicyEngineError.
    """

    def __init__(
        self, config: PipelineConfig, transport: httpx.BaseTransport | None = None
    ) -> None:
        self.base_url = config.policy_engine_url.rstrip("/")
        self.sample_mode = config.sample_mode
        self.timeout = 30
        self.transport = transport

    def evaluate(self, package: str, input_data: dict) -> tuple[bool, list[str]]:
        """Return (allowed, violations) for a policy package such as "image_build"."""
        if self.sample_mode:
            return _sample_evaluate(package, input_data)
        try:
            with httpx.Client(timeout=self.timeout, transport=self.transport) as client:
                response = client.post(
                    f"{self.base_url}/v1/data/{package}", json={"input": input_data}
                )
                response.raise_for_status()
                result = response.json().get("result")
        except (httpx.HTTPError, ValueError) as exc:
            raise PolicyEngineError(f"Policy engine could not be reached: {exc}") from exc
        # OPA answers 200 with no result when the package is not loaded.
        if not isinstance(result, dict) or not isinstance(result.get("allow"), bool):
            raise PolicyEngineError(f"Policy package '{package}' returned no decision")
        violations = sorted(str(v) for v in result.get("deny", []))
        return result["allow"] and not violations, violations

    def check_image_build(self, service_id: str, dockerfile: str) -> tuple[bool, list[str]]:
        """Check a Dockerfile before a build."""
        return self.evaluate("image_build", {"service_id": service_id, "dockerfile": dockerfile})

    def check_scan_results(
        self,
        image_url: str,
        critical_cves: int,
        high_cves: int,
        secrets_found: bool,
    ) -> tuple[bool, list[str]]:
        """Check scan results before an image is registered."""
        return self.evaluate(
            "image_scan",
            {
                "image_url": image_url,
                "vulnerability_scan": {"critical_cves": critical_cves, "high_cves": high_cves},
                "secret_scan": {"secrets_found": secrets_found},
            },
        )

    def check_deployment(
        self, service_id: str, image_url: str, environment: str
    ) -> tuple[bool, list[str]]:
        """Check a deployment request."""
        return self.evaluate(
            "deployment",
            {"service_id": service_id, "image_url": image_url, "environment": environment},
        )


APPROVED_BASES = ("golden-ubuntu-24.04", "golden-ubuntu-22.04", "golden-rhel-9", "golden-debian-12")


def _sample_evaluate(package: str, data: dict) -> tuple[bool, list[str]]:
    """Local copy of the build and scan rules, for sample mode only."""
    violations = []
    if package == "image_build":
        stages: set[str] = set()
        for line in data.get("dockerfile", "").splitlines():
            words = line.split()
            if not words or words[0].upper() != "FROM":
                continue
            words = [w for w in words[1:] if not w.startswith("--")]
            image = words[0]
            if len(words) >= 3 and words[1].lower() == "as":
                known, stages = image in stages, stages | {words[2]}
            else:
                known = image in stages
            if known:
                continue
            base = image.split("@")[0].rsplit("/", 1)[-1]
            name, _, tag = base.partition(":")
            if name not in APPROVED_BASES:
                violations.append(f"Base image '{image}' is not in the approved list")
            if "@sha256:" not in image and tag in ("", "latest"):
                violations.append(f"Base image '{image}' must use a pinned tag or digest")
    elif package == "image_scan":
        scan = data.get("vulnerability_scan", {})
        if scan.get("critical_cves", 0) > 0:
            violations.append(f"{scan['critical_cves']} critical CVE(s) detected")
        if scan.get("high_cves", 0) > 5:
            violations.append(f"{scan['high_cves']} high CVEs detected (maximum 5)")
        if data.get("secret_scan", {}).get("secrets_found"):
            violations.append("Secrets detected in source")
    else:
        violations.append(f"Package '{package}' has no sample rules")
    return not violations, violations
