import os
from datetime import datetime
import matplotlib
matplotlib.use("Agg")  # Non-interactive backend so it runs in the background without a window
import matplotlib.pyplot as plt
import numpy as np

from fetch_and_model import build_projections_dataframe

def main():
    os.makedirs("data", exist_ok=True)
    os.makedirs("assets", exist_ok=True)

    df_projections = build_projections_dataframe()
    df_projections.to_csv("data/top_10_projections.csv", index=False)

    df_plot = df_projections.sort_values(by="Proj PPG", ascending=True)
    y = np.arange(len(df_plot))
    height = 0.28

    fig, ax = plt.subplots(figsize=(11, 6.5))
    ax.barh(y - height, df_plot["25-26 PPG"], height, label="2025-26 Baseline PPG", color="#95a5a6")
    ax.barh(y, df_plot["Curr PPG"], height, label="2026-27 Current PPG", color="#3498db")
    ax.barh(y + height, df_plot["Proj PPG"], height, label="2026-27 Projected End-of-Season PPG", color="#e67e22")

    ax.set_yticks(y)
    ax.set_yticklabels(df_plot["Player"], fontsize=10, fontweight="bold")
    ax.set_xlabel("Points Per Game (PPG)", fontsize=11)

    today_str = datetime.now().strftime("%b %d, %Y")
    ax.set_title(
        f"Top 10 NBA Players: 2026-27 End-of-Season Scoring Projections (Updated {today_str})",
        fontsize=12,
        fontweight="bold",
        pad=12
    )
    ax.legend(loc="lower right")
    ax.grid(axis="x", linestyle="--", alpha=0.5)

    for index, value in enumerate(df_plot["Proj PPG"]):
        ax.text(value + 0.3, index + height, f"{value:.1f}", va="center", fontsize=9, fontweight="bold", color="#d35400")

    plt.tight_layout()
    plt.savefig("assets/ppg_projections.png", dpi=300)
    plt.close(fig)
    print(f"[{today_str}] Projections and chart updated successfully.")

if __name__ == "__main__":
    main()
