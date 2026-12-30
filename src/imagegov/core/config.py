"""Configuration for image-governance-pipeline."""

from __future__ import annotations

import os

from pydantic import BaseModel, Field


class PipelineConfig(BaseModel):
    """Runtime configuration for the image governance pipeline."""

    service_registry_url: str = Field(
        "http://localhost:8001", description="Service Registry API URL"
    )
    policy_engine_url: str = Field("http://localhost:8181", description="OPA Policy Engine URL")
    sample_mode: bool = Field(False, description="Answer locally with sample data")
    registry_url: str = Field("registry.example.com", description="Container/artifact registry URL")

    @classmethod
    def from_env(cls) -> PipelineConfig:
        return cls(
            service_registry_url=os.environ.get("IMAGEGOV_REGISTRY_URL", "http://localhost:8001"),
            policy_engine_url=os.environ.get("IMAGEGOV_POLICY_URL", "http://localhost:8181"),
            sample_mode=os.environ.get("IMAGEGOV_SAMPLE", "") == "1",
            registry_url=os.environ.get("IMAGEGOV_ARTIFACT_REGISTRY", "registry.example.com"),
        )
