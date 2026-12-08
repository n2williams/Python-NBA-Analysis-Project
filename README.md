# NBA Top 10 End-of-Season Stat Projections (2026–27)

A Python data analysis project that pulls real NBA box-score game logs via `nba_api`, stores player records in immutable Python `namedtuple` structures, and uses **Bayesian shrinkage** to project end-of-season per-game averages.

![2026-27 NBA Scoring Projections](assets/ppg_projections.png)

## Methodology
Early-season hot and cold streaks can distort raw averages. To stabilize projections, this model blends each player's **2025–26 season baseline** with their **2026–27 game logs** using a weighted average:

\[\text{Projected Stat} = \frac{(K \times \text{Prior Avg}) + (N \times \text{Current Avg})}{K + N}\]

- **K = 20** (stabilization constant representing 20 games)
- **N** = number of games played in the 2026–27 season

## How Python Tuples Are Used
- **`namedtuple` (`GameLog`)**: Every box score is stored as an immutable `GameLog(season, date, matchup, minutes, pts, reb, ast, stl, blk)` record to guarantee data integrity during aggregation.
- **Tuple Unpacking**: Per-game averages and projections are returned as `(PTS, REB, AST)` tuples and unpacked directly into summary pipelines.

## Project Structure
```text
├── assets/                 # Saved projection charts
├── data/                   # Exported CSV projection tables
├── src/
│   └── fetch_and_model.py  # API ingestion, tuple definitions, and projection math
├── Top.10.player.Avgs.ipynb      # Interactive Jupyter notebook and visualizations
└── requirements.txt        # Python dependencies
```

## Setup & Usage
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
Open `Top.10.player.Avgs.ipynb` in JupyterLab and run all cells to refresh the data and regenerate the projections.
