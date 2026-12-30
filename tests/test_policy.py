"""Policy client. No decision is a denial."""

from __future__ import annotations

import httpx
import pytest

from imagegov.core.config import PipelineConfig
from imagegov.policy.client import PolicyEngineClient, PolicyEngineError

SAMPLE = PolicyEngineClient(PipelineConfig(sample_mode=True))


def live(handler) -> PolicyEngineClient:
    return PolicyEngineClient(PipelineConfig(), transport=httpx.MockTransport(handler))


def answer(body: object, code: int = 200):
    return lambda request: httpx.Response(code, json=body)


def test_opa_decision_is_read_from_the_package_document() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/v1/data/deployment"
        return httpx.Response(200, json={"result": {"allow": False, "deny": ["b", "a"]}})

    assert live(handler).check_deployment("S", "i", "production") == (False, ["a", "b"])


@pytest.mark.parametrize("body", [{}, {"result": True}, {"result": {"deny": []}}])
def test_missing_or_malformed_decision_raises(body: object) -> None:
    with pytest.raises(PolicyEngineError):
        live(answer(body)).check_deployment("S", "i", "production")


def test_unreachable_engine_raises() -> None:
    with pytest.raises(PolicyEngineError):
        live(answer({}, 500)).check_image_build("S", "FROM x")


@pytest.mark.parametrize(
    ("dockerfile", "allowed"),
    [
        ("FROM golden-ubuntu-22.04:v2.1\n", True),
        ("FROM --platform=linux/amd64 r.example.com:5000/golden-rhel-9:v1 AS b\nFROM b\n", True),
        ("FROM golden-rhel-9:latest\n", False),
        ("FROM golden-rhel-9\n", False),
        ("FROM ubuntu:22.04\n# golden-ubuntu-22.04\n", False),
        ("FROM node\nFROM golden-rhel-9:v2 AS node\n", False),
    ],
)
def test_sample_build_rules(dockerfile: str, allowed: bool) -> None:
    assert SAMPLE.check_image_build("S", dockerfile)[0] is allowed


@pytest.mark.parametrize(
    ("critical", "high", "secrets", "allowed"),
    [(0, 5, False, True), (1, 0, False, False), (0, 6, False, False), (0, 0, True, False)],
)
def test_sample_scan_rules(critical: int, high: int, secrets: bool, allowed: bool) -> None:
    assert SAMPLE.check_scan_results("i", critical, high, secrets)[0] is allowed


def test_sample_mode_never_allows_a_deployment() -> None:
    assert SAMPLE.check_deployment("S", "i", "production")[0] is False
