"""Service registry client."""

from __future__ import annotations

import zlib
from typing import Any
from urllib.parse import quote

import httpx

from imagegov.core.config import PipelineConfig
from imagegov.models.service import ImageRegistration, OnboardingStatus, ServiceRegistration


class RegistryError(RuntimeError):
    """The registry could not be read or written. Builds must not proceed."""


class ServiceRegistryClient:
    """Client for the service registry API. Sample mode answers locally."""

    def __init__(
        self, config: PipelineConfig, transport: httpx.BaseTransport | None = None
    ) -> None:
        self.base_url = config.service_registry_url.rstrip("/")
        self.sample_mode = config.sample_mode
        self.timeout = 30
        self.transport = transport

    def _call(self, method: str, path: str, body: dict | None = None) -> dict[str, Any] | None:
        """Call the registry. Returns None on 404 and raises on any other failure."""
        try:
            with httpx.Client(timeout=self.timeout, transport=self.transport) as client:
                response = client.request(method, f"{self.base_url}{path}", json=body)
                if response.status_code == 404:
                    return None
                response.raise_for_status()
                return response.json()
        except (httpx.HTTPError, ValueError) as exc:
            raise RegistryError(f"Service registry could not be reached: {exc}") from exc

    def get_service_by_repo(self, repo_url: str) -> ServiceRegistration | None:
        """Look up a service by repository path (org/repo)."""
        if self.sample_mode:
            return sample_service(repo_url)
        data = self._call("GET", f"/api/repos/{quote(repo_url)}")
        return ServiceRegistration(**data) if data else None

    def get_service(self, service_id: str) -> ServiceRegistration | None:
        """Look up a service by ID."""
        data = self._call("GET", f"/api/services/{quote(service_id, safe='')}")
        return ServiceRegistration(**data) if data else None

    def register_service(self, registration: ServiceRegistration) -> ServiceRegistration:
        """Register a service."""
        if self.sample_mode:
            sample = sample_service(registration.repo_url)
            return registration.model_copy(update={"service_id": sample.service_id})
        data = self._call("POST", "/api/services", registration.model_dump())
        if data is None:
            raise RegistryError("Service registry has no registration endpoint at this URL")
        return ServiceRegistration(**data)

    def register_image(self, image: ImageRegistration) -> None:
        """Record a built image. Raises if the registry did not store it."""
        path = f"/api/services/{quote(image.service_id, safe='')}/images"
        if self._call("POST", path, image.model_dump()) is None:
            raise RegistryError(f"Service not found: {image.service_id}")

    def get_onboarding_status(self, service_name: str) -> OnboardingStatus:
        """Get onboarding progress for a service."""
        if self.sample_mode:
            return OnboardingStatus(service_name=service_name)
        data = self._call("GET", f"/api/onboarding/{quote(service_name, safe='')}")
        return OnboardingStatus(**data) if data else OnboardingStatus(service_name=service_name)


def sample_service(repo_url: str) -> ServiceRegistration:
    """A made-up registration for sample mode, with an ID that is stable per repo."""
    name = repo_url.rstrip("/").rsplit("/", 1)[-1]
    return ServiceRegistration(
        service_id=f"SAMPLE-{zlib.crc32(repo_url.encode()) % 100_000:05d}",
        service_name=name,
        owner=f"team-{name}@example.com",
        repo_url=repo_url,
        tier=2,
        security_scanning_enabled=True,
        observability_enabled=True,
    )
