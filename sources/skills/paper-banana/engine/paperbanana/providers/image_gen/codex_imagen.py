"""Codex CLI image generation provider.

Asks ``codex exec`` to draw the figure with Codex's built-in image generation
tool, so a ChatGPT plan can render diagrams without an OpenAI API key. Codex
saves generated images under ``$CODEX_HOME/generated_images/<thread>/``; the
run is asked to reply with the saved path, and the newest image of that thread
is used as a fallback.
"""

from __future__ import annotations

import asyncio
import json
import os
import shutil
import tempfile
from pathlib import Path
from typing import Optional

import structlog
from PIL import Image
from tenacity import retry, stop_after_attempt, wait_exponential

from paperbanana.providers.base import ImageGenProvider

logger = structlog.get_logger()

_LEAN_CONFIG = ["-c", "mcp_servers={}", "-c", "web_search=\"disabled\""]
_IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}


class CodexImageGen(ImageGenProvider):
    """Image generation through ``codex exec`` and its image generation tool."""

    def __init__(self, model: Optional[str] = None, timeout: float = 900.0):
        self._model = model  # the chat model driving the run; the image model is Codex's own
        self._timeout = timeout

    @property
    def name(self) -> str:
        return "codex_imagen"

    @property
    def model_name(self) -> str:
        return f"codex image_generation ({self._model or 'default'})"

    @property
    def supported_ratios(self) -> list[str]:
        return ["1:1", "3:2", "2:3", "4:3", "3:4", "16:9", "9:16"]

    def is_available(self) -> bool:
        return shutil.which("codex") is not None

    @staticmethod
    def _images_dir() -> Path:
        return Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "generated_images"

    @retry(stop=stop_after_attempt(2), wait=wait_exponential(min=5, max=30), reraise=True)
    async def generate(
        self,
        prompt: str,
        negative_prompt: Optional[str] = None,
        width: int = 1024,
        height: int = 1024,
        seed: Optional[int] = None,
        aspect_ratio: Optional[str] = None,
        quality: Optional[str] = None,
    ) -> Image.Image:
        shape = aspect_ratio or f"{width}x{height} pixels"
        task = (
            "Use your image generation tool to create exactly one image from the brief below. "
            "Do not write code, do not draw it with a script, and do not edit any files.\n"
            f"Aspect ratio / size: {shape}.\n"
        )
        if quality:
            task += f"Rendering quality: {quality}.\n"
        if negative_prompt:
            task += f"Avoid: {negative_prompt}\n"
        task += (
            "\nWhen the image is saved, reply with only its absolute file path.\n\n"
            f"<brief>\n{prompt}\n</brief>"
        )

        started = asyncio.get_running_loop().time()
        with tempfile.TemporaryDirectory(prefix="pb_codex_img_") as work:
            cmd = ["codex", "exec", "--ephemeral", "--skip-git-repo-check", "-s", "workspace-write",
                   *_LEAN_CONFIG, "--json"]
            if self._model:
                cmd += ["-m", self._model]
            cmd.append("-")
            logger.info("Codex image generation call", prompt_length=len(prompt), aspect=shape)
            proc = await asyncio.create_subprocess_exec(
                *cmd, cwd=work,
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            try:
                stdout, stderr = await asyncio.wait_for(
                    proc.communicate(task.encode()), timeout=self._timeout)
            except asyncio.TimeoutError:
                proc.kill()
                raise RuntimeError(f"codex image generation timed out after {self._timeout:.0f}s")
            if proc.returncode != 0:
                msg = (stderr.decode().strip() or stdout.decode().strip())[-500:]
                raise RuntimeError(f"codex exec exited with code {proc.returncode}: {msg}")

        path = self._find_image(stdout.decode(errors="replace"), started)
        if path is None:
            raise RuntimeError("codex did not produce an image file")
        img = Image.open(path)
        img.load()
        return img

    def _find_image(self, events: str, started: float) -> Optional[Path]:
        thread_id, answer = None, ""
        for line in events.splitlines():
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            if ev.get("type") == "thread.started":
                thread_id = ev.get("thread_id")
            item = ev.get("item") or {}
            if ev.get("type") == "item.completed" and item.get("type") == "agent_message":
                answer = (item.get("text") or "").strip()
        claimed = Path(answer.strip("`\"' ")) if answer else None
        if claimed and claimed.suffix.lower() in _IMAGE_SUFFIXES and claimed.is_file():
            return claimed
        root = self._images_dir()
        folders = [root / thread_id] if thread_id and (root / thread_id).is_dir() else []
        candidates = [p for d in folders for p in d.iterdir() if p.suffix.lower() in _IMAGE_SUFFIXES]
        return max(candidates, key=lambda p: p.stat().st_mtime) if candidates else None
