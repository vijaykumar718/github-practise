import time
from datetime import datetime, timedelta, timezone

import feedparser
import requests

from config import (
    NEWS_MAX_AGE_HOURS,
    RSS_FEEDS,
    YOUTUBE_API_KEY,
    YOUTUBE_CHANNELS,
)


def _to_timestamp(entry):
    published = entry.get("published_parsed") or entry.get("updated_parsed")
    if published:
        return time.mktime(published)
    return time.time()


def get_latest_news(limit=20):
    """Return news items published within the last NEWS_MAX_AGE_HOURS hours."""
    cutoff = datetime.now(timezone.utc) - timedelta(hours=NEWS_MAX_AGE_HOURS)
    news_items = []

    for source, url in RSS_FEEDS.items():
        try:
            feed = feedparser.parse(url)
        except Exception:
            continue

        for entry in feed.entries:
            published_ts = _to_timestamp(entry)
            published_dt = datetime.fromtimestamp(published_ts, tz=timezone.utc)
            if published_dt < cutoff:
                continue

            news_items.append(
                {
                    "title": entry.get("title", "Untitled").strip(),
                    "link": entry.get("link", "").strip(),
                    "summary": entry.get("summary", "").strip(),
                    "source": source,
                    "published": published_dt.isoformat(),
                    "timestamp": published_ts,
                }
            )

    news_items.sort(key=lambda item: item["timestamp"], reverse=True)
    return news_items[:limit]


def get_youtube_updates(limit=5):
    """Return the latest videos from the configured YouTube channels."""
    videos = []

    for channel_name, channel_id in YOUTUBE_CHANNELS.items():
        url = "https://www.googleapis.com/youtube/v3/search"
        params = {
            "key": YOUTUBE_API_KEY,
            "channelId": channel_id,
            "part": "snippet",
            "order": "date",
            "maxResults": limit,
            "type": "video",
        }

        try:
            response = requests.get(url, params=params, timeout=20)
            response.raise_for_status()
            data = response.json()
        except Exception:
            continue

        for item in data.get("items", []):
            snippet = item.get("snippet", {})
            video_id = item.get("id", {}).get("videoId", "")
            videos.append(
                {
                    "title": snippet.get("title", "Untitled"),
                    "channel": channel_name,
                    "link": f"https://www.youtube.com/watch?v={video_id}",
                    "published": snippet.get("publishedAt", ""),
                }
            )

    videos.sort(key=lambda item: item["published"], reverse=True)
    return videos[:limit]
