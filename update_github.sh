#!/bin/bash
cd /home/nero13/python-NBA-Analysis-Project || exit 1

# Run the projection & chart generator inside your virtual environment
.venv/bin/python src/update_pipeline.py

# Commit and push only if the CSV or chart actually changed
if [[ -n $(git status --porcelain data/top_10_projections.csv assets/ppg_projections.png) ]]; then
    git add data/top_10_projections.csv assets/ppg_projections.png
    git commit -m "Auto-update NBA projections ($(date +'%Y-%m-%d'))"
    git push origin main
fi
