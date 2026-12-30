"""Registry client and API."""

from __future__ import annotations

import httpx
import pytest
from fastapi.testclient import TestClient

from imagegov.core.config import PipelineConfig
from imagegov.models.service import ImageRegistration, ServiceRegistration
from imagegov.registry.api import app
from imagegov.registry.client import RegistryError, ServiceRegistryClient, sample_service


def client(code: int) -> ServiceRegistryClient:
    transport = httpx.MockTransport(lambda request: httpx.Response(code, json={}))
    return ServiceRegistryClient(PipelineConfig(), transport=transport)


def test_sample_service_is_labelled_and_stable() -> None:
    assert sample_service("org/api").service_id == sample_service("org/api").service_id
    assert sample_service("org/api").service_id.startswith("SAMPLE-")


def test_unknown_repo_is_none() -> None:
    assert client(404).get_service_by_repo("org/api") is None


def test_failures_raise() -> None:
    down = client(503)
    service = ServiceRegistration(service_name="a", owner="t@example.com", repo_url="o/a")
    for call in (
        lambda: down.get_service_by_repo("o/a"),
        lambda: down.get_service("S"),
        lambda: down.register_service(service),
        lambda: down.register_image(ImageRegistration(service_id="S", image_url="i")),
        lambda: down.get_onboarding_status("a"),
    ):
        with pytest.raises(RegistryError):
            call()


def test_api_matches_the_exact_repository() -> None:
    api = TestClient(app)
    body = {
        "service_id": "SVC-T1",
        "service_name": "gateway",
        "owner": "t@example.com",
        "repo_url": "https://git.example.com/org/api-gateway.git",
    }
    assert api.post("/api/services", json=body).status_code == 201
    assert api.post("/api/services", json=body).status_code == 409
    assert api.get("/api/repos/org/api-gateway").status_code == 200
    assert api.get("/api/repos/org/api").status_code == 404
