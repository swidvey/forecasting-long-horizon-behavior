"""Tests for the series-universe config -- the freeze contract."""

from pathlib import Path

import pytest
from pydantic import ValidationError

from forecasting.config import SeriesUniverse, load_universe

REPO_ROOT = Path(__file__).resolve().parents[1]

BASE = {
    "version": 1,
    "frozen": True,
    "selected_on": "2026-12-01",
    "project": "en.wikipedia",
    "agent": "user",
    "series": [
        {"article": "Christmas", "segment": "seasonal"},
        {"article": "Kalman_filter", "segment": "long-tail"},
    ],
}


class TestRepoUniverse:
    def test_repo_universe_is_valid(self) -> None:
        uni = load_universe(REPO_ROOT / "configs" / "series_universe.yaml")
        assert uni.version == 1
        assert uni.frozen is True
        assert len(uni.series) >= 150

    def test_all_five_segments_populated(self) -> None:
        uni = load_universe(REPO_ROOT / "configs" / "series_universe.yaml")
        by_seg = uni.by_segment()
        assert set(by_seg) == {"evergreen", "seasonal", "news", "entertainment", "long-tail"}
        assert all(len(v) >= 20 for v in by_seg.values())

    def test_pending_refetch_is_minority(self) -> None:
        uni = load_universe(REPO_ROOT / "configs" / "series_universe.yaml")
        pending = [s for s in uni.series if s.pending_refetch]
        assert 0 < len(pending) < 0.1 * len(uni.series)


class TestValidation:
    def test_duplicate_articles_rejected(self) -> None:
        bad = dict(BASE)
        bad["series"] = [
            {"article": "Christmas", "segment": "seasonal"},
            {"article": "Christmas", "segment": "evergreen"},
        ]
        with pytest.raises(ValidationError, match="duplicate"):
            SeriesUniverse.model_validate(bad)

    def test_unknown_segment_rejected(self) -> None:
        bad = dict(BASE)
        bad["series"] = [{"article": "Christmas", "segment": "holiday"}]
        with pytest.raises(ValidationError):
            SeriesUniverse.model_validate(bad)

    def test_empty_universe_rejected(self) -> None:
        bad = dict(BASE)
        bad["series"] = []
        with pytest.raises(ValidationError):
            SeriesUniverse.model_validate(bad)

    def test_minimal_valid_universe(self) -> None:
        uni = SeriesUniverse.model_validate(BASE)
        assert uni.series[0].pending_refetch is False
