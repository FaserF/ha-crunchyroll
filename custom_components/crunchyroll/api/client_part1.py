"""Extracted methods (part 1) for CrunchyrollClient."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

try:
    from homeassistant.util.ssl import get_default_context
except ImportError:
    get_default_context = None  # type: ignore[assignment]
from .exceptions import (
    CrunchyrollError,
)
from .models import (
    AnimeProgress,
    CrunchyrollData,
    CrunchyrollItem,
)

_LOGGER = logging.getLogger(__name__)
PUBLIC_TOKEN = (
    "eHVuaWh2ZWRidDNtYmlzdWhldnQ6MWtJUzVkeVR2akUwX3JxYUEzWWVBaDBiVVhVbXhXMTE="
)
BASE_URL = "https://beta-api.crunchyroll.com"


class _CrunchyrollClientPart1Mixin:
    """Mixin part 1 for CrunchyrollClient."""

    if TYPE_CHECKING:
        account_id: Any
        get_categories: Any
        get_continue_watching: Any
        get_custom_lists: Any
        get_new_animes: Any
        get_popular_animes: Any
        get_profile: Any
        get_profiles: Any
        get_recommendations: Any
        get_subscription: Any
        get_watch_history_with_total: Any
        get_watchlist: Any
        locale: Any
        preferred_audio_language: Any
        request: Any

    async def get_series_seasons(self, series_id: str) -> list[dict[str, Any]]:
        """Fetch seasons for an anime series."""
        try:
            data = await self.request(
                "GET",
                f"content/v2/cms/series/{series_id}/seasons",
                params={"locale": self.locale},
            )
            return data.get("data", [])
        except CrunchyrollError as err:
            _LOGGER.warning("Failed to fetch seasons for %s: %s", series_id, err)
            return []

    async def get_season_episodes(self, season_id: str) -> list[dict[str, Any]]:
        """Fetch all episodes for a specific season."""
        try:
            data = await self.request(
                "GET",
                f"content/v2/cms/seasons/{season_id}/episodes",
                params={"locale": self.locale},
            )
            return data.get("data", [])
        except CrunchyrollError as err:
            _LOGGER.warning("Failed to fetch episodes for %s: %s", season_id, err)
            return []

    async def get_simulcasts(self, limit: int = 25) -> list[CrunchyrollItem]:
        """Fetch active simulcast season releases."""
        try:
            data = await self.request(
                "GET",
                "content/v2/discover/browse",
                params={
                    "browse_type": "simulcasts",
                    "locale": self.locale,
                    "n": limit,
                },
            )
            items = data.get("data", [])
            valid_items = [
                CrunchyrollItem.from_panel_dict(it) for it in items if it.get("title")
            ]
            return valid_items[:limit]
        except CrunchyrollError as err:
            _LOGGER.warning("Failed to fetch simulcasts: %s", err)
            return []

    async def get_movies(self, limit: int = 25) -> list[CrunchyrollItem]:
        """Fetch anime movies."""
        try:
            data = await self.request(
                "GET",
                "content/v2/discover/browse",
                params={
                    "type": "movie_listing",
                    "locale": self.locale,
                    "n": limit,
                },
            )
            items = data.get("data", [])
            return [CrunchyrollItem.from_panel_dict(it) for it in items]
        except CrunchyrollError as err:
            _LOGGER.warning("Failed to fetch movies: %s", err)
            return []

    async def get_new_episodes(self, limit: int = 50) -> list[CrunchyrollItem]:
        """Fetch newly added episodes / releases."""
        try:
            data = await self.request(
                "GET",
                "content/v2/discover/browse",
                params={
                    "type": "episode",
                    "sort_by": "newly_added",
                    "locale": self.locale,
                    "n": limit,
                },
            )
            items = data.get("data", [])
            return [CrunchyrollItem.from_panel_dict(it) for it in items]
        except CrunchyrollError as err:
            _LOGGER.warning("Failed to fetch new episodes: %s", err)
            return []

    async def get_up_next(self, series_id: str) -> dict[str, Any]:
        """Fetch up next episode for a specific series."""
        try:
            data = await self.request(
                "GET",
                f"content/v2/discover/up_next/{series_id}",
                params={"locale": self.locale},
            )
            items = data.get("data", [])
            return items[0] if items else {}
        except CrunchyrollError as err:
            _LOGGER.warning("Failed to fetch up-next for %s: %s", series_id, err)
            return {}

    async def get_series_details(self, series_id: str) -> dict[str, Any]:
        """Fetch complete series metadata by series ID."""
        try:
            data = await self.request(
                "GET",
                f"content/v2/cms/series/{series_id}",
                params={"locale": self.locale},
            )
            items = data.get("data", [])
            return items[0] if items else {}
        except CrunchyrollError as err:
            _LOGGER.warning("Failed to fetch series details for %s: %s", series_id, err)
            return {}

    async def get_cms_objects(self, object_ids: list[str]) -> list[dict[str, Any]]:
        """Fetch batch objects (series/episodes/movies) by IDs."""
        if not object_ids:
            return []
        try:
            ids_param = ",".join(object_ids)
            data = await self.request(
                "GET",
                f"content/v2/cms/objects/{ids_param}",
                params={"locale": self.locale},
            )
            return data.get("data", [])
        except CrunchyrollError as err:
            _LOGGER.warning("Failed to batch fetch cms objects: %s", err)
            return []

    async def get_seasons(self, series_id: str) -> list[dict[str, Any]]:
        """Fetch all seasons for a series."""
        return await self.get_series_seasons(series_id)

    async def update_playhead(self, content_id: str, playhead_seconds: int) -> bool:
        """Update playback progress / resume position for an episode."""
        if not self.account_id:
            await self.get_profile()
        await self.request(
            "POST",
            f"content/v2/{self.account_id}/playheads",
            json_data={"content_id": content_id, "playhead": playhead_seconds},
        )
        return True

    async def mark_as_watched(self, content_id: str) -> bool:
        """Mark an episode or series as watched."""
        if not self.account_id:
            await self.get_profile()
        await self.request(
            "POST",
            f"content/v2/{self.account_id}/mark_as_watched/{content_id}",
        )
        return True

    async def fetch_all_data(self) -> CrunchyrollData:
        profile = await self.get_profile()
        sub = await self.get_subscription()
        watchlist = await self.get_watchlist(100)
        # Fetch watch history (up to 5,000 items / 10 pages of 500)
        history: list[CrunchyrollItem] = []
        total_history_count = 0
        for page_idx in range(1, 11):
            page_items, total_count = await self.get_watch_history_with_total(
                500, page=page_idx
            )
            if page_idx == 1:
                total_history_count = total_count
            if not page_items:
                break
            history.extend(page_items)
            if len(page_items) < 500:
                break

        total_history_count = max(total_history_count, len(history))

        continue_watching = await self.get_continue_watching(100)
        recommendations = await self.get_recommendations(25)
        new_animes = await self.get_new_animes(25)
        popular_animes = await self.get_popular_animes(25)
        simulcasts = await self.get_simulcasts(25)
        movies = await self.get_movies(25)
        new_episodes = await self.get_new_episodes(50)
        custom_lists = await self.get_custom_lists()
        categories = await self.get_categories()
        profiles = await self.get_profiles()

        # Count total watched episodes per series across full history
        series_watched_count: dict[str, int] = {}
        history_series_map: dict[str, CrunchyrollItem] = {}
        for item in history:
            s_id = item.series_id or item.id
            if not s_id:
                continue
            series_watched_count[s_id] = series_watched_count.get(s_id, 0) + 1
            if s_id not in history_series_map:
                history_series_map[s_id] = item

        # In-progress and completed series from Continue Watching
        in_progress_animes: list[AnimeProgress] = []
        cw_series_ids: set[str] = set()
        cw_completed_animes: list[AnimeProgress] = []

        for item in continue_watching:
            s_id = item.series_id or item.id
            if not s_id:
                continue
            cw_series_ids.add(s_id)
            s_title = item.series_title or item.title
            watched_count = series_watched_count.get(s_id, 1)

            is_finished = item.is_completed or (
                item.duration_ms > 0
                and item.last_playhead_secs >= (item.duration_ms / 1000) * 0.9
            )

            if is_finished:
                cw_completed_animes.append(
                    AnimeProgress(
                        series_id=s_id,
                        series_title=s_title,
                        episode_id=item.id,
                        episode_title=item.title or "Completed",
                        episode_number=item.episode_number,
                        season_number=item.season_number,
                        season_title=item.season_title,
                        playhead_seconds=item.last_playhead_secs,
                        duration_ms=item.duration_ms,
                        is_completed=True,
                        date_played=item.date_played,
                        image_url=item.image_url,
                        description=item.description,
                        total_episodes_watched=watched_count,
                    )
                )
            else:
                in_progress_animes.append(
                    AnimeProgress(
                        series_id=s_id,
                        series_title=s_title,
                        episode_id=item.id,
                        episode_title=item.title,
                        episode_number=item.episode_number,
                        season_number=item.season_number,
                        season_title=item.season_title,
                        playhead_seconds=item.last_playhead_secs,
                        duration_ms=item.duration_ms,
                        is_completed=False,
                        date_played=item.date_played,
                        image_url=item.image_url,
                        description=item.description,
                        total_episodes_watched=watched_count,
                    )
                )

        # Completed series: series in watch history not in continue watching + finished series in CW
        completed_animes: list[AnimeProgress] = list(cw_completed_animes)
        completed_ids_to_resolve: list[str] = [
            s_id for s_id in history_series_map if s_id not in cw_series_ids
        ]

        # Resolve series titles and artwork for completed series using cms/objects
        series_metadata_map: dict[str, dict[str, Any]] = {}
        if completed_ids_to_resolve:
            # Resolve in chunks of 20
            for i in range(0, len(completed_ids_to_resolve), 20):
                chunk = completed_ids_to_resolve[i : i + 20]
                cms_objs = await self.get_cms_objects(chunk)
                for obj in cms_objs:
                    obj_id = obj.get("id")
                    if obj_id:
                        series_metadata_map[obj_id] = obj

        for s_id in completed_ids_to_resolve:
            item = history_series_map[s_id]
            s_meta = series_metadata_map.get(s_id, {})

            s_title = s_meta.get("title") or item.series_title or item.title or s_id
            desc = s_meta.get("description") or item.description
            images = s_meta.get("images", {})
            img_url = item.image_url
            if "poster_tall" in images:
                posters = images["poster_tall"]
                if posters and isinstance(posters, list):
                    last_elem = posters[-1]
                    if isinstance(last_elem, list) and last_elem:
                        img_url = last_elem[-1].get("source", img_url)
                    elif isinstance(last_elem, dict):
                        img_url = last_elem.get("source", img_url)

            watched_count = series_watched_count.get(s_id, 1)
            completed_animes.append(
                AnimeProgress(
                    series_id=s_id,
                    series_title=s_title,
                    episode_id=item.id,
                    episode_title=item.title or "Completed",
                    episode_number=item.episode_number,
                    season_number=item.season_number,
                    season_title=item.season_title,
                    playhead_seconds=item.last_playhead_secs,
                    duration_ms=item.duration_ms,
                    is_completed=True,
                    date_played=item.date_played,
                    image_url=img_url,
                    description=desc,
                    total_episodes_watched=watched_count,
                )
            )

        # Filter new episodes belonging to user's watched series or watchlist
        user_series_ids: set[str] = {
            it.series_id or it.id for it in watchlist if it.series_id or it.id
        }
        user_series_ids.update(
            prog.series_id for prog in in_progress_animes if prog.series_id
        )
        user_series_ids.update(
            prog.series_id for prog in completed_animes if prog.series_id
        )

        watched_episode_ids: set[str] = {h.id for h in history if h.id}
        watched_episode_ids.update(
            prog.episode_id for prog in in_progress_animes if prog.episode_id
        )
        watched_episode_ids.update(
            prog.episode_id for prog in completed_animes if prog.episode_id
        )

        # Collect candidate new episodes for watched series that the user hasn't already watched
        candidate_episodes: list[CrunchyrollItem] = [
            ep
            for ep in new_episodes
            if ep.series_id
            and ep.series_id in user_series_ids
            and ep.id not in watched_episode_ids
        ]

        # If user has a preferred audio language, prioritize matching audio dubs
        pref_audio = self.preferred_audio_language
        if pref_audio:
            has_pref_match = any(
                ep.audio_locale == pref_audio
                for ep in candidate_episodes
                if ep.audio_locale
            )
            if has_pref_match:
                candidate_episodes = [
                    ep
                    for ep in candidate_episodes
                    if not ep.audio_locale or ep.audio_locale == pref_audio
                ]

        # Deduplicate multiple dubs / duplicate releases of the exact same episode
        seen_ep_keys: set[tuple[str, str | None]] = set()
        new_episodes_for_watched: list[CrunchyrollItem] = []
        for ep in candidate_episodes:
            ep_key = (ep.series_id or "", ep.episode_number or ep.title)
            if ep_key in seen_ep_keys:
                continue
            seen_ep_keys.add(ep_key)
            new_episodes_for_watched.append(ep)

        return CrunchyrollData(
            profile=profile,
            subscription=sub,
            watchlist=watchlist,
            history=history[:50],
            recommendations=recommendations,
            completed_animes=completed_animes,
            in_progress_animes=in_progress_animes,
            new_animes=new_animes,
            popular_animes=popular_animes,
            simulcasts=simulcasts,
            movies=movies,
            custom_lists=custom_lists,
            categories=categories,
            new_episodes=new_episodes,
            new_episodes_for_watched=new_episodes_for_watched,
            total_history_count=total_history_count,
            profiles=profiles,
        )
