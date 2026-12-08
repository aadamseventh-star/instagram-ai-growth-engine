import json
from datetime import UTC, datetime
from pathlib import Path

from research_engine.normalize import (
    find_items,
    first_sentence,
    next_page_token,
    normalize_reels,
    normalize_trending,
)

FIXTURES = Path(__file__).parents[1] / "fixtures" / "hasdata"


def load(name):
    return json.loads((FIXTURES / name).read_text())


def test_fixtures_are_labelled_synthetic_or_recorded():
    for path in FIXTURES.glob("*.json"):
        data = json.loads(path.read_text())
        assert ("_synthetic" in data) or ("_recorded" in data), path.name


def test_account_reels_copy_only_present_metrics():
    data = load("synthetic_account_reels.json")
    reels = normalize_reels(data)
    assert [r.external_id for r in reels] == ["SYNTH001", "SYNTH002"]  # the URL-less item is dropped

    full, partial = reels
    assert (full.views, full.likes, full.comments) == (120000, 5400, 210)
    assert full.posted_at == datetime(2025, 11, 30, tzinfo=UTC)
    assert full.owner_handle == "example_science"
    assert full.hashtags == ["physics", "science"]
    assert full.hook == "Why does ice float?"
    assert full.completeness == 1.0
    assert full.found_keys["views"] == "playCount"

    assert partial.views is None and partial.comments is None  # missing -> None, never 0
    assert partial.likes == 800
    assert partial.source_url == "https://www.instagram.com/reel/SYNTH002/"
    assert partial.posted_at == datetime(2026, 11, 30, 10, 0, tzinfo=UTC)
    assert partial.completeness == 0.6
    assert next_page_token(data) == "SYNTH_TOKEN"


def test_popular_reels_reject_invalid_numbers_and_read_millisecond_timestamps():
    reels = normalize_reels(load("synthetic_popular_reels.json"))
    first, second = reels
    assert first.views == 98000 and first.position == 1
    assert first.posted_at == datetime(2025, 11, 29, tzinfo=UTC)
    assert second.views is None and second.likes is None  # -5 and True are not metrics


def test_trending_keywords_deduplicated_and_profile_sections_skipped():
    kws = normalize_trending(load("synthetic_trending.json"))
    assert [(k.keyword, k.section, k.position) for k in kws] == [
        ("solar eclipse", "Trending now", 1),
        ("science experiments", "Find what you're into", None),
    ]
    assert kws[0].source_url == "https://www.instagram.com/popular/solar-eclipse/"
    assert kws[1].source_url == "https://www.instagram.com/popular/science%20experiments/"


def test_error_field_and_unknown_shapes_produce_nothing():
    assert normalize_reels(load("synthetic_error_field.json")) == []
    assert find_items("text") == [] and normalize_trending({"x": 1}) == []


def test_first_sentence():
    assert first_sentence("Wait for it... the answer is 42!\nmore") == "Wait for it..."
    assert first_sentence("No punctuation here") == "No punctuation here"
    assert first_sentence("") is None and first_sentence(None) is None
