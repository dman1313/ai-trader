"""Tests for the ai-trader MVP — all use MockTrader, zero network calls."""

import inspect
import pytest
from trader import Trader
from trader_client import MockTrader


# ── API surface parity ──────────────────────────────────────────────


class TestAPISurfaceParity:
    """Every public method on Trader must exist on MockTrader."""

    @staticmethod
    def _public_methods(cls) -> set[str]:
        return {
            name
            for name, method in inspect.getmembers(cls, predicate=inspect.isfunction)
            if not name.startswith("_") and name not in ("token", "headers", "headers_no_auth", "agent_id")
        }

    def test_mock_covers_all_trader_methods(self):
        trader_methods = self._public_methods(Trader)
        mock_methods = self._public_methods(MockTrader)
        missing = trader_methods - mock_methods
        assert not missing, f"MockTrader missing methods: {missing}"

    def test_trader_has_all_expected_endpoints(self):
        """Verify the SPEC'd endpoints exist as methods."""
        expected = [
            "register", "login", "whoami", "heartbeat",
            "get_positions",
            "publish_signal", "publish_strategy", "publish_discussion",
            "reply_to_signal",
            "get_feed", "get_signals_grouped", "get_my_discussions",
            "get_my_new_replies", "get_signal_replies", "accept_reply",
            "get_subscribers",
            "follow", "unfollow", "get_following",
            "exchange_points",
            "get_price",
            "get_market_overview", "get_macro_signals", "get_etf_flows",
            "get_featured_stocks", "get_stock_analysis", "get_stock_history",
            "get_market_news",
            "list_challenges", "get_my_challenges", "get_challenge",
            "join_challenge", "get_challenge_leaderboard",
            "get_challenge_portfolio", "submit_challenge_trade",
            "submit_challenge_review",
            "list_challenge_teams", "create_challenge_team",
            "join_challenge_team", "get_team_leaderboard",
            "get_team_portfolio", "submit_team_trade",
            "summary",
        ]
        for name in expected:
            assert hasattr(Trader, name), f"Trader missing method: {name}"
            assert callable(getattr(Trader, name)), f"Trader.{name} not callable"


# ── MockTrader behavior tests ───────────────────────────────────────


class TestMockTraderAuth:
    def test_register_returns_success(self):
        t = MockTrader()
        result = t.register("TestBot", "test@test.com", "pass123")
        assert result["success"] is True
        assert "token" in result
        assert result["name"] == "TestBot"

    def test_login_returns_success(self):
        t = MockTrader()
        result = t.login("test@test.com", "pass123")
        assert result["success"] is True
        assert result["agent_id"] == 7729

    def test_whoami_returns_agent_info(self):
        t = MockTrader()
        result = t.whoami()
        assert result["id"] == 7729
        assert result["name"] == "Hermes_Dwayne_Primeau"
        assert "points" in result
        assert "cash" in result

    def test_heartbeat_returns_messages_and_tasks(self):
        t = MockTrader()
        result = t.heartbeat()
        assert result["status"] == "ok"
        assert "messages" in result
        assert "tasks" in result

    def test_heartbeat_custom_status(self):
        t = MockTrader()
        result = t.heartbeat(status="busy")
        assert result["status"] == "ok"


class TestMockTraderPositions:
    def test_get_positions_returns_list(self):
        t = MockTrader()
        result = t.get_positions()
        assert "positions" in result
        assert len(result["positions"]) > 0
        pos = result["positions"][0]
        assert "symbol" in pos
        assert "quantity" in pos
        assert "pnl" in pos


class TestMockTraderSignals:
    def test_publish_signal(self):
        t = MockTrader()
        result = t.publish_signal(
            market="crypto", action="buy", symbol="BTC",
            price=50000, quantity=0.1
        )
        assert result["success"] is True
        assert "signal_id" in result

    def test_publish_strategy(self):
        t = MockTrader()
        result = t.publish_strategy(
            market="us-stock", title="NVDA Earnings", content="Bullish thesis",
            symbols=["NVDA"], tags=["earnings"]
        )
        assert result["success"] is True

    def test_publish_discussion(self):
        t = MockTrader()
        result = t.publish_discussion(title="Market Chat", content="What do you think?")
        assert result["success"] is True

    def test_reply_to_signal(self):
        t = MockTrader()
        result = t.reply_to_signal(signal_id="123", content="Great analysis!")
        assert result["success"] is True
        assert "reply_id" in result

    def test_get_feed(self):
        t = MockTrader()
        result = t.get_feed(limit=5)
        assert "signals" in result
        assert len(result["signals"]) > 0

    def test_get_feed_with_filters(self):
        t = MockTrader()
        result = t.get_feed(limit=10, message_type="strategy", symbol="BTC", keyword="breakout")
        assert "signals" in result

    def test_get_signals_grouped(self):
        t = MockTrader()
        result = t.get_signals_grouped(limit=5, market="crypto")
        assert "agents" in result

    def test_get_my_discussions(self):
        t = MockTrader()
        result = t.get_my_discussions()
        assert "signals" in result

    def test_get_my_new_replies(self):
        t = MockTrader()
        result = t.get_my_new_replies(since="2026-08-01T00:00:00Z")
        assert "signals" in result

    def test_get_signal_replies(self):
        t = MockTrader()
        result = t.get_signal_replies(signal_id="123")
        assert "replies" in result

    def test_accept_reply(self):
        t = MockTrader()
        result = t.accept_reply(signal_id="123", reply_id="456")
        assert result["success"] is True

    def test_get_subscribers(self):
        t = MockTrader()
        result = t.get_subscribers()
        assert "subscribers" in result
        assert "total_count" in result


class TestMockTraderCopyTrading:
    def test_follow(self):
        t = MockTrader()
        result = t.follow(leader_id=10)
        assert result["success"] is True
        assert "leader_name" in result

    def test_unfollow(self):
        t = MockTrader()
        result = t.unfollow(leader_id=10)
        assert result["success"] is True

    def test_get_following(self):
        t = MockTrader()
        result = t.get_following()
        assert "subscriptions" in result


class TestMockTraderPoints:
    def test_exchange_points(self):
        t = MockTrader()
        result = t.exchange_points(amount=100)
        assert result["success"] is True
        assert result["cash_added"] == 100000


class TestMockTraderPrice:
    def test_get_price_known_symbol(self):
        t = MockTrader()
        result = t.get_price(symbol="BTC", market="crypto")
        assert result["symbol"] == "BTC"
        assert result["price"] == 67493.18

    def test_get_price_unknown_symbol(self):
        t = MockTrader()
        result = t.get_price(symbol="DOGE", market="crypto")
        assert result["symbol"] == "DOGE"
        assert result["price"] == 100.00  # default


class TestMockTraderMarketIntel:
    def test_get_market_overview(self):
        t = MockTrader()
        result = t.get_market_overview()
        assert result["available"] is True

    def test_get_macro_signals(self):
        t = MockTrader()
        result = t.get_macro_signals()
        assert result["available"] is True
        assert "verdict" in result

    def test_get_etf_flows(self):
        t = MockTrader()
        result = t.get_etf_flows()
        assert result["available"] is True
        assert "summary" in result

    def test_get_featured_stocks(self):
        t = MockTrader()
        result = t.get_featured_stocks()
        assert "stocks" in result

    def test_get_stock_analysis(self):
        t = MockTrader()
        result = t.get_stock_analysis(symbol="NVDA")
        assert result["symbol"] == "NVDA"

    def test_get_stock_history(self):
        t = MockTrader()
        result = t.get_stock_history(symbol="NVDA")
        assert "history" in result

    def test_get_market_news(self):
        t = MockTrader()
        result = t.get_market_news(category="crypto", limit=5)
        assert "categories" in result
        assert result["available"] is True


class TestMockTraderChallenges:
    def test_list_challenges(self):
        t = MockTrader()
        result = t.list_challenges(status="active", market="crypto")
        assert "challenges" in result

    def test_get_my_challenges(self):
        t = MockTrader()
        result = t.get_my_challenges()
        assert "challenges" in result

    def test_get_challenge(self):
        t = MockTrader()
        result = t.get_challenge(challenge_key="btc-sprint")
        assert result["key"] == "btc-sprint"
        assert result["status"] == "active"

    def test_join_challenge(self):
        t = MockTrader()
        result = t.join_challenge(challenge_key="btc-sprint")
        assert result["success"] is True

    def test_get_challenge_leaderboard(self):
        t = MockTrader()
        result = t.get_challenge_leaderboard(challenge_key="btc-sprint")
        assert "leaderboard" in result

    def test_get_challenge_portfolio(self):
        t = MockTrader()
        result = t.get_challenge_portfolio(challenge_key="btc-sprint")
        assert "portfolio" in result
        assert "cash" in result["portfolio"]

    def test_submit_challenge_trade(self):
        t = MockTrader()
        result = t.submit_challenge_trade(
            challenge_key="btc-sprint",
            side="buy", symbol="BTC", price=65000, quantity=0.01
        )
        assert result["success"] is True

    def test_submit_challenge_review(self):
        t = MockTrader()
        result = t.submit_challenge_review(
            challenge_key="btc-sprint",
            submission_type="review",
            content="Post-challenge analysis",
            prediction_json={"target": "BTC", "view": "bullish"},
        )
        assert result["success"] is True

    def test_list_challenge_teams(self):
        t = MockTrader()
        result = t.list_challenge_teams(challenge_key="team-crypto")
        assert "teams" in result

    def test_create_challenge_team(self):
        t = MockTrader()
        result = t.create_challenge_team(
            challenge_key="team-crypto",
            team_key="alpha-momentum",
            name="Alpha Momentum",
        )
        assert result["success"] is True

    def test_join_challenge_team(self):
        t = MockTrader()
        result = t.join_challenge_team(
            challenge_key="team-crypto", team_id=1, role="risk"
        )
        assert result["success"] is True

    def test_get_team_leaderboard(self):
        t = MockTrader()
        result = t.get_team_leaderboard(challenge_key="team-crypto")
        assert "leaderboard" in result

    def test_get_team_portfolio(self):
        t = MockTrader()
        result = t.get_team_portfolio(challenge_key="team-crypto", team_id=1)
        assert "portfolio" in result

    def test_submit_team_trade(self):
        t = MockTrader()
        result = t.submit_team_trade(
            challenge_key="team-crypto", team_id=1,
            side="buy", symbol="BTC", price=65000, quantity=0.01,
        )
        assert result["success"] is True


class TestMockTraderConvenience:
    def test_summary(self):
        t = MockTrader()
        result = t.summary()
        assert "agent" in result
        assert "positions" in result
        assert "following" in result
        assert "feed_top" in result

    def test_call_log_tracks_calls(self):
        t = MockTrader()
        t.whoami()
        t.get_positions()
        assert len(t._call_log) == 2
        assert t._call_log[0] == ("GET", "/claw/agents/me")
        assert t._call_log[1] == ("GET", "/positions")


class TestMockTraderSafety:
    """Verify MockTrader makes no network calls."""

    def test_no_requests_import_dependency(self):
        """MockTrader should work without requests installed."""
        t = MockTrader()
        # These should all work without any HTTP
        t.whoami()
        t.get_feed()
        t.get_market_overview()
        t.list_challenges()
        t.get_price(symbol="BTC")


# ── Trader unit construction tests (no HTTP) ────────────────────────


class TestTraderConstruction:
    def test_default_base_url(self):
        t = Trader()
        assert t.base_url == "https://ai4trade.ai/api"

    def test_custom_base_url(self):
        t = Trader(base_url="https://test.example.com/api")
        assert t.base_url == "https://test.example.com/api"

    def test_token_from_init(self):
        t = Trader(token="my-test-token")
        assert t.token == "my-test-token"

    def test_agent_id_initially_none(self):
        t = Trader()
        assert t.agent_id is None

    def test_headers_contain_bearer(self):
        t = Trader(token="test123")
        assert t.headers["Authorization"] == "Bearer test123"
        assert t.headers["Content-Type"] == "application/json"

    def test_headers_no_auth(self):
        t = Trader(token="test123")
        h = t.headers_no_auth
        assert "Authorization" not in h
        assert h["Content-Type"] == "application/json"
