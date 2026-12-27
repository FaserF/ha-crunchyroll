"""Extracted methods (part 2) for CrunchyrollClient."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

import jwt

try:
    from homeassistant.util.ssl import get_default_context
except ImportError:
    get_default_context = None  # type: ignore[assignment]
from .exceptions import (
    CrunchyrollError,
)
from .models import (
    Category,
    CrunchyrollItem,
    CrunchyrollProfile,
    CrunchyrollSubscription,
    CustomList,
)

_LOGGER = logging.getLogger(__name__)
PUBLIC_TOKEN = (
    "eHVuaWh2ZWRidDNtYmlzdWhldnQ6MWtJUzVkeVR2akUwX3JxYUEzWWVBaDBiVVhVbXhXMTE="
)
BASE_URL = "https://beta-api.crunchyroll.com"


class _CrunchyrollClientPart2Mixin:
    """Mixin part 2 for CrunchyrollClient."""

    if TYPE_CHECKING:
        access_token: Any
        account_id: Any
        external_id: Any
        locale: Any
        profile_id: Any
        request: Any

    async def get_profile(self) -> CrunchyrollProfile:
        me_data: dict[str, Any] = {}
        try:
            me_data = await self.request("GET", "accounts/v1/me")
            if me_data:
                self.account_id = me_data.get("account_id", self.account_id or "")
                self.external_id = str(
                    me_data.get("external_id", self.external_id or "")
                )
        except CrunchyrollError as exc:
            _LOGGER.debug("Optional Crunchyroll /me lookup skipped: %s", exc)

        try:
            data = await self.request("GET", "accounts/v1/me/profile")
        except CrunchyrollError:
            data = me_data or await self.request("GET", "auth/v1/me")
        self.account_id = data.get("account_id", self.account_id or "")

        # Merge account-level fields (like email_verified and external_id) from /accounts/v1/me
        if me_data:
            if "email_verified" in me_data:
                data["email_verified"] = me_data["email_verified"]
            if "external_id" in me_data:
                data["external_id"] = me_data["external_id"]

        # If a specific profile_id is configured and differs from primary, try to fetch it from multiprofile
        if self.profile_id and self.profile_id != data.get("profile_id"):
            try:
                prof_data = await self.request(
                    "GET", f"accounts/v1/me/multiprofile/{self.profile_id}"
                )
                if prof_data:
                    if me_data:
                        prof_data["email_verified"] = me_data.get(
                            "email_verified", False
                        )
                        prof_data["external_id"] = me_data.get("external_id", "")
                    return CrunchyrollProfile.from_dict(prof_data, self.account_id)
            except CrunchyrollError:
                _LOGGER.warning(
                    "Failed to fetch profile %s, falling back to primary",
                    self.profile_id,
                )

        return CrunchyrollProfile.from_dict(data, self.account_id)

    async def get_subscription(self) -> CrunchyrollSubscription:
        if not self.account_id:
            await self.get_profile()

        # Extract benefits claim from access token JWT if present
        token_benefits: list[str] = []
        if self.access_token:
            try:
                claims = jwt.decode(
                    self.access_token, options={"verify_signature": False}
                )
                token_benefits = claims.get("benefits", [])
            except Exception:  # noqa: BLE001
                token_benefits = []

        sub_data: dict[str, Any] = {}
        # Try external_id first (used by iTunes/App Store/Google Play/web subs) then account_id
        ids_to_try = [id_ for id_ in (self.external_id, self.account_id) if id_]
        for sub_id in ids_to_try:
            try:
                data = await self.request(
                    "GET", f"subs/v1/subscriptions/{sub_id}/products"
                )
                if data and (data.get("items") or isinstance(data, list)):
                    sub_data = data
                    break
            except CrunchyrollError:
                continue

        return CrunchyrollSubscription.from_dict(sub_data, benefits=token_benefits)

    async def get_watchlist(self, limit: int = 50) -> list[CrunchyrollItem]:
        if not self.account_id:
            await self.get_profile()
        data = await self.request(
            "GET",
            f"content/v2/discover/{self.account_id}/watchlist",
            params={"locale": self.locale, "n": limit},
        )
        items = data.get("data", [])
        return [CrunchyrollItem.from_panel_dict(it) for it in items]

    async def get_watch_history_with_total(
        self, limit: int = 20, page: int = 1
    ) -> tuple[list[CrunchyrollItem], int]:
        if not self.account_id:
            await self.get_profile()
        # Crunchyroll's watch-history v2 API validation:
        # Some accounts/locales only accept page as string or reject page > 1, or expect page_size <= 100
        params: dict[str, Any] = {
            "page_size": min(limit, 500),
            "locale": self.locale,
        }
        if page > 1:
            params["page"] = page

        try:
            data = await self.request(
                "GET",
                f"content/v2/{self.account_id}/watch-history",
                params=params,
            )
        except CrunchyrollError as err:
            # If Crunchyroll returns format validation error for page, and we are on page 1, retry without page param
            if (
                "format_validation_error" in str(err) or "invalid_value" in str(err)
            ) and page == 1:
                _LOGGER.debug(
                    "Watch history rejected page parameter on page 1, falling back: %s",
                    err,
                )
                try:
                    data = await self.request(
                        "GET",
                        f"content/v2/{self.account_id}/watch-history",
                        params={"page_size": min(limit, 500), "locale": self.locale},
                    )
                except CrunchyrollError as fallback_err:
                    _LOGGER.warning(
                        "Failed to fetch watch history after fallback: %s",
                        fallback_err,
                    )
                    return [], 0
            else:
                _LOGGER.debug("End of watch history reached or page rejected: %s", err)
                return [], 0

        items = data.get("data", [])
        total = int(data.get("total", len(items)))
        return [CrunchyrollItem.from_panel_dict(it) for it in items], total

    async def get_watch_history(
        self, limit: int = 20, page: int = 1
    ) -> list[CrunchyrollItem]:
        items, _ = await self.get_watch_history_with_total(limit=limit, page=page)
        return items

    async def get_continue_watching(self, limit: int = 100) -> list[CrunchyrollItem]:
        """Fetch native continue watching list."""
        if not self.account_id:
            await self.get_profile()
        data = await self.request(
            "GET",
            f"content/v2/discover/{self.account_id}/history",
            params={"locale": self.locale, "n": limit},
        )
        items = data.get("data", [])
        return [CrunchyrollItem.from_panel_dict(it) for it in items]

    async def get_recommendations(self, limit: int = 20) -> list[CrunchyrollItem]:
        if not self.account_id:
            await self.get_profile()
        data = await self.request(
            "GET",
            f"content/v2/discover/{self.account_id}/recommendations",
            params={"n": limit, "locale": self.locale},
        )
        items = data.get("data", [])
        return [CrunchyrollItem.from_panel_dict(it) for it in items]

    async def search(self, query: str, limit: int = 10) -> list[CrunchyrollItem]:
        data = await self.request(
            "GET",
            "content/v2/discover/search",
            params={"q": query, "n": limit, "locale": self.locale},
        )
        results: list[CrunchyrollItem] = []
        data_blocks = data.get("data", [])
        for block in data_blocks:
            for it in block.get("items", []):
                results.append(CrunchyrollItem.from_panel_dict(it))
        return results

    async def add_to_watchlist(self, content_id: str) -> bool:
        """Add a series or movie to user watchlist."""
        if not self.account_id:
            await self.get_profile()
        await self.request(
            "POST",
            f"content/v2/{self.account_id}/watchlist",
            json_data={"content_id": content_id},
        )
        return True

    async def remove_from_watchlist(self, content_id: str) -> bool:
        """Remove a series or movie from user watchlist."""
        if not self.account_id:
            await self.get_profile()
        await self.request(
            "DELETE",
            f"content/v2/{self.account_id}/watchlist/{content_id}",
        )
        return True

    async def get_new_animes(self, limit: int = 15) -> list[CrunchyrollItem]:
        """Fetch newly added anime releases."""
        try:
            data = await self.request(
                "GET",
                "content/v2/discover/browse",
                params={"sort_by": "newly_added", "n": limit, "locale": self.locale},
            )
            items = data.get("data", [])
            return [CrunchyrollItem.from_panel_dict(it) for it in items]
        except CrunchyrollError as err:
            _LOGGER.warning("Failed to fetch new anime releases: %s", err)
            return []

    async def get_popular_animes(self, limit: int = 25) -> list[CrunchyrollItem]:
        """Fetch popular / trending anime."""
        try:
            data = await self.request(
                "GET",
                "content/v2/discover/browse",
                params={"sort_by": "popularity", "n": limit, "locale": self.locale},
            )
            items = data.get("data", [])
            return [CrunchyrollItem.from_panel_dict(it) for it in items]
        except CrunchyrollError as err:
            _LOGGER.warning("Failed to fetch popular anime: %s", err)
            return []

    async def get_custom_lists(self) -> list[CustomList]:
        """Fetch user custom lists / crunchylists."""
        if not self.account_id:
            await self.get_profile()
        try:
            data = await self.request(
                "GET", f"content/v2/{self.account_id}/custom-lists"
            )
            items = data.get("data", [])
            return [
                CustomList(
                    list_id=it.get("list_id", ""),
                    title=it.get("title", ""),
                    total=it.get("total", 0),
                    is_public=it.get("is_public", False),
                    modified_at=it.get("modified_at", ""),
                )
                for it in items
            ]
        except CrunchyrollError as err:
            _LOGGER.warning("Failed to fetch custom lists: %s", err)
            return []

    async def get_custom_list_items(self, list_id: str) -> list[CrunchyrollItem]:
        """Fetch items in a specific custom list."""
        if not self.account_id:
            await self.get_profile()
        try:
            data = await self.request(
                "GET", f"content/v2/{self.account_id}/custom-lists/{list_id}"
            )
            items = data.get("data", [])
            return [CrunchyrollItem.from_panel_dict(it) for it in items]
        except CrunchyrollError as err:
            _LOGGER.warning(
                "Failed to fetch custom list items for %s: %s", list_id, err
            )
            return []

    async def create_custom_list(self, title: str) -> dict[str, str]:
        """Create a new Crunchylist with the given title. Returns {list_id, title}."""
        if not self.account_id:
            await self.get_profile()
        try:
            data = await self.request(
                "POST",
                f"content/v2/{self.account_id}/custom-lists",
                json_data={"title": title},
            )
            item = (data.get("data") or [{}])[0]
            return {
                "list_id": item.get("list_id", ""),
                "title": item.get("title", title),
            }
        except CrunchyrollError as err:
            raise CrunchyrollError(f"Failed to create custom list '{title}'") from err

    async def add_to_custom_list(self, list_id: str, content_id: str) -> bool:
        """Add a series/movie to a Crunchylist."""
        if not self.account_id:
            await self.get_profile()
        try:
            await self.request(
                "POST",
                f"content/v2/{self.account_id}/custom-lists/{list_id}",
                json_data={"content_id": content_id},
            )
            return True
        except CrunchyrollError as err:
            _LOGGER.warning("Failed to add %s to list %s: %s", content_id, list_id, err)
            return False

    async def remove_from_custom_list(self, list_id: str, content_id: str) -> bool:
        """Remove a series/movie from a Crunchylist."""
        if not self.account_id:
            await self.get_profile()
        try:
            await self.request(
                "DELETE",
                f"content/v2/{self.account_id}/custom-lists/{list_id}/{content_id}",
            )
            return True
        except CrunchyrollError as err:
            _LOGGER.warning(
                "Failed to remove %s from list %s: %s", content_id, list_id, err
            )
            return False

    async def get_categories(self) -> list[Category]:
        """Fetch anime categories / genres."""
        try:
            data = await self.request("GET", "content/v2/discover/categories")
            items = data.get("data", [])
            return [
                Category(
                    id=it.get("id", ""),
                    localization=it.get("localization", {}).get("title", ""),
                )
                for it in items
            ]
        except CrunchyrollError as err:
            _LOGGER.warning("Failed to fetch categories: %s", err)
            return []

    async def get_category_items(
        self, category_id: str, limit: int = 25
    ) -> list[CrunchyrollItem]:
        """Fetch anime belonging to a specific category."""
        try:
            data = await self.request(
                "GET",
                "content/v2/discover/browse",
                params={"categories": category_id, "n": limit, "locale": self.locale},
            )
            items = data.get("data", [])
            return [CrunchyrollItem.from_panel_dict(it) for it in items]
        except CrunchyrollError as err:
            _LOGGER.warning(
                "Failed to fetch items for category %s: %s", category_id, err
            )
            return []

    async def get_similar(
        self, series_id: str, limit: int = 10
    ) -> list[CrunchyrollItem]:
        """Fetch similar series for a given anime."""
        if not self.account_id:
            await self.get_profile()
        try:
            data = await self.request(
                "GET",
                f"content/v2/discover/{self.account_id}/similar_to/{series_id}",
                params={"n": limit, "locale": self.locale},
            )
            items = data.get("data", [])
            return [CrunchyrollItem.from_panel_dict(it) for it in items]
        except CrunchyrollError as err:
            _LOGGER.warning("Failed to fetch similar anime for %s: %s", series_id, err)
            return []
