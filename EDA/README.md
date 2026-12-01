# EDA — Universe Selection

Exploratory analysis behind `configs/series_universe.yaml`: which ~300–500
Wikipedia articles the platform forecasts, and **why each earned its place**.
The universe is selected once, documented here, then frozen — so the live
results are honest (no survivorship editing after the fact).

## Rules

- **Exploration only.** Nothing in `EDA/` may be imported by `src/`
  (CLAUDE-rule). Code that proves useful graduates into `src/forecasting/`
  through a normal PR, with tests.
- Notebooks are committed **with rendered outputs** so the selection rationale
  is readable on GitHub without running anything. Keep figures modest.
- Raw fetched data lands in `EDA/data/` (gitignored) — re-runnable, never
  committed.

## The arc

| Notebook | Question it answers |
|---|---|
| `01_candidate_pool.ipynb` | Who are the candidates? ~35 per behavioral segment, titles validated against the live API. |
| `02_pageview_profiles.ipynb` | What does each candidate's traffic look like? Multi-year daily history + per-series behavioral statistics. |
| `03_segment_analysis.ipynb` | Do the five segments actually behave differently? (If they don't, the multi-model thesis needs different evidence.) |
| `04_universe_selection.ipynb` | Which candidates make the cut, and by what criteria? Emits the draft `series_universe.yaml`. |

The five behavioral segments (build plan §2) and what each contributes:

- **evergreen** — stable level, weekly + academic-calendar seasonality
- **seasonal** — strong annual cycles, predictable spikes
- **news** — viral spikes, regime changes, decay
- **entertainment** — release-driven surges, long decay tails
- **long-tail** — sparse, noisy, small counts

## Running

```powershell
python -m pip install --require-hashes -r requirements/eda-requirements.txt
python -m pip install --no-deps -e .
jupyter lab
```

Fetches hit the public Wikimedia REST API anonymously (polite rate limiting
built in). Full profiling fetch (~200 articles × 4 years) takes a few minutes.

## Shared helpers

- `wiki_api.py` — minimal Wikimedia REST client (title validation +
  daily pageviews). Prototype for the production client in Phase 1 proper.
- `eda_style.py` — one plotting style for every notebook: fixed
  segment→color mapping (never cycled), validated palette, consistent axes.
