import polars as pl

from power_rankings.all_time import aggregate_summaries


def _row(team: str, *, max_score: float, wins: int, losses: int, pf: float) -> dict[str, object]:
    games = wins + losses
    pct = wins / games
    return {
        "team": team,
        "W": wins,
        "T": 0,
        "L": losses,
        "Pct": pct,
        "actual_wins": wins,
        "actual_losses": losses,
        "actual_ties": 0,
        "Exp_numeric": pct * games,
        "games_played": games,
        "Luck": wins - (pct * games),
        "PF": pf,
        "PA": pf,
        "Max": max_score,
        "Min": 50.0,
        "Top1": 0,
        "Bot1": 0,
        "Faced-Bot1": 0,
        "Top3": 0,
        "Bot3": 0,
    }


def test_aggregate_summaries_uses_all_time_high_score():
    year1 = pl.DataFrame(
        [
            _row("A", max_score=150.0, wins=8, losses=5, pf=1400.0),
            _row("B", max_score=160.0, wins=6, losses=7, pf=1300.0),
        ]
    )
    year2 = pl.DataFrame(
        [
            _row("A", max_score=180.4, wins=10, losses=4, pf=1500.0),
            _row("B", max_score=140.0, wins=5, losses=9, pf=1200.0),
            _row("C", max_score=200.0, wins=7, losses=7, pf=1450.0),
        ]
    )

    result = aggregate_summaries([year1, year2], latest_names={"A": "Alpha"})

    assert "Max" in result.columns
    rows = {row["team"]: row for row in result.iter_rows(named=True)}
    assert rows["Alpha"]["Max"] == 180.4
    assert rows["B"]["Max"] == 160.0
    assert rows["C"]["Max"] == 200.0
    assert rows["Alpha"]["W"] == 18
    assert rows["Alpha"]["PF"] == 2900.0
    assert result["team"].to_list() == ["Alpha", "C", "B"]
