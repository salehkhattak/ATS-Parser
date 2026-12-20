import hashlib
import json
import math
import re
from typing import Any

from app.core.config import get_settings
from app.core.logging import logger


class AIProviderGateway:
    """Unified, privacy-conscious AI Gateway supporting OpenAI, Google Gemini, and Groq."""

    def __init__(self) -> None:
        self.settings = get_settings()

    def active_provider(self) -> str:
        mode = self.settings.ai_provider
        if mode == "heuristic":
            return "heuristic"
        if mode == "openai" and self.settings.openai_api_key:
            return "openai"
        if mode == "gemini" and self.settings.gemini_api_key:
            return "gemini"
        if mode == "groq" and self.settings.groq_api_key:
            return "groq"
        if mode == "auto":
            if self.settings.openai_api_key:
                return "openai"
            if self.settings.gemini_api_key:
                return "gemini"
            if self.settings.groq_api_key:
                return "groq"
        return "heuristic"

    def generate_structured_json(
        self,
        *,
        system_prompt: str,
        user_prompt: str,
    ) -> tuple[dict[str, Any] | None, str]:
        provider = self.active_provider()
        if provider == "heuristic":
            return None, "heuristic"

        try:
            if provider == "openai":
                return self._call_openai_json(system_prompt, user_prompt), "openai"
            if provider == "gemini":
                return self._call_gemini_json(system_prompt, user_prompt), "gemini"
            if provider == "groq":
                return self._call_groq_json(system_prompt, user_prompt), "groq"
        except Exception as exc:
            logger.warning(
                "LLM structured extraction fallback triggered provider=%s error=%s",
                provider,
                type(exc).__name__,
            )
        return None, "heuristic"

    def generate_embedding(self, text: str, dim: int = 1536) -> list[float]:
        cleaned = " ".join(text.split())[:12000]
        if not cleaned:
            return [0.0] * dim

        provider = self.active_provider()
        try:
            if provider == "openai" and self.settings.openai_api_key:
                from openai import OpenAI

                client = OpenAI(api_key=self.settings.openai_api_key)
                resp = client.embeddings.create(
                    model=self.settings.openai_embedding_model,
                    input=cleaned,
                    dimensions=dim,
                )
                return list(resp.data[0].embedding)

            if provider == "gemini" and self.settings.gemini_api_key:
                client = self._build_gemini_client()
                resp = client.models.embed_content(
                    model=self.settings.gemini_embedding_model,
                    contents=cleaned,
                )
                values = list(resp.embeddings[0].values)
                return self._resize_and_normalize(values, dim)
        except Exception as exc:
            logger.warning(
                "Embedding API fallback triggered provider=%s error=%s",
                provider,
                type(exc).__name__,
            )

        return self._deterministic_hashed_embedding(cleaned, dim)

    def _call_openai_json(self, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        from openai import OpenAI

        client = OpenAI(api_key=self.settings.openai_api_key)
        response = client.chat.completions.create(
            model=self.settings.openai_model,
            temperature=0,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        content = response.choices[0].message.content or "{}"
        return self._parse_json_object(content)

    def _build_gemini_client(self) -> Any:
        from google import genai

        key = (self.settings.gemini_api_key or "").strip()
        return genai.Client(api_key=key)

    def _call_gemini_json(self, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        from google.genai import types

        client = self._build_gemini_client()
        response = client.models.generate_content(
            model=self.settings.gemini_model,
            contents=user_prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.0,
                response_mime_type="application/json",
            ),
        )
        return self._parse_json_object(response.text or "{}")

    def _call_groq_json(self, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        from groq import Groq

        client = Groq(api_key=self.settings.groq_api_key)
        response = client.chat.completions.create(
            model=self.settings.groq_model,
            temperature=0,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        content = response.choices[0].message.content or "{}"
        return self._parse_json_object(content)

    @staticmethod
    def _parse_json_object(raw_content: str) -> dict[str, Any]:
        cleaned = raw_content.strip()
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
            cleaned = re.sub(r"\s*```$", "", cleaned)
        parsed = json.loads(cleaned)
        if not isinstance(parsed, dict):
            raise ValueError("Expected top-level JSON object from LLM.")
        return parsed

    @staticmethod
    def _resize_and_normalize(vec: list[float], dim: int) -> list[float]:
        if len(vec) >= dim:
            sliced = vec[:dim]
        else:
            sliced = vec + [0.0] * (dim - len(vec))
        norm = math.sqrt(sum(v * v for v in sliced)) or 1.0
        return [round(v / norm, 6) for v in sliced]

    @staticmethod
    def _deterministic_hashed_embedding(text: str, dim: int) -> list[float]:
        """Feature-hashing L2-normalized vector fallback for offline & CI semantic similarity."""
        vec = [0.0] * dim
        tokens = re.findall(r"[a-z0-9+#.]{2,}", text.lower())
        for idx, token in enumerate(tokens):
            grams = [token]
            if idx + 1 < len(tokens):
                grams.append(f"{token}_{tokens[idx + 1]}")
            for gram in grams:
                digest = hashlib.blake2b(gram.encode("utf-8"), digest_size=8).digest()
                bucket = int.from_bytes(digest[:4], "little") % dim
                sign = 1.0 if (digest[4] & 1) == 0 else -1.0
                vec[bucket] += sign
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [round(v / norm, 6) for v in vec]


ai_gateway = AIProviderGateway()
