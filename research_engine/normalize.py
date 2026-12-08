"""Turn HasData tool responses into normalised research records.

What is confirmed (tools/list descriptions, 2026-12-08): reel items carry play, like and comment counts,
caption, hashtags, owner, timestamp and a shortcode/URL; popular reels also carry a position; the trending
tool returns sections ``{id, title}`` plus a list of keyword entries (``position``, ``keyword``,
``displayName``, ``postsCount``, ``link``).

What is NOT yet confirmed: the exact JSON key for each metric and the key holding the item list. The
candidate keys below follow the camelCase names HasData uses in those descriptions. A value is copied only
when one of these keys is present with a usable value; otherwise the field stays ``None`` (never 0). Each
record lists the keys it actually found, and the live test prints them so this mapping can be confirmed
against real responses.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any
from urllib.parse import quote

ITEM_LIST_KEYS = ("reels", "items", "posts", "data", "results")
PLAYS_KEYS = ("playCount", "plays", "videoPlayCount", "playsCount", "viewCount", "videoViewCount", "views")
LIKES_KEYS = ("likeCount", "likesCount", "likes")
COMMENTS_KEYS = ("commentCount", "commentsCount", "comments")
CAPTION_KEYS = ("caption", "text", "description")
SHORTCODE_KEYS = ("shortcode", "code")
URL_KEYS = ("url", "link", "permalink")
TIME_KEYS = ("timestamp", "takenAt", "takenAtTimestamp", "createdAt", "date")
POSITION_KEYS = ("position", "rank")
HASHTAG_RE = re.compile(r"#(\w{1,100})", re.UNICODE)
CORE_FIELDS = ("views", "likes", "comments", "caption", "posted_at")


@dataclass
class NormalizedReel:
    source_url: str
    external_id: str | None
    owner_handle: str | None
    caption: str | None
    views: int | None
    likes: int | None
    comments: int | None
    posted_at: datetime | None
    hashtags: list[str] | None
    position: int | None
    found_keys: dict[str, str] = field(default_factory=dict)  # normalised field -> response key used

    @property
    def completeness(self) -> float:
        """Share of the five core fields present: 0.0-1.0. Stored as the observation's confidence."""
        present = sum(getattr(self, f) is not None for f in CORE_FIELDS)
        return round(present / len(CORE_FIELDS), 2)

    @property
    def hook(self) -> str | None:
        return first_sentence(self.caption)


@dataclass
class TrendingKeyword:
    keyword: str
    section: str | None
    position: int | None
    source_url: str


def _int(value: Any) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int):
        return value if value >= 0 else None
    if isinstance(value, float) and value.is_integer() and value >= 0:
        return int(value)
    if isinstance(value, str) and value.strip().isdigit():
        return int(value.strip())
    return None


def _pick(item: dict[str, Any], keys: tuple[str, ...], convert: Any, found: dict[str, str], name: str) -> Any:
    for key in keys:
        if key in item:
            value = convert(item[key])
            if value is not None:
                found[name] = key
                return value
    return None


def _text(value: Any) -> str | None:
    if isinstance(value, dict):  # some APIs nest caption as {"text": ...}
        value = value.get("text")
    if isinstance(value, str) and value.strip():
        return value.strip()
    return None


def _time(value: Any) -> datetime | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)) and value > 0:
        seconds = value / 1000 if value > 10**11 else value  # milliseconds vs seconds
        try:
            return datetime.fromtimestamp(seconds, tz=UTC)
        except (OverflowError, OSError, ValueError):
            return None
    if isinstance(value, str) and value.strip():
        raw = value.strip()
        if raw.isdigit():
            return _time(int(raw))
        try:
            parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        except ValueError:
            return None
        return parsed if parsed.tzinfo else parsed.replace(tzinfo=UTC)
    return None


def _owner(item: dict[str, Any], found: dict[str, str]) -> str | None:
    owner = item.get("owner")
    if isinstance(owner, dict) and isinstance(owner.get("username"), str) and owner["username"]:
        found["owner_handle"] = "owner.username"
        return str(owner["username"])
    for key in ("username", "ownerUsername"):
        if isinstance(item.get(key), str) and item[key]:
            found["owner_handle"] = key
            return str(item[key])
    return None


def _hashtags(item: dict[str, Any], caption: str | None, found: dict[str, str]) -> list[str] | None:
    raw = item.get("hashtags")
    if isinstance(raw, list):
        tags = [str(t).lstrip("#").lower() for t in raw if isinstance(t, str) and t.strip("# ")]
        found["hashtags"] = "hashtags"
        return sorted(set(tags))[:50]
    if caption:
        tags = HASHTAG_RE.findall(caption)
        if tags:
            found["hashtags"] = "caption"
            return sorted({t.lower() for t in tags})[:50]
    return None


def first_sentence(text: str | None, limit: int = 150) -> str | None:
    """The opening line or sentence of a caption, as written (used as the observed hook)."""
    if not text:
        return None
    line = text.strip().splitlines()[0].strip()
    match = re.match(r"(.+?[.!?])(\s|$)", line)
    sentence = match.group(1) if match else line
    return sentence[:limit].rstrip() or None


def find_items(data: Any) -> list[dict[str, Any]]:
    if isinstance(data, list):
        return [i for i in data if isinstance(i, dict)]
    if isinstance(data, dict):
        for key in ITEM_LIST_KEYS:
            value = data.get(key)
            if isinstance(value, list):
                return [i for i in value if isinstance(i, dict)]
    return []


def normalize_reel(item: dict[str, Any]) -> NormalizedReel | None:
    """``None`` when the item cannot be tied to a public URL (it would be unverifiable)."""
    found: dict[str, str] = {}
    shortcode = _pick(item, SHORTCODE_KEYS, lambda v: v if isinstance(v, str) and v else None, found, "external_id")
    url = _pick(item, URL_KEYS, lambda v: v if isinstance(v, str) and v.startswith("https://") else None,
                found, "source_url")
    if url is None and shortcode:
        url = f"https://www.instagram.com/reel/{shortcode}/"
        found["source_url"] = "shortcode"
    if url is None:
        return None
    caption = _pick(item, CAPTION_KEYS, _text, found, "caption")
    return NormalizedReel(
        source_url=url,
        external_id=shortcode,
        owner_handle=_owner(item, found),
        caption=caption,
        views=_pick(item, PLAYS_KEYS, _int, found, "views"),
        likes=_pick(item, LIKES_KEYS, _int, found, "likes"),
        comments=_pick(item, COMMENTS_KEYS, _int, found, "comments"),
        posted_at=_pick(item, TIME_KEYS, _time, found, "posted_at"),
        hashtags=_hashtags(item, caption, found),
        position=_pick(item, POSITION_KEYS, _int, found, "position"),
        found_keys=found,
    )


def normalize_reels(data: Any) -> list[NormalizedReel]:
    seen: set[str] = set()
    out: list[NormalizedReel] = []
    for item in find_items(data):
        reel = normalize_reel(item)
        if reel is not None and reel.source_url not in seen:
            seen.add(reel.source_url)
            out.append(reel)
    return out


def next_page_token(data: Any) -> str | None:
    if isinstance(data, dict):
        token = data.get("nextPageToken")
        if isinstance(token, str) and token:
            return token
    return None


def normalize_trending(data: Any) -> list[TrendingKeyword]:
    """Keyword entries from every section of the trending page; profile-only sections are skipped."""
    sections = data.get("sections") if isinstance(data, dict) else data
    if not isinstance(sections, list):
        return []
    out: list[TrendingKeyword] = []
    seen: set[str] = set()
    for section in sections:
        if not isinstance(section, dict):
            continue
        title = section.get("title") if isinstance(section.get("title"), str) else None
        for value in section.values():
            if not isinstance(value, list):
                continue
            for entry in value:
                if not isinstance(entry, dict) or not isinstance(entry.get("keyword"), str):
                    continue
                keyword = entry["keyword"].strip()
                if not keyword or keyword.lower() in seen:
                    continue
                seen.add(keyword.lower())
                link = entry.get("link")
                url = link if isinstance(link, str) and link.startswith("https://") else (
                    f"https://www.instagram.com/popular/{quote(keyword)}/")
                out.append(TrendingKeyword(keyword=keyword, section=title, position=_int(entry.get("position")),
                                           source_url=url))
    return out
