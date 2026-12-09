"""Unit tests for basketball league resolution in the game-details path.

Regression: ACB games carry league_id 'EB1837315' (a valid ACB id) and the
basketballGameTotalInfo gameInfo omits league_name entirely. The detail handler
must still resolve the correct league name instead of falling back to "NBA".
"""
import asyncio

from server.services.sports.basketball import BasketballClient
from server.handlers.basketball import build_basketball_game_response


# Captured from the live API (basketballGameTotalInfo): gameInfo has league_id
# only, NO league_name. league_id 'EB1837315' is an ACB id NOT present as a
# value in basketball.json (which maps ACB -> 'EB181525').
ACB_TOTAL_INFO = {
    "gameInfo": {
        "game_id": "EB183731511892813",
        "season_id": "2025",
        "league_id": "EB1837315",
        "home_team_id": "H1",
        "home_team_name": "바르셀로나",
        "away_team_id": "A1",
        "away_team_name": "발렌시아",
        "match_date": "20260601",
        "game_status": "F",
        "lineup_type": "1",
    }
}


def _client_with_total_info(total_info):
    client = BasketballClient()

    async def _fake_total_info(game_id):
        return total_info

    client.get_total_info = _fake_total_info
    return client


class TestBasketballLeagueResolution:
    """League name resolution for the game-details widget."""

    def test_acb_variant_id_resolves_to_acb_not_nba(self):
        """ACB game (league_id=EB1837315, no league_name) -> 'ACB (스페인 농구)'."""
        client = _client_with_total_info(ACB_TOTAL_INFO)
        result = asyncio.run(
            build_basketball_game_response(client, "EB183731511892813")
        )
        assert result["league"] == "ACB (스페인 농구)"

    def test_name_map_covers_acb_variant_id(self):
        """The id->name map resolves the ACB variant id."""
        client = BasketballClient()
        assert client.get_league_name_map().get("EB1837315") == "ACB (스페인 농구)"

    def test_name_map_covers_nba_variant_ids(self):
        """Both NBA ids resolve to NBA."""
        client = BasketballClient()
        name_map = client.get_league_name_map()
        assert name_map.get("OT313") == "NBA"
        assert name_map.get("31") == "NBA"

    def test_unknown_league_id_is_neutral_not_nba(self):
        """Unresolved league_id yields a neutral value, never a wrong 'NBA'."""
        total_info = {
            "gameInfo": {
                **ACB_TOTAL_INFO["gameInfo"],
                "league_id": "ZZ_DOES_NOT_EXIST",
            }
        }
        client = _client_with_total_info(total_info)
        result = asyncio.run(
            build_basketball_game_response(client, "EB183731511892813")
        )
        assert result["league"] != "NBA"
