"""Minimal Wikimedia REST API client for EDA.

Prototype only -- the production client (retries, GCS landing, logging) is
built in ``src/forecasting/ingest`` during Phase 1 and must not import this.

API docs: https://wikimedia.org/api/rest_v1/ (pageviews endpoints).
Anonymous access; Wikimedia asks for a descriptive User-Agent.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from datetime import date
from urllib.parse import quote

import pandas as pd
import requests

BASE = "https://wikimedia.org/api/rest_v1/metrics/pageviews"
SUMMARY = "https://en.wikipedia.org/api/rest_v1/page/summary"
USER_AGENT = (
    "forecasting-lhb-eda/0.1 (https://github.com/swidvey/forecasting-long-horizon-behavior)"
)
PROJECT = "en.wikipedia"
# 'user' excludes spiders/bots -- we forecast human attention, not crawler noise.
AGENT = "user"
POLITE_SLEEP_S = 0.1


def _session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"User-Agent": USER_AGENT, "Accept": "application/json"})
    return s


@dataclass
class TitleCheck:
    title: str
    ok: bool
    normalized: str | None = None
    note: str = ""


def validate_title(title: str, session: requests.Session | None = None) -> TitleCheck:
    """Check a title resolves on en.wikipedia; surface redirects/normalization."""
    s = session or _session()
    resp = s.get(f"{SUMMARY}/{quote(title, safe='')}", timeout=30)
    if resp.status_code == 404:
        return TitleCheck(title, ok=False, note="404: article not found")
    if resp.status_code != 200:
        return TitleCheck(title, ok=False, note=f"HTTP {resp.status_code}")
    data = resp.json()
    normalized = str(data.get("titles", {}).get("canonical", title))
    note = "" if normalized == title.replace(" ", "_") else f"canonical: {normalized}"
    return TitleCheck(title, ok=True, normalized=normalized, note=note)


def fetch_daily_pageviews(
    title: str,
    start: date,
    end: date,
    session: requests.Session | None = None,
    max_retries: int = 4,
) -> pd.DataFrame:
    """Daily pageviews for one article, [start, end] inclusive.

    Returns columns: article, date, views. Days the API omits (no data
    recorded) are simply absent -- the API does not distinguish 'zero views'
    from 'no data', which becomes an explicit cleaning policy in Phase 1.
    """
    s = session or _session()
    url = (
        f"{BASE}/per-article/{PROJECT}/all-access/{AGENT}/"
        f"{quote(title.replace(' ', '_'), safe='')}/daily/"
        f"{start:%Y%m%d}00/{end:%Y%m%d}00"
    )
    for attempt in range(max_retries):
        resp = s.get(url, timeout=60)
        if resp.status_code == 200:
            items = resp.json().get("items", [])
            frame = pd.DataFrame(
                {
                    "article": title,
                    "date": [pd.to_datetime(i["timestamp"][:8]) for i in items],
                    "views": [i["views"] for i in items],
                }
            )
            time.sleep(POLITE_SLEEP_S)
            return frame
        if resp.status_code == 404:  # no data at all in range (e.g. new article)
            time.sleep(POLITE_SLEEP_S)
            return pd.DataFrame(columns=["article", "date", "views"])
        if resp.status_code in (429, 500, 502, 503, 504):
            time.sleep(2**attempt)  # backoff and retry
            continue
        resp.raise_for_status()
    raise RuntimeError(f"{title}: exhausted retries ({resp.status_code})")


def fetch_many(titles: list[str], start: date, end: date, verbose: bool = True) -> pd.DataFrame:
    """Fetch a list of articles into one long DataFrame (article, date, views)."""
    s = _session()
    frames = []
    for i, title in enumerate(titles, 1):
        frames.append(fetch_daily_pageviews(title, start, end, session=s))
        if verbose and i % 25 == 0:
            print(f"  fetched {i}/{len(titles)}")
    return pd.concat(frames, ignore_index=True)
