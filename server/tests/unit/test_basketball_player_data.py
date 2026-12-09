"""Unit tests for basketball player row mapping.

Regression: the live API (basketballGameTotalInfo lineup) can return
"player_name": null for bench players (seen: NBA game OT2026313111127,
player OT317303). dict.get(key, default) returns None when the key exists
with a null value, which made the widget's Zod schema (name: z.string())
fail with "homeTeam.players.16.name: Expected string, received null".
"""
from server.handlers.basketball import _build_basketball_player_data


# Captured from the live API (trimmed to the fields the mapper reads).
NULL_NAME_ROW = {
  "player_id": "OT317303",
  "player_name": None,
  "pos_no": "5",
  "position": "Sub",
  "back_no": "5",
  "player_time": "00:00",
  "fgm_cn": "0",
  "fga": "0",
  "pgm3_cn": "0",
  "pga3": "0",
  "tot_pts": "0",
  "treb_cn": "0",
  "assist_cn": "0",
}


def test_null_player_name_falls_back_to_string() -> None:
  data = _build_basketball_player_data(NULL_NAME_ROW)
  assert isinstance(data["name"], str)
  assert data["name"] == "Unknown"


def test_null_position_falls_back_to_string() -> None:
  row = {**NULL_NAME_ROW, "position": None, "pos_sc": None}
  data = _build_basketball_player_data(row)
  assert data["position"] == "-"


def test_present_values_are_kept() -> None:
  row = {**NULL_NAME_ROW, "player_name": "자 모란트", "position": "PG"}
  data = _build_basketball_player_data(row)
  assert data["name"] == "자 모란트"
  assert data["position"] == "PG"
