"""Extracted sensor classes (extra) for sensor."""

from __future__ import annotations

from typing import Any

from homeassistant.config_entries import ConfigEntry

from .const import (
    ATTR_CUSTOM_LISTS,
    ATTR_MOVIES,
    ATTR_NEW_EPISODES,
    ATTR_NEW_EPISODES_FOR_WATCHED,
    ATTR_SIMULCASTS,
)
from .coordinator import CrunchyrollDataUpdateCoordinator
from .sensor import (
    _BaseCrunchyrollSensor,
)


class CrunchyrollCustomListsSensor(_BaseCrunchyrollSensor):
    """Sensor displaying user custom anime lists / crunchylists."""

    _attr_entity_registry_enabled_default = False

    def __init__(
        self,
        coordinator: CrunchyrollDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        super().__init__(
            coordinator,
            entry,
            unique_suffix="custom_lists",
            translation_key="custom_lists",
            icon="mdi:playlist-star",
        )

    @property
    def native_value(self) -> int:
        """Return the count of user custom lists."""
        if not self.coordinator.data:
            return 0
        return len(self.coordinator.data.custom_lists)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return list of custom lists with metadata."""
        if not self.coordinator.data:
            return {}
        items = [cl.to_dict() for cl in self.coordinator.data.custom_lists]
        return {
            "count": len(items),
            ATTR_CUSTOM_LISTS: items,
        }


class CrunchyrollSimulcastsSensor(_BaseCrunchyrollSensor):
    """Sensor displaying seasonal simulcast anime."""

    def __init__(
        self,
        coordinator: CrunchyrollDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        super().__init__(
            coordinator,
            entry,
            unique_suffix="simulcasts",
            translation_key="simulcasts",
            icon="mdi:television-guide",
        )

    @property
    def native_value(self) -> int:
        """Return the count of simulcasts."""
        if not self.coordinator.data:
            return 0
        return len(self.coordinator.data.simulcasts)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return list of simulcast animes (up to 10)."""
        if not self.coordinator.data:
            return {}
        items = [item.to_dict() for item in self.coordinator.data.simulcasts[:10]]
        latest = items[0] if items else {}
        return {
            "count": len(self.coordinator.data.simulcasts),
            "latest_simulcast_title": latest.get("title", ""),
            "latest_simulcast_id": latest.get("id", ""),
            "latest_simulcast_image": latest.get("image_url", ""),
            "latest_simulcast_url": latest.get("url", ""),
            ATTR_SIMULCASTS: items,
        }


class CrunchyrollMoviesSensor(_BaseCrunchyrollSensor):
    """Sensor displaying available anime movies."""

    _attr_entity_registry_enabled_default = False

    def __init__(
        self,
        coordinator: CrunchyrollDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        super().__init__(
            coordinator,
            entry,
            unique_suffix="movies",
            translation_key="movies",
            icon="mdi:filmstrip",
        )

    @property
    def native_value(self) -> int:
        """Return the count of movies."""
        if not self.coordinator.data:
            return 0
        return len(self.coordinator.data.movies)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return list of movies (up to 10)."""
        if not self.coordinator.data:
            return {}
        items = [item.to_dict() for item in self.coordinator.data.movies[:10]]
        latest = items[0] if items else {}
        return {
            "count": len(self.coordinator.data.movies),
            "latest_movie_title": latest.get("title", ""),
            "latest_movie_id": latest.get("id", ""),
            "latest_movie_image": latest.get("image_url", ""),
            "latest_movie_url": latest.get("url", ""),
            ATTR_MOVIES: items,
        }


class CrunchyrollNewEpisodesForWatchedSensor(_BaseCrunchyrollSensor):
    """Sensor displaying new episodes for user's watched/watchlist anime."""

    def __init__(
        self,
        coordinator: CrunchyrollDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        super().__init__(
            coordinator,
            entry,
            unique_suffix="new_episodes_for_watched",
            translation_key="new_episodes_for_watched",
            icon="mdi:bell-ring-outline",
        )

    @property
    def native_value(self) -> int:
        """Return the count of new episodes for watched anime."""
        if not self.coordinator.data:
            return 0
        return len(self.coordinator.data.new_episodes_for_watched)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return list of new episodes for watched anime (up to 10)."""
        if not self.coordinator.data:
            return {}
        items = [
            item.to_dict()
            for item in self.coordinator.data.new_episodes_for_watched[:10]
        ]
        latest = items[0] if items else {}
        return {
            "count": len(self.coordinator.data.new_episodes_for_watched),
            "latest_episode_title": latest.get("title", ""),
            "latest_series_title": latest.get("series_title", ""),
            "latest_episode_number": latest.get("episode_number", ""),
            "latest_release_date": latest.get("release_date", ""),
            "latest_image_url": latest.get("image_url", ""),
            "latest_url": latest.get("url", ""),
            ATTR_NEW_EPISODES_FOR_WATCHED: items,
        }


class CrunchyrollNewEpisodesSensor(_BaseCrunchyrollSensor):
    """Sensor displaying all newly added anime episodes."""

    _attr_entity_registry_enabled_default = False

    def __init__(
        self,
        coordinator: CrunchyrollDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        super().__init__(
            coordinator,
            entry,
            unique_suffix="new_episodes",
            translation_key="new_episodes",
            icon="mdi:television-box",
        )

    @property
    def native_value(self) -> int:
        """Return the count of newly released episodes."""
        if not self.coordinator.data:
            return 0
        return len(self.coordinator.data.new_episodes)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return list of new episodes (up to 10)."""
        if not self.coordinator.data:
            return {}
        items = [item.to_dict() for item in self.coordinator.data.new_episodes[:10]]
        latest = items[0] if items else {}
        return {
            "count": len(self.coordinator.data.new_episodes),
            "latest_episode_title": latest.get("title", ""),
            "latest_series_title": latest.get("series_title", ""),
            "latest_episode_number": latest.get("episode_number", ""),
            "latest_release_date": latest.get("release_date", ""),
            "latest_image_url": latest.get("image_url", ""),
            "latest_url": latest.get("url", ""),
            ATTR_NEW_EPISODES: items,
        }


class CrunchyrollDeviceStreamsSensor(_BaseCrunchyrollSensor):
    """Sensor for Crunchyroll registered device and stream limits."""

    _attr_entity_registry_enabled_default = False

    def __init__(
        self,
        coordinator: CrunchyrollDataUpdateCoordinator,
        entry: ConfigEntry,
    ) -> None:
        super().__init__(
            coordinator,
            entry,
            unique_suffix="devices_streams",
            translation_key="devices_streams",
            icon="mdi:devices",
        )

    @property
    def native_value(self) -> int:
        """Return the maximum allowed simultaneous streams for this account."""
        if not self.coordinator.data or not self.coordinator.data.subscription:
            return 1
        return self.coordinator.data.subscription.max_simultaneous_streams

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return detailed device activation pool and stream usage attributes."""
        sub = self.coordinator.data.subscription if self.coordinator.data else None
        tier = sub.tier if sub else "free"
        max_streams = sub.max_simultaneous_streams if sub else 1
        max_devices = sub.max_registered_devices if sub else 20

        # Note: Crunchyroll internal REST API does not provide a public active session / device count query endpoint
        return {
            "subscription_tier": tier,
            "max_simultaneous_streams": max_streams,
            "max_registered_devices": max_devices,
            "active_streams_api_available": False,
            "active_streams_note": "Crunchyroll does not expose active real-time stream counts via API",
            "registered_devices_api_available": False,
            "registered_devices_note": "Crunchyroll does not expose registered device count via API; activation pool limit is 20",
        }
