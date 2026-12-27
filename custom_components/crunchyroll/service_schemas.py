"""Service names and validation schemas for Crunchyroll integration."""

from __future__ import annotations

import homeassistant.helpers.config_validation as cv

try:
    import probatio as vol
except ImportError:
    import voluptuous as vol  # type: ignore[no-redef]

SERVICE_SEARCH = "search"
SERVICE_GET_WATCHLIST = "get_watchlist"
SERVICE_GET_HISTORY = "get_history"
SERVICE_ADD_TO_WATCHLIST = "add_to_watchlist"
SERVICE_REMOVE_FROM_WATCHLIST = "remove_from_watchlist"
SERVICE_GET_SIMILAR = "get_similar"
SERVICE_GET_SEASONS = "get_seasons"
SERVICE_GET_EPISODES = "get_episodes"
SERVICE_GET_POPULAR = "get_popular"
SERVICE_GET_SIMULCASTS = "get_simulcasts"
SERVICE_GET_MOVIES = "get_movies"
SERVICE_GET_UP_NEXT = "get_up_next"
SERVICE_GET_SERIES_DETAILS = "get_series_details"
SERVICE_GET_CUSTOM_LIST_ITEMS = "get_custom_list_items"
SERVICE_MARK_AS_WATCHED = "mark_as_watched"
SERVICE_UPDATE_PLAYHEAD = "update_playhead"
SERVICE_CREATE_CUSTOM_LIST = "create_custom_list"
SERVICE_ADD_TO_CUSTOM_LIST = "add_to_custom_list"
SERVICE_REMOVE_FROM_CUSTOM_LIST = "remove_from_custom_list"
SERVICE_SWITCH_PROFILE = "switch_profile"

SEARCH_SCHEMA = vol.Schema(
    {
        vol.Required("query"): cv.string,
        vol.Optional("limit", default=10): cv.positive_int,
    }
)

LIMIT_SCHEMA = vol.Schema(
    {
        vol.Optional("limit", default=20): cv.positive_int,
    }
)

WATCHLIST_ACTION_SCHEMA = vol.Schema(
    {
        vol.Required("content_id"): cv.string,
    }
)

PLAYHEAD_SCHEMA = vol.Schema(
    {
        vol.Required("content_id"): cv.string,
        vol.Required("playhead_seconds"): cv.positive_int,
    }
)

SERIES_ACTION_SCHEMA = vol.Schema(
    {
        vol.Required("series_id"): cv.string,
        vol.Optional("limit", default=10): cv.positive_int,
    }
)

SERIES_ID_SCHEMA = vol.Schema(
    {
        vol.Required("series_id"): cv.string,
    }
)

SEASON_ACTION_SCHEMA = vol.Schema(
    {
        vol.Required("season_id"): cv.string,
    }
)

CUSTOM_LIST_ACTION_SCHEMA = vol.Schema(
    {
        vol.Required("list_id"): cv.string,
    }
)

CREATE_CUSTOM_LIST_SCHEMA = vol.Schema(
    {
        vol.Required("title"): cv.string,
    }
)

CUSTOM_LIST_ITEM_SCHEMA = vol.Schema(
    {
        vol.Required("list_id"): cv.string,
        vol.Required("content_id"): cv.string,
    }
)

SWITCH_PROFILE_SCHEMA = vol.Schema(
    {
        vol.Required("profile_id"): cv.string,
    }
)

