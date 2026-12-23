from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any
from uuid import uuid4

import httpx

try:
    from homeassistant.util.ssl import get_default_context
except ImportError:
    get_default_context = None  # type: ignore[assignment]


_LOGGER = logging.getLogger(__name__)

# Active Crunchyroll client basic authentication token
PUBLIC_TOKEN = (
    "eHVuaWh2ZWRidDNtYmlzdWhldnQ6MWtJUzVkeVR2akUwX3JxYUEzWWVBaDBiVVhVbXhXMTE="
)
BASE_URL = "https://beta-api.crunchyroll.com"


from .client_part1 import _CrunchyrollClientPart1Mixin  # noqa: E402
from .client_part2 import _CrunchyrollClientPart2Mixin  # noqa: E402
from .client_part3 import _CrunchyrollClientPart3Mixin  # noqa: E402


class CrunchyrollClient(
    _CrunchyrollClientPart1Mixin,
    _CrunchyrollClientPart2Mixin,
    _CrunchyrollClientPart3Mixin,
):
    """Async API Client for Crunchyroll using native REST OAuth2 endpoints."""

    def __init__(
        self,
        email: str,
        password: str,
        locale: str = "en-US",
        preferred_audio_language: str = "ja-JP",
        device_id: str | None = None,
        device_name: str = "HomeAssistant",
        device_type: str = "Home Assistant Integration",
        access_token: str | None = None,
        refresh_token: str | None = None,
        token_expiry: float | None = None,
        account_id: str | None = None,
        profile_id: str | None = None,
        external_id: str | None = None,
        http_client: httpx.AsyncClient | None = None,
        on_token_refresh: Callable[[str, str, float], Any] | None = None,
    ) -> None:
        self.email = email
        self.password = password
        self.locale = locale
        self.preferred_audio_language = preferred_audio_language
        self.device_id = device_id or str(uuid4())
        self.device_name = device_name
        self.device_type = device_type

        self.access_token = access_token
        self.refresh_token = refresh_token
        self.token_expiry = token_expiry
        self.account_id = account_id
        self.profile_id = profile_id
        self.external_id = external_id
        self._on_token_refresh = on_token_refresh

        if http_client is not None:
            self._client = http_client
            self._owns_client = False
        else:
            client_kwargs: dict[str, Any] = {"timeout": 20.0}
            if get_default_context is not None:
                client_kwargs["verify"] = get_default_context()
            self._client = httpx.AsyncClient(**client_kwargs)
            self._owns_client = True
