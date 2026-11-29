"""Configuration management for PaperBanana."""

from __future__ import annotations

from pathlib import Path
from typing import Any, ClassVar, Literal, Optional

import yaml
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings

OutputFormat = Literal["png", "jpeg", "webp"]
ImageQuality = Literal["low", "medium", "high", "auto"]
ExemplarRetrievalMode = Literal["external_only", "external_then_rerank"]
# Venue is an open name resolved against built-in and user style packs at
# pipeline startup (see paperbanana.guidelines.venues). Kept as an alias for
# backward compatibility with earlier Literal-based typing.
Venue = str
VectorExportMode = Literal["none", "svg", "pdf", "both"]


class VLMConfig(BaseSettings):
    """VLM provider configuration."""

    provider: str = "gemini"
    model: str = "gemini-2.5-flash"


class ImageConfig(BaseSettings):
    """Image generation provider configuration."""

    provider: str = "google_imagen"
    model: str = "gemini-3-pro-image"


class PipelineConfig(BaseSettings):
    """Pipeline execution configuration."""

    num_retrieval_examples: int = 10
    refinement_iterations: int = 3
    output_resolution: str = "2k"
    diagram_type: str = "methodology"


class ReferenceConfig(BaseSettings):
    """Reference set configuration."""

    path: str = "data/reference_sets"
    guidelines_path: str = "data/guidelines"


class OutputConfig(BaseSettings):
    """Output configuration."""

    dir: str = "outputs"
    format: str = "png"
    save_iterations: bool = True
    save_prompts: bool = True
    save_metadata: bool = True


class Settings(BaseSettings):
    """Main PaperBanana settings, loaded from env vars and config files."""

    # Provider settings
    vlm_provider: str = Field(default="gemini", alias="VLM_PROVIDER")
    vlm_model: str = Field(default="gemini-2.5-flash", alias="VLM_MODEL")
    image_provider: str = Field(default="google_imagen", alias="IMAGE_PROVIDER")
    image_model: str = Field(default="gemini-3-pro-image", alias="IMAGE_MODEL")  # was: -preview alias (shut down 2026-06-25)

    # Per-agent VLM overrides. A value is either a model name (same provider as
    # VLM_PROVIDER) or "provider:model" to run that agent on another provider,
    # e.g. VLM_MODEL_CRITIC=codex:gpt-5.5 or VLM_MODEL_PLANNER=claude_code:opus.
    # Unset slots fall back to VLM_MODEL (or the gemini tier table below).
    vlm_model_optimizer: Optional[str] = Field(default=None, alias="VLM_MODEL_OPTIMIZER")
    vlm_model_retriever: Optional[str] = Field(default=None, alias="VLM_MODEL_RETRIEVER")
    vlm_model_stylist: Optional[str] = Field(default=None, alias="VLM_MODEL_STYLIST")
    vlm_model_planner: Optional[str] = Field(default=None, alias="VLM_MODEL_PLANNER")
    vlm_model_visualizer: Optional[str] = Field(default=None, alias="VLM_MODEL_VISUALIZER")
    vlm_model_critic: Optional[str] = Field(default=None, alias="VLM_MODEL_CRITIC")

    # Pipeline settings
    num_retrieval_examples: int = 10
    refinement_iterations: int = 3
    auto_refine: bool = False
    max_iterations: int = 30
    optimize_inputs: bool = False
    output_resolution: str = Field(default="2k", alias="OUTPUT_RESOLUTION")
    image_quality: ImageQuality = Field(default="auto", alias="IMAGE_QUALITY")
    seed: Optional[int] = None
    exemplar_retrieval_enabled: bool = False
    exemplar_retrieval_endpoint: Optional[str] = None
    exemplar_retrieval_mode: ExemplarRetrievalMode = "external_then_rerank"
    exemplar_retrieval_top_k: int = 10
    exemplar_retrieval_timeout_seconds: float = 20.0
    exemplar_retrieval_max_retries: int = 2
    venue: Venue = "neurips"
    venue_dir: Optional[str] = Field(
        default=None,
        alias="PAPERBANANA_VENUE_DIR",
        description="User venue style pack directory (default: ~/.config/paperbanana/venues)",
    )
    vector_export: VectorExportMode = "none"
    num_candidates: int = Field(
        default=1,
        ge=1,
        le=8,
        description="Number of parallel Phase-2 candidate branches (1-8)",
    )

    # Reference settings
    reference_set_path: str = "data/reference_sets"
    reference_category: Optional[list[str]] = None
    guidelines_path: str = "data/guidelines"

    # Cache settings
    cache_dir: Optional[str] = Field(default=None, alias="PAPERBANANA_CACHE_DIR")

    # Cost tracking
    budget_usd: Optional[float] = Field(
        default=None, gt=0, description="Budget cap in USD; pipeline aborts if exceeded"
    )

    # Output settings
    output_dir: str = "outputs"
    output_format: OutputFormat = "png"
    save_iterations: bool = True
    save_prompts: bool = True
    export_tikz: bool = False
    export_pgfplots: bool = False

    # Prompt settings
    prompt_dir: Optional[str] = None

    # Caption generation
    generate_caption: bool = False

    # Benchmark settings
    benchmark_concurrency: int = 1

    # API Keys (loaded from environment)
    google_api_key: Optional[str] = Field(default=None, alias="GOOGLE_API_KEY")
    openrouter_api_key: Optional[str] = Field(default=None, alias="OPENROUTER_API_KEY")
    openai_api_key: Optional[str] = Field(default=None, alias="OPENAI_API_KEY")
    atlascloud_api_key: Optional[str] = Field(default=None, alias="ATLASCLOUD_API_KEY")
    anthropic_api_key: Optional[str] = Field(default=None, alias="ANTHROPIC_API_KEY")
    google_base_url: Optional[str] = Field(default=None, alias="GOOGLE_BASE_URL")
    google_vlm_model: Optional[str] = Field(default=None, alias="GOOGLE_VLM_MODEL")
    google_image_model: Optional[str] = Field(default=None, alias="GOOGLE_IMAGE_MODEL")
    openai_base_url: str = Field(default="https://api.openai.com/v1", alias="OPENAI_BASE_URL")
    openai_vlm_model: Optional[str] = Field(default=None, alias="OPENAI_VLM_MODEL")
    openai_image_model: Optional[str] = Field(default=None, alias="OPENAI_IMAGE_MODEL")
    atlascloud_base_url: str = Field(
        default="https://api.atlascloud.ai/v1",
        alias="ATLASCLOUD_BASE_URL",
    )
    atlascloud_vlm_model: Optional[str] = Field(default=None, alias="ATLASCLOUD_VLM_MODEL")
    atlascloud_image_base_url: str = Field(
        default="https://api.atlascloud.ai/api/v1",
        alias="ATLASCLOUD_IMAGE_BASE_URL",
    )
    atlascloud_image_model: Optional[str] = Field(default=None, alias="ATLASCLOUD_IMAGE_MODEL")

    ollama_base_url: str = Field(default="http://localhost:11434/v1", alias="OLLAMA_BASE_URL")
    ollama_model: Optional[str] = Field(default=None, alias="OLLAMA_MODEL")
    ollama_json_mode: bool = Field(default=False, alias="OLLAMA_JSON_MODE")
    openai_local_base_url: str = Field(
        default="http://localhost:8000/v1",
        alias="OPENAI_LOCAL_BASE_URL",
    )
    openai_local_json_mode: bool = Field(default=False, alias="OPENAI_LOCAL_JSON_MODE")

    # LiteLLM settings
    litellm_model: Optional[str] = Field(default=None, alias="LITELLM_MODEL")
    litellm_api_key: Optional[str] = Field(default=None, alias="LITELLM_API_KEY")
    litellm_api_base: Optional[str] = Field(default=None, alias="LITELLM_API_BASE")

    # AWS Bedrock settings
    aws_region: str = Field(default="us-east-1", alias="AWS_REGION")
    aws_profile: Optional[str] = Field(default=None, alias="AWS_PROFILE")
    bedrock_vlm_model: Optional[str] = Field(default=None, alias="BEDROCK_VLM_MODEL")
    bedrock_image_model: Optional[str] = Field(default=None, alias="BEDROCK_IMAGE_MODEL")

    @property
    def effective_vlm_model(self) -> str:
        """Return the VLM model for the active provider."""
        if self.vlm_provider == "gemini" and self.google_vlm_model:
            return self.google_vlm_model
        if self.vlm_provider == "openai" and self.openai_vlm_model:
            return self.openai_vlm_model
        if self.vlm_provider == "atlas" and self.atlascloud_vlm_model:
            return self.atlascloud_vlm_model
        if self.vlm_provider == "bedrock" and self.bedrock_vlm_model:
            return self.bedrock_vlm_model
        return self.vlm_model

    @property
    def effective_image_model(self) -> str:
        """Return the image model for the active provider."""
        if self.image_provider == "google_imagen" and self.google_image_model:
            return self.google_image_model
        if self.image_provider == "openai_imagen" and self.openai_image_model:
            return self.openai_image_model
        if self.image_provider == "atlas_imagen" and self.atlascloud_image_model:
            return self.atlascloud_image_model
        if self.image_provider == "bedrock_imagen" and self.bedrock_image_model:
            return self.bedrock_image_model
        return self.image_model

    # SSL
    skip_ssl_verification: bool = Field(default=False, alias="SKIP_SSL_VERIFICATION")

    _AGENT_SLOTS: ClassVar[tuple[str, ...]] = (
        "optimizer", "retriever", "stylist", "planner", "visualizer", "critic",
    )
    # Gemini-only tiering (2026-07): reasoning-heavy agents pin a stronger tier.
    # Applied only while VLM_PROVIDER=gemini and the slot has no override, so other
    # providers never receive a Gemini model name.
    _GEMINI_TIERS: ClassVar[dict[str, str]] = {
        "optimizer": "gemini-2.5-flash-lite",
        "retriever": "gemini-2.5-flash-lite",
        "stylist": "gemini-3.5-flash-lite",
        "planner": "gemini-3.6-flash",
        "visualizer": "gemini-3.6-flash",
        "critic": "gemini-3.6-flash",
    }
    # Providers that can be named in a "provider:model" per-agent override.
    VLM_PROVIDERS: ClassVar[tuple[str, ...]] = (
        "gemini", "openrouter", "openai", "atlas", "bedrock", "anthropic", "ollama",
        "openai_local", "claude_code", "codex", "litellm",
    )

    def resolved_vlm_target(self, agent: str) -> tuple[str, str]:
        """(provider, model) for one agent slot; see vlm_model_<slot> above."""
        if agent not in self._AGENT_SLOTS:
            raise ValueError(f"unknown agent {agent!r}; expected one of {self._AGENT_SLOTS}")
        override = (getattr(self, f"vlm_model_{agent}") or "").strip()
        if override:
            head, sep, tail = override.partition(":")
            if sep and head.lower() in self.VLM_PROVIDERS and tail:
                return head.lower(), tail
            return self.vlm_provider.lower(), override
        if self.vlm_provider.lower() == "gemini" and agent in self._GEMINI_TIERS:
            return "gemini", self._GEMINI_TIERS[agent]
        return self.vlm_provider.lower(), self.vlm_model

    def resolved_vlm_model(self, agent: str) -> str:
        """Return the model name to use for the given agent.

        Resolution order:
        1. The per-agent override ``vlm_model_<agent>`` if set
        2. The global ``vlm_model`` (raw user-facing knob)

        Note: this deliberately uses ``vlm_model`` rather than the
        provider-resolved ``effective_vlm_model``. Per-agent overrides are
        intended as a user-facing customization layer; provider-specific
        overrides such as ``google_vlm_model`` apply only to the legacy
        single-VLM path in :class:`ProviderRegistry.create_vlm`. If a future
        feature needs per-agent + provider-resolved fallback, change this
        method and update the pipeline injection in Task 4 together.
        """
        return self.resolved_vlm_target(agent)[1]

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
        "populate_by_name": True,
    }

    @field_validator("output_format", mode="before")
    @classmethod
    def validate_output_format(cls, v: Any) -> str:
        """Validate output_format is png, jpeg, or webp (case-insensitive)."""
        if v is None:
            return "png"
        v = str(v).lower()
        if v not in ("png", "jpeg", "webp"):
            raise ValueError(f"output_format must be png, jpeg, or webp. Got: {v}")
        return v

    @field_validator("output_resolution", mode="before")
    @classmethod
    def validate_output_resolution(cls, v: Any) -> str:
        """Validate output_resolution is 1k, 2k, or 4k."""
        if v is None:
            return "2k"
        v = str(v).lower()
        if v not in ("1k", "2k", "4k"):
            raise ValueError(f"output_resolution must be 1k, 2k, or 4k. Got: {v}")
        return v

    @field_validator("image_quality", mode="before")
    @classmethod
    def validate_image_quality(cls, v: Any) -> str:
        """Validate image_quality is low, medium, high, or auto."""
        if v is None:
            return "auto"
        v = str(v).lower()
        if v not in ("low", "medium", "high", "auto"):
            raise ValueError(f"image_quality must be low, medium, high, or auto. Got: {v}")
        return v

    @field_validator("exemplar_retrieval_top_k")
    @classmethod
    def validate_exemplar_retrieval_top_k(cls, v: int) -> int:
        """Validate exemplar_retrieval_top_k is positive."""
        if v < 1:
            raise ValueError("exemplar_retrieval_top_k must be >= 1")
        return v

    @field_validator("exemplar_retrieval_timeout_seconds")
    @classmethod
    def validate_exemplar_retrieval_timeout(cls, v: float) -> float:
        """Validate exemplar_retrieval_timeout_seconds is positive."""
        if v <= 0:
            raise ValueError("exemplar_retrieval_timeout_seconds must be > 0")
        return v

    @field_validator("exemplar_retrieval_max_retries")
    @classmethod
    def validate_exemplar_retrieval_max_retries(cls, v: int) -> int:
        """Validate exemplar_retrieval_max_retries is non-negative."""
        if v < 0:
            raise ValueError("exemplar_retrieval_max_retries must be >= 0")
        return v

    @field_validator("vector_export", mode="before")
    @classmethod
    def validate_vector_export(cls, v: Any) -> str:
        """Validate vector_export mode."""
        if v is None:
            return "none"
        if isinstance(v, bool):
            return "both" if v else "none"
        v_str = str(v).strip().lower()
        # Backward compatibility for legacy bool-like inputs from env/YAML/CLI tests.
        if v_str in ("true", "1", "yes", "on"):
            return "both"
        if v_str in ("false", "0", "no", "off"):
            return "none"
        if v_str not in ("none", "svg", "pdf", "both"):
            raise ValueError(f"vector_export must be none, svg, pdf, or both. Got: {v_str}")
        return v_str

    @field_validator("venue", mode="before")
    @classmethod
    def validate_venue(cls, v: Any) -> str:
        """Normalize the venue name (case-insensitive).

        Venue names are open: they resolve against built-in and user style
        packs when the pipeline loads guidelines. Unknown names raise
        UnknownVenueError (listing available venues) at that point.
        """
        if v is None:
            return "neurips"
        return str(v).strip().lower()

    @classmethod
    def from_yaml(cls, config_path: str | Path, **overrides: Any) -> Settings:
        """Load settings from a YAML config file with optional overrides."""
        config_path = Path(config_path)
        if config_path.exists():
            with open(config_path, encoding="utf-8") as f:
                yaml_config = yaml.safe_load(f) or {}
        else:
            yaml_config = {}

        flat = _flatten_yaml(yaml_config)
        flat.update(overrides)
        return cls(**flat)


def _flatten_yaml(config: dict, prefix: str = "") -> dict:
    """Flatten nested YAML config into flat settings keys."""
    flat = {}
    key_map = {
        "vlm.provider": "vlm_provider",
        "vlm.model": "vlm_model",
        "vlm.per_agent.optimizer": "vlm_model_optimizer",
        "vlm.per_agent.retriever": "vlm_model_retriever",
        "vlm.per_agent.stylist": "vlm_model_stylist",
        "vlm.per_agent.planner": "vlm_model_planner",
        "vlm.per_agent.visualizer": "vlm_model_visualizer",
        "vlm.per_agent.critic": "vlm_model_critic",
        "image.provider": "image_provider",
        "image.model": "image_model",
        "image.quality": "image_quality",
        "pipeline.num_retrieval_examples": "num_retrieval_examples",
        "pipeline.refinement_iterations": "refinement_iterations",
        "pipeline.auto_refine": "auto_refine",
        "pipeline.max_iterations": "max_iterations",
        "pipeline.optimize_inputs": "optimize_inputs",
        "pipeline.output_resolution": "output_resolution",
        "pipeline.seed": "seed",
        "pipeline.num_candidates": "num_candidates",
        "pipeline.exemplar_retrieval_enabled": "exemplar_retrieval_enabled",
        "pipeline.exemplar_retrieval_endpoint": "exemplar_retrieval_endpoint",
        "pipeline.exemplar_retrieval_mode": "exemplar_retrieval_mode",
        "pipeline.exemplar_retrieval_top_k": "exemplar_retrieval_top_k",
        "pipeline.exemplar_retrieval_timeout_seconds": "exemplar_retrieval_timeout_seconds",
        "pipeline.exemplar_retrieval_max_retries": "exemplar_retrieval_max_retries",
        "reference.path": "reference_set_path",
        "reference.category": "reference_category",
        "reference.guidelines_path": "guidelines_path",
        "pipeline.venue": "venue",
        "pipeline.venue_dir": "venue_dir",
        "pipeline.vector_export": "vector_export",
        "output.dir": "output_dir",
        "output.format": "output_format",
        "output.vector_export": "vector_export",
        "output.save_iterations": "save_iterations",
        "output.save_prompts": "save_prompts",
        "output.export_tikz": "export_tikz",
        "output.export_pgfplots": "export_pgfplots",
        "cost.budget": "budget_usd",
        "pipeline.prompt_dir": "prompt_dir",
        "pipeline.generate_caption": "generate_caption",
    }

    def _recurse(d: dict, prefix: str = "") -> None:
        for k, v in d.items():
            full_key = f"{prefix}.{k}" if prefix else k
            if isinstance(v, dict):
                _recurse(v, full_key)
            else:
                if full_key in key_map:
                    flat[key_map[full_key]] = v

    _recurse(config)
    return flat
