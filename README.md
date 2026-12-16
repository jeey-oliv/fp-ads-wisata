# Jelajah Yuk! — Tourism Dashboard

Interactive Streamlit dashboard built from TripAdvisor review data for **30 attractions in Bali, Malang and Yogyakarta**
(52,930 review transactions, 2013–2022), following the *Final Project Blueprint — TripAdvisor Tourism Dashboard*.

## Rooms

```text
Lobby  ── choose who you are, plus a quick look at the data
 ├─ Owner room    (plain language, no statistics jargon)
 │    Who visits? · My place · Who is happiest? · When to promote · How do I compare? · Action plan (downloadable)
 ├─ Visitor room  (plain language)
 │    Find my place (recommend + surprise me) · Where next? · Compare places
 └─ The Kitchen   (for the statistics team)
      Descriptive statistics · Hypothesis tests · Regression models · Clustering · Recommendation models · Data & methods
```

The statistical work (tests, odds ratios, IRR, clusters, models) lives in the Kitchen; the Owner and Visitor rooms
translate it into simple scorecards, month calendars and to-do lists.

## Repository structure

```text
JelajahYuk/
├── app.py
├── scene.py                      # animated cartoon header (tourist, plane, palm trees)
├── requirements.txt
├── README.md
├── .streamlit/
│   └── config.toml               # pastel yellow/blue theme (hidden folder: upload it too!)
├── scripts/
│   └── prepare_extra_data.py     # builds the extra summary CSVs from dataset_bersih.xlsx
└── data/                         # ~30 CSV files (all required)
```

The dashboard only reads CSV files — **no model is trained at runtime**, and the large `.pkl` files are not needed.
The notebook (`.ipynb`) is unchanged.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Rebuild the extra tables (optional)

```bash
pip install pandas numpy scipy scikit-learn openpyxl
python scripts/prepare_extra_data.py path/to/dataset_bersih.xlsx
```

## Deploy to Streamlit Community Cloud

1. Push the whole folder (including `.streamlit/`, `scene.py` and `data/`) to a public GitHub repository.
2. On Streamlit Community Cloud create a new app from that repository.
3. Set **Main file path** to `app.py` and click **Deploy**.

## Notes and limitations

- Counts are **TripAdvisor review transactions**, not total visitors; only reviewers are represented.
- Data covers **2013–October 2022**; month patterns pool several years (including the 2020–2021 pandemic drop),
  so they are patterns within the observation period, not guaranteed annual seasons.
- No price, facility, review text, transport, demographic, revenue or marketing-cost data: owner advice focuses on
  visitor segments, origin markets, timing and experience quality.
- Only 30 attractions, so the 2 clusters are a **descriptive segmentation**.
- Ratings pile up at 4–5, so the **5-star share** is the satisfaction signal (blueprint's binary fallback).
- The "chance you'll love it" model has a modest hold-out ROC-AUC (≈ 0.64): a rough guide only.
- Collaborative filtering (optional component B) is not included.
