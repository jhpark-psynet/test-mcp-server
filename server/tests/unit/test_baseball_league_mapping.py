"""Unit tests for baseball league resolution in the game-details path.

Same class of bug as basketball: a single league has multiple league_ids
(e.g. MLB -> EB16225 / OT17 / 13) but baseball.json maps only one id per league.
When the detail API returns a variant id without league_name, the handler must
still resolve the correct name instead of the hardcoded 'KBO리그' fallback.
"""
import asyncio

from server.services.sports.baseball import BaseballClient
from server.handlers.baseball import build_baseball_game_response


# Minimal totalInfo with an MLB variant id ('13') and no league_name.
MLB_TOTAL_INFO = {
    "gameInfo": {
        "game_id": "MLB_TEST_1",
        "league_id": "13",
        "home_team_id": "H1",
        "home_team_name": "다저스",
        "away_team_id": "A1",
        "away_team_name": "양키스",
        "match_date": "20260601",
        "game_status": "F",
    }
}


def _client_with_total_info(total_info):
    client = BaseballClient()

    async def _fake(game_id):
        return total_info

    client.get_game_total_info = _fake
    return client


class TestBaseballLeagueResolution:
    def test_mlb_variant_id_resolves_to_mlb_not_kbo(self):
        client = _client_with_total_info(MLB_TOTAL_INFO)
        result = asyncio.run(build_baseball_game_response(client, "MLB_TEST_1"))
        assert result["league"] == "MLB"

    def test_name_map_covers_mlb_variant_ids(self):
        name_map = BaseballClient().get_league_name_map()
        assert name_map.get("13") == "MLB"
        assert name_map.get("EB16225") == "MLB"
        assert name_map.get("OT17") == "MLB"

    def test_curated_config_wins_on_conflicting_id(self):
        """ID 12 is KBO 퓨처스리그 per baseball.json (curated), not the doc's NPB."""
        assert BaseballClient().get_league_name_map().get("12") == "KBO 퓨처스리그"

    def test_unknown_league_id_is_neutral_not_kbo(self):
        total_info = {"gameInfo": {**MLB_TOTAL_INFO["gameInfo"], "league_id": "ZZ_NOPE"}}
        client = _client_with_total_info(total_info)
        result = asyncio.run(build_baseball_game_response(client, "MLB_TEST_1"))
        assert result["league"] != "KBO리그"
