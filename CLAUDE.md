B# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

A Vietnamese real-estate (BĐS) data-mining project that cleans scraped Ho Chi Minh City
listings and trains per-property-type price models (Ridge regression). All code and
comments are in Vietnamese; preserve that language when editing scripts and reports.

The work is organized as a 3-stage ("giai đoạn") pipeline under `BDS_DATAMINING/`. Each
stage is a standalone script that reads from one directory and writes to the next — there
is no orchestrator, build system, or package. Run the scripts in order with `python`.

## Commands

Scripts resolve all paths relative to their own location (`BASE_DIR = dirname(__file__)`),
so they can be run from anywhere. Run from `BDS_DATAMINING/`:

```powershell
cd BDS_DATAMINING
python giai_doan_1_common_cleaning_improved.py          # Stage 1: common EDA + cleaning
python giai_doan_2_location_normalize_improved.py       # Stage 2: location normalize + split
python giai_doan_3_apartment_clean_train_ridge_terminal.py   # Stage 3A: apartments
python giai_doan_3_house_clean_train_ridge.py           # Stage 3B: houses
python giai_doan_3_land_clean_train_ridge.py            # Stage 3C: land
```

Dependencies (no requirements file): `numpy`, `pandas`, `matplotlib`, `scikit-learn`.

There are no tests, linters, or CI. The scripts ARE the deliverable — they print a
screenshot-friendly summary to the terminal and write a Markdown/TXT report to `reports/`.

## Pipeline data flow

The pipeline narrows down to the 3 target prototypes — **Đất** (land), **Căn hộ chung cư**
(apartment), **Nhà riêng** (house) — and treats each separately from Stage 3 on.

- **Stage 1** (`giai_doan_1_*`): `data/raw/data_public.csv` → `data/interim/data_common_cleaned.csv`.
  Common-to-all cleaning only: keep the 3 prototypes, dedup, drop crawl errors / null targets,
  fix apartment `Price` unit errors (÷1000 heuristic), add audit columns
  (`price_per_m2_audit`, `log_price`, `log_area`) and `flag_suspect_type` (wrong-prototype
  suspects, flagged not deleted). Title/Description/Property Type Slug are intentionally kept
  for later stages.
- **Stage 2** (`giai_doan_2_*`): `data_common_cleaned.csv` + `mapping/*.md` →
  normalized location, then split into `data/interim/{house,apartment,land}_location_normalized.csv`.
  Maps old → new ward names per **Nghị quyết 1685/NQ-UBTVQH15** (the HCM ward-merger
  reform) using `src/ward_mapping_nq1685.py`.
- **Stage 3** (`giai_doan_3_*`): one script per prototype. Per-type outlier rules → split
  80/20 → train `RidgeCV` on `log_price` → write `data/processed/<type>_cleaned_stage3.csv`,
  `_train_80.csv`, `_test_20.csv`, `_ridge_test_predictions.csv` and a report.

## Key modeling conventions (carry these across all Stage 3 scripts)

- **Target is `log_price`** (`log1p(Price)`); predictions are converted back with `expm1`
  before computing price-unit metrics (MAE/RMSE/MAPE in *triệu đồng* / millions VND).
- **Never use `price_per_m2_*` as a feature** — it is derived from `Price` and would leak the
  target. It is kept only as an audit/outlier-detection column.
- **Never feed raw Title/Description into the model** — listing text often contains the price.
  Instead extract controlled binary flags (e.g. `has_penthouse`, `has_so_hong`, project-name
  flags like `has_vinhomes`) via accent-stripped keyword matching.
- Cleaning is rule-based with an audit trail: each removal rule (`R1_…`, `R2_…`) records its
  match count and reason into the report; rules may overlap, so the final removed total is
  computed separately.
- `random_state=42` everywhere for reproducibility. `OneHotEncoder` uses
  `handle_unknown='ignore'` + `min_frequency` and has a try/except fallback for the
  `sparse_output`/`sparse` arg across sklearn versions.

## Conventions

- Vietnamese text handling: scripts define local `strip_accents`/`no_accent` + `normalize_*`
  helpers for keyword detection; CSVs are written with `encoding='utf-8-sig'`.
- Scripts include a "fallback" block that looks for input files next to the script if the
  expected `data/...` path is missing — useful when running ad-hoc in a notebook/Colab.
- `_improved.py` variants are the current versions for stages 1 and 2; prefer them over the
  plain `giai_doan_2_location_normalize.py`.
- `data/`, `reports/`, and generated CSVs are committed to the repo (this is a coursework/EDA
  project, not a deployable app), so regenerating them produces a reviewable diff.
