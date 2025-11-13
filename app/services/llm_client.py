from __future__ import annotations

import logging
from functools import lru_cache
from typing import Any, Dict, Iterable, Optional

import httpx

from ..config import settings


logger = logging.getLogger(__name__)


class DashScopeError(RuntimeError):
    """Raised when the DashScope API reports an error."""


class DashScopeClient:
    """Thin wrapper around the DashScope chat completion endpoint."""

    def __init__(
        self,
        api_key: Optional[str],
        *,
        model: str,
        api_base: str,
        timeout: int,
    ) -> None:
        if not api_base.endswith("/"):
            api_base = f"{api_base}/"
        self.endpoint = f"{api_base}services/aigc/v1/chat/completions"
        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        logger.debug(
            "DashScopeClient initialized: endpoint=%s, model=%s, api_key_present=%s",
            self.endpoint,
            self.model,
            bool(self.api_key),
        )

    async def generate_chat_completion(
        self,
        messages: Iterable[Dict[str, Any]],
        *,
        temperature: float = 0.2,
        max_tokens: Optional[int] = None,
    ) -> str:
        if not self.api_key:
            logger.error(
                "DashScope API key is missing when generating completion. "
                "Environment variable DASHSCOPE_API_KEY currently=%r",
                settings.dashscope_api_key,
            )
            raise DashScopeError(
                "DashScope API key is missing. "
                "Set the DASHSCOPE_API_KEY environment variable."
            )

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload: Dict[str, Any] = {
            "model": self.model,
            "messages": list(messages),
            "temperature": temperature,
        }
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens

        logger.debug(
            "Dispatching DashScope request with %d messages (temperature=%s, max_tokens=%s)",
            len(payload["messages"]),
            temperature,
            max_tokens,
        )

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(self.endpoint, headers=headers, json=payload)

        if response.status_code >= 300:
            try:
                error_message = response.json().get("message", response.text)
            except ValueError:
                error_message = response.text
            logger.warning(
                "DashScope request failed (status=%s): %s", response.status_code, error_message
            )
            raise DashScopeError(
                f"DashScope request failed ({response.status_code}): {error_message}"
            )

        try:
            data = response.json()
            logger.debug("DashScope response received successfully.")
            return data["choices"][0]["message"]["content"]
        except (ValueError, KeyError, IndexError) as exc:
            logger.exception("Unexpected DashScope response structure: %s", response.text)
            raise DashScopeError(
                f"Unexpected DashScope response structure: {response.text}"
            ) from exc


def get_dashscope_client() -> DashScopeClient:
    logger.debug(
        "Creating DashScopeClient via get_dashscope_client(); api_key_present=%s",
        bool(settings.dashscope_api_key),
    )
    return DashScopeClient(
        api_key=settings.dashscope_api_key,
        model=settings.dashscope_model,
        api_base=settings.dashscope_api_base,
        timeout=settings.request_timeout,
    )

