import time
from collections import namedtuple
import pandas as pd
from nba_api.stats.static import players
from nba_api.stats.endpoints import playergamelog

GameLog = namedtuple(
    "GameLog",
    ["season", "date", "matchup", "minutes", "pts", "reb", "ast", "stl", "blk"]
)

TOP_10_PLAYERS = (
    "Nikola Jokic",
    "Shai Gilgeous-Alexander",
    "Luka Doncic",
    "Giannis Antetokounmpo",
    "Jayson Tatum",
    "Victor Wembanyama",
    "Anthony Edwards",
    "Kevin Durant",
    "Donovan Mitchell",
    "Jalen Brunson",
)

def get_player_id(full_name: str) -> int:
    matches = players.find_players_by_full_name(full_name)
    if not matches:
        raise ValueError(f"Player not found: {full_name}")
    return matches[0]["id"]

def fetch_season_logs(player_id: int, season: str) -> list[GameLog]:
    time.sleep(0.7)
    log_endpoint = playergamelog.PlayerGameLog(player_id=player_id, season=season)
    df = log_endpoint.get_data_frames()[0]

    logs = []
    for _, row in df.iterrows():
        logs.append(
            GameLog(
                season=season,
                date=row["GAME_DATE"],
                matchup=row["MATCHUP"],
                minutes=float(row["MIN"]),
                pts=int(row["PTS"]),
                reb=int(row["REB"]),
                ast=int(row["AST"]),
                stl=int(row["STL"]),
                blk=int(row["BLK"]),
            )
        )
    return logs

def compute_averages(logs: list[GameLog]) -> tuple[float, float, float]:
    n = len(logs)
    if n == 0:
        return (0.0, 0.0, 0.0)
    pts = sum(g.pts for g in logs) / n
    reb = sum(g.reb for g in logs) / n
    ast = sum(g.ast for g in logs) / n
    return (pts, reb, ast)

def project_end_of_season(
    prior_logs: list[GameLog],
    current_logs: list[GameLog],
    k_games: int = 20
) -> tuple[float, float, float]:
    prior_pts, prior_reb, prior_ast = compute_averages(prior_logs)
    n = len(current_logs)

    if n == 0:
        return (round(prior_pts, 1), round(prior_reb, 1), round(prior_ast, 1))
    if not prior_logs:
        curr_pts, curr_reb, curr_ast = compute_averages(current_logs)
        return (round(curr_pts, 1), round(curr_reb, 1), round(curr_ast, 1))

    curr_pts, curr_reb, curr_ast = compute_averages(current_logs)

    proj_pts = ((k_games * prior_pts) + (n * curr_pts)) / (k_games + n)
    proj_reb = ((k_games * prior_reb) + (n * curr_reb)) / (k_games + n)
    proj_ast = ((k_games * prior_ast) + (n * curr_ast)) / (k_games + n)

    return (round(proj_pts, 1), round(proj_reb, 1), round(proj_ast, 1))

def build_projections_dataframe(
    player_names: tuple[str, ...] = TOP_10_PLAYERS,
    prior_season: str = "2025-26",
    current_season: str = "2026-27",
    k_games: int = 20
) -> pd.DataFrame:
    results = []

    for name in player_names:
        print(f"Fetching data for {name}...")
        pid = get_player_id(name)
        prior_logs = fetch_season_logs(pid, prior_season)
        current_logs = fetch_season_logs(pid, current_season)

        prior_pts, prior_reb, prior_ast = compute_averages(prior_logs)
        curr_pts, curr_reb, curr_ast = compute_averages(current_logs)
        proj_pts, proj_reb, proj_ast = project_end_of_season(
            prior_logs, current_logs, k_games=k_games
        )

        results.append({
            "Player": name,
            "GP (26-27)": len(current_logs),
            "25-26 PPG": round(prior_pts, 1),
            "Curr PPG": round(curr_pts, 1),
            "Proj PPG": proj_pts,
            "Proj RPG": proj_reb,
            "Proj APG": proj_ast,
        })

    df = pd.DataFrame(results).sort_values(by="Proj PPG", ascending=False).reset_index(drop=True)
    return df
