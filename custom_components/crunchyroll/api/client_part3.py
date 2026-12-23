"""Extracted methods (part 3) for CrunchyrollClient."""

from __future__ import annotations

import inspect
import logging
from datetime import UTC, datetime
from typing import TYPE_CHECKING, Any

import httpx

try:
    from homeassistant.util.ssl import get_default_context
except ImportError:
    get_default_context = None  # type: ignore[assignment]
from .exceptions import (
    AuthenticationError,
    ConnectionError,
    CrunchyrollError,
    RateLimitError,
)
from .models import (
    CrunchyrollProfile,
)

_LOGGER = logging.getLogger(__name__)
PUBLIC_TOKEN = (
    "eHVuaWh2ZWRidDNtYmlzdWhldnQ6MWtJUzVkeVR2akUwX3JxYUEzWWVBaDBiVVhVbXhXMTE="
)
BASE_URL = "https://beta-api.crunchyroll.com"


class _CrunchyrollClientPart3Mixin:
    """Mixin part 3 for CrunchyrollClient."""

    if TYPE_CHECKING:
        _client: Any
        _on_token_refresh: Any
        _owns_client: Any
        access_token: Any
        account_id: Any
        device_id: Any
        device_name: Any
        device_type: Any
        email: Any
        get_profile: Any
        password: Any
        profile_id: Any
        refresh_token: Any
        token_expiry: Any

    async def close(self) -> None:
        if self._owns_client:
            await self._client.aclose()

    @property
    def is_authorized(self) -> bool:
        return bool(self.access_token and self.refresh_token)

    async def login(self) -> bool:
        payload = {
            "username": self.email,
            "password": self.password,
            "grant_type": "password",
            "scope": "offline_access",
            "device_id": self.device_id,
            "device_name": self.device_name,
            "device_type": self.device_type,
        }
        headers = {
            "Authorization": f"Basic {PUBLIC_TOKEN}",
            "Content-Type": "application/x-www-form-urlencoded",
        }
        try:
            resp = await self._client.post(
                f"{BASE_URL}/auth/v1/token",
                data=payload,
                headers=headers,
            )
        except (httpx.RequestError, httpx.HTTPError, TimeoutError) as err:
            raise ConnectionError(
                f"Failed to connect to Crunchyroll auth: {err}"
            ) from err

        if resp.status_code in (200, 201):
            data = resp.json()
            self.access_token = data.get("access_token")
            self.refresh_token = data.get("refresh_token")
            if data.get("account_id"):
                self.account_id = data.get("account_id")
            expires = data.get("expires_in", 3888000)
            self.token_expiry = datetime.now(UTC).timestamp() + expires - 60
            await self._notify_token_refresh()
            return True

        if resp.status_code in (400, 401):
            raise AuthenticationError("Invalid Crunchyroll credentials")
        if resp.status_code == 429:
            raise RateLimitError("Rate limit exceeded while authenticating.")
        raise CrunchyrollError(
            f"Authentication failed ({resp.status_code}): {resp.text}"
        )

    async def _notify_token_refresh(self) -> None:
        if self._on_token_refresh and self.access_token and self.refresh_token:
            try:
                res = self._on_token_refresh(
                    self.access_token,
                    self.refresh_token,
                    self.token_expiry or 0.0,
                )
                if inspect.isawaitable(res):
                    await res
            except Exception:  # noqa: BLE001
                _LOGGER.exception("Failed to run token refresh callback")

    async def refresh_tokens_if_needed(self) -> None:
        if not self.access_token or not self.refresh_token:
            await self.login()
            return
        now_ts = datetime.now(UTC).timestamp()
        if self.token_expiry and now_ts < self.token_expiry:
            return
        payload = {
            "refresh_token": self.refresh_token,
            "grant_type": "refresh_token",
            "scope": "offline_access",
            "device_id": self.device_id,
            "device_name": self.device_name,
            "device_type": self.device_type,
        }
        headers = {
            "Authorization": f"Basic {PUBLIC_TOKEN}",
            "Content-Type": "application/x-www-form-urlencoded",
        }
        try:
            resp = await self._client.post(
                f"{BASE_URL}/auth/v1/token",
                data=payload,
                headers=headers,
            )
        except (httpx.RequestError, httpx.HTTPError, TimeoutError) as err:
            raise ConnectionError(f"Failed to refresh token: {err}") from err

        if resp.status_code == 200:
            data = resp.json()
            self.access_token = data.get("access_token")
            self.refresh_token = data.get("refresh_token")
            expires = data.get("expires_in", 3888000)
            self.token_expiry = now_ts + expires - 60
            await self._notify_token_refresh()
            return
        _LOGGER.warning("Token refresh failed, attempting login")
        await self.login()

    async def request(
        self,
        method: str,
        endpoint: str,
        params: dict[str, Any] | None = None,
        json_data: dict[str, Any] | None = None,
        retried: bool = False,
    ) -> Any:
        await self.refresh_tokens_if_needed()
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json",
        }
        url = f"{BASE_URL}/{endpoint.lstrip('/')}"
        try:
            resp = await self._client.request(
                method,
                url,
                params=params,
                json=json_data,
                headers=headers,
            )
        except (httpx.RequestError, httpx.HTTPError, TimeoutError) as err:
            raise ConnectionError(f"Connection failed to {url}: {err}") from err

        if resp.status_code == 401 and not retried:
            self.token_expiry = 0
            await self.refresh_tokens_if_needed()
            return await self.request(method, endpoint, params, json_data, retried=True)
        if resp.status_code == 429:
            raise RateLimitError(f"Rate limited on {endpoint}")
        if resp.status_code in (200, 201, 204):
            if resp.status_code == 204 or not resp.text:
                return {}
            try:
                return resp.json()
            except Exception as err:
                raise CrunchyrollError(
                    f"Invalid JSON response from {url}: {err}"
                ) from err
        raise CrunchyrollError(
            f"API error {resp.status_code} on {endpoint}: {resp.text}"
        )

    async def get_profiles(self) -> list[CrunchyrollProfile]:
        """Fetch all profiles associated with the account."""
        try:
            data = await self.request("GET", "accounts/v1/me/multiprofile")
            profiles_raw = data.get("profiles", [])
            profiles = [CrunchyrollProfile.from_dict(p) for p in profiles_raw]
            if profiles:
                return profiles
        except CrunchyrollError:
            _LOGGER.debug(
                "Failed to fetch multiprofile, falling back to single profile"
            )

        # Fallback to single profile
        single = await self.get_profile()
        return [single]

    async def switch_profile(self, profile_id: str) -> bool:
        """Switch active profile via OAuth2 token exchange with profile_id."""
        if not self.refresh_token:
            await self.login()
        if not self.refresh_token:
            raise AuthenticationError("No refresh token available to switch profile")

        payload = {
            "grant_type": "refresh_token",
            "refresh_token": self.refresh_token,
            "scope": "offline_access",
            "profile_id": profile_id,
            "device_id": self.device_id,
            "device_name": self.device_name,
            "device_type": self.device_type,
        }
        headers = {
            "Authorization": f"Basic {PUBLIC_TOKEN}",
            "Content-Type": "application/x-www-form-urlencoded",
        }
        try:
            resp = await self._client.post(
                f"{BASE_URL}/auth/v1/token",
                data=payload,
                headers=headers,
            )
        except (httpx.RequestError, httpx.HTTPError, TimeoutError) as err:
            raise ConnectionError(f"Failed to switch profile: {err}") from err

        if resp.status_code == 200:
            data = resp.json()
            self.access_token = data.get("access_token")
            self.refresh_token = data.get("refresh_token")
            expires = data.get("expires_in", 3600)
            self.token_expiry = datetime.now(UTC).timestamp() + expires - 60
            self.profile_id = profile_id
            await self._notify_token_refresh()
            return True

        raise CrunchyrollError(
            f"Failed to switch profile to {profile_id} ({resp.status_code}): {resp.text}"
        )
