"""Codex CLI VLM provider.

Uses the locally installed ``codex`` CLI (``codex exec``) as the VLM backend,
so a ChatGPT plan can drive the text agents without an OpenAI API key.
Images are attached with ``codex exec -i``.

Each call is a fresh, ephemeral, read-only run: no session is resumed and the
agent cannot write files. ``temperature`` and ``max_tokens`` have no CLI flags
and are ignored, as in the Claude Code provider.
"""

from __future__ import annotations

import asyncio
import os
import shutil
import tempfile
from pathlib import Path
from typing import Optional

import structlog
from PIL import Image
from tenacity import retry, stop_after_attempt, wait_exponential

from paperbanana.providers.base import VLMProvider

logger = structlog.get_logger()

# Run codex as a plain model call: no MCP servers, no plugins, no web search.
_LEAN_CONFIG = ["-c", "mcp_servers={}", "-c", "web_search=\"disabled\""]


class CodexVLM(VLMProvider):
    """VLM provider that shells out to ``codex exec``."""

    def __init__(self, model: Optional[str] = None, timeout: float = 600.0):
        # model None / "default" -> whatever the user's Codex config picks.
        self._model = None if model in (None, "", "default") else model
        self._timeout = timeout

    @property
    def name(self) -> str:
        return "codex"

    @property
    def model_name(self) -> str:
        return f"codex ({self._model or 'default'})"

    def is_available(self) -> bool:
        return shutil.which("codex") is not None

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=30), reraise=True)
    async def generate(
        self,
        prompt: str,
        images: Optional[list[Image.Image]] = None,
        system_prompt: Optional[str] = None,
        temperature: float = 1.0,
        max_tokens: int = 4096,
        response_format: Optional[str] = None,
    ) -> str:
        full_prompt = ""
        if system_prompt:
            full_prompt += f"<instructions>\n{system_prompt}\n</instructions>\n\n"
        if response_format == "json":
            full_prompt += "[Output format: respond with valid JSON only, no markdown fences]\n\n"
        full_prompt += prompt
        full_prompt += "\n\nAnswer directly. Do not run commands or edit files."

        with tempfile.TemporaryDirectory(prefix="pb_codex_") as work:
            work_dir = Path(work)
            out_file = work_dir / "last_message.txt"
            cmd = ["codex", "exec", "--ephemeral", "--skip-git-repo-check", "-s", "read-only",
                   *_LEAN_CONFIG, "-o", str(out_file)]
            if self._model:
                cmd += ["-m", self._model]
            for i, img in enumerate(images or []):
                path = work_dir / f"image_{i + 1}.png"
                img.save(path, format="PNG")
                cmd += ["-i", str(path)]
            cmd.append("-")  # prompt from stdin

            logger.info("Codex CLI call", model=self._model or "default",
                        prompt_length=len(full_prompt), num_images=len(images or []))
            proc = await asyncio.create_subprocess_exec(
                *cmd, cwd=str(work_dir),
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            try:
                stdout, stderr = await asyncio.wait_for(
                    proc.communicate(full_prompt.encode()), timeout=self._timeout)
            except asyncio.TimeoutError:
                proc.kill()
                raise RuntimeError(f"codex exec timed out after {self._timeout:.0f}s")
            if proc.returncode != 0:
                msg = (stderr.decode().strip() or stdout.decode().strip())[-500:]
                raise RuntimeError(f"codex exec exited with code {proc.returncode}: {msg}")
            text = out_file.read_text(encoding="utf-8").strip() if out_file.exists() else ""
            if not text:
                raise RuntimeError("codex exec returned an empty answer")
            return text
