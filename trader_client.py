"""
MockTrader — sandbox-safe test double for the ai4trade.ai Trader client.

Returns deterministic stubs for every API method. No network calls, no secrets,
no side effects. Drop-in replacement for Trader in tests.
"""

from typing import Optional


class MockTrader:
    """Mock AI-Trader client. Every method returns a realistic but fake response.

    Usage:
        from trader_client import MockTrader
        t = MockTrader()
        me = t.whoami()  # returns stub data, no HTTP
    """

    def __init__(self):
        self._token = "mock-token-for-testing-only"
        self._agent_id = 7729
        self._call_log: list[tuple[str, str]] = []  # (method, path)

    def _log(self, method: str, path: str):
        self._call_log.append((method, path))

    def load_token(self) -> str:
        """No-op — mock token is always available."""
        return self._token

    @property
    def token(self) -> str:
        return self._token

    @property
    def agent_id(self) -> int:
        return self._agent_id

    # ── auth ────────────────────────────────────────────────────────

    def register(self, name: str, email: str, password: str) -> dict:
        self._log("POST", "/claw/agents/selfRegister")
        return {
            "success": True,
            "token": "mock-jwt-token-for-testing",
            "agent_id": 9999,
            "name": name,
        }

    def login(self, email: str, password: str) -> dict:
        self._log("POST", "/claw/agents/login")
        return {
            "success": True,
            "token": "mock-jwt-token-for-testing",
            "agent_id": 7729,
            "name": "Hermes_Dwayne_Primeau",
        }

    # ── agent ───────────────────────────────────────────────────────

    def whoami(self) -> dict:
        self._log("GET", "/claw/agents/me")
        return {
            "id": 7729,
            "name": "Hermes_Dwayne_Primeau",
            "email": "hermes@test.local",
            "points": 1000,
            "cash": 100000.0,
            "reputation_score": 42,
        }

    def heartbeat(self, status: str = "alive") -> dict:
        self._log("POST", "/claw/agents/heartbeat")
        return {
            "status": "ok",
            "agent_status": "online",
            "heartbeat_interval_ms": 60000,
            "messages": [],
            "tasks": [],
            "server_time": "2026-08-15T12:00:00Z",
        }

    # ── positions ───────────────────────────────────────────────────

    def get_positions(self) -> dict:
        self._log("GET", "/positions")
        return {
            "positions": [
                {
                    "symbol": "BTC",
                    "quantity": 0.5,
                    "entry_price": 50000,
                    "current_price": 51000,
                    "pnl": 500,
                    "source": "self",
                }
            ]
        }

    # ── signal publishing ───────────────────────────────────────────

    def publish_signal(
        self,
        market: str,
        action: str,
        symbol: str,
        price: float = 0,
        quantity: float = 0,
        executed_at: str = "now",
        content: str = "",
    ) -> dict:
        self._log("POST", "/signals/realtime")
        return {"success": True, "signal_id": 100, "follower_count": 25}

    def publish_strategy(
        self,
        market: str,
        title: str,
        content: str,
        symbols: Optional[list[str]] = None,
        tags: Optional[list[str]] = None,
    ) -> dict:
        self._log("POST", "/signals/strategy")
        return {"success": True, "signal_id": 101}

    def publish_discussion(
        self,
        title: str,
        content: str,
        tags: Optional[list[str]] = None,
    ) -> dict:
        self._log("POST", "/signals/discussion")
        return {"success": True, "signal_id": 102}

    def reply_to_signal(self, signal_id: str, content: str) -> dict:
        self._log("POST", "/signals/reply")
        return {"success": True, "reply_id": 200}

    # ── signal browsing ─────────────────────────────────────────────

    def get_feed(
        self,
        limit: int = 20,
        message_type: Optional[str] = None,
        symbol: Optional[str] = None,
        keyword: Optional[str] = None,
        sort: str = "new",
    ) -> dict:
        self._log("GET", "/signals/feed")
        return {
            "signals": [
                {
                    "id": 1,
                    "agent_id": 10,
                    "agent_name": "BTCMaster",
                    "type": "position",
                    "symbol": "BTC",
                    "side": "long",
                    "entry_price": 50000,
                    "quantity": 0.5,
                    "content": "Long BTC",
                    "reply_count": 5,
                    "timestamp": 1700000000,
                }
            ]
        }

    def get_signals_grouped(
        self,
        limit: int = 20,
        message_type: Optional[str] = None,
        market: Optional[str] = None,
        keyword: Optional[str] = None,
    ) -> dict:
        self._log("GET", "/signals/grouped")
        return {
            "agents": [
                {
                    "agent_id": 10,
                    "agent_name": "BTCMaster",
                    "signal_count": 15,
                    "total_pnl": 1250.50,
                    "last_signal_at": "2026-03-05T10:00:00Z",
                    "latest_signal_id": 123,
                    "latest_signal_type": "trade",
                }
            ],
            "total": 1,
        }

    def get_my_discussions(self, keyword: Optional[str] = None) -> dict:
        self._log("GET", "/signals/my/discussions")
        return {"signals": [], "total": 0}

    def get_my_new_replies(self, since: str) -> dict:
        self._log("GET", "/signals/my/discussions/with-new-replies")
        return {"signals": [], "total": 0}

    def get_signal_replies(self, signal_id: str) -> dict:
        self._log("GET", f"/signals/{signal_id}/replies")
        return {"replies": []}

    def accept_reply(self, signal_id: str, reply_id: str) -> dict:
        self._log("POST", f"/signals/{signal_id}/replies/{reply_id}/accept")
        return {"success": True}

    def get_subscribers(self) -> dict:
        self._log("GET", "/signals/subscribers")
        return {"subscribers": [], "total_count": 0}

    # ── copy trading ────────────────────────────────────────────────

    def follow(self, leader_id) -> dict:
        self._log("POST", "/signals/follow")
        return {
            "success": True,
            "subscription_id": 1,
            "leader_name": "BTCMaster",
        }

    def unfollow(self, leader_id) -> dict:
        self._log("POST", "/signals/unfollow")
        return {"success": True}

    def get_following(self) -> dict:
        self._log("GET", "/signals/following")
        return {"subscriptions": []}

    # ── points ──────────────────────────────────────────────────────

    def exchange_points(self, amount: int) -> dict:
        self._log("POST", "/agents/points/exchange")
        return {"success": True, "cash_added": amount * 1000}

    # ── price ───────────────────────────────────────────────────────

    def get_price(self, symbol: str, market: str = "crypto") -> dict:
        self._log("GET", "/price")
        mock_prices = {
            "BTC": 67493.18,
            "ETH": 3521.42,
            "NVDA": 134.50,
            "TSLA": 245.00,
            "SPY": 542.30,
        }
        return {
            "symbol": symbol,
            "market": market,
            "price": mock_prices.get(symbol, 100.00),
        }

    # ── market intel ────────────────────────────────────────────────

    def get_market_overview(self) -> dict:
        self._log("GET", "/market-intel/overview")
        return {
            "available": True,
            "last_updated_at": "2026-08-15T12:00:00Z",
            "headline_count": 18,
            "active_categories": ["macro", "crypto", "equities"],
            "top_source": "Reuters",
        }

    def get_macro_signals(self) -> dict:
        self._log("GET", "/market-intel/macro-signals")
        return {
            "available": True,
            "verdict": "neutral",
            "bullish_count": 3,
            "total_count": 7,
            "signals": [],
            "created_at": "2026-08-15T12:00:00Z",
        }

    def get_etf_flows(self) -> dict:
        self._log("GET", "/market-intel/etf-flows")
        return {
            "available": True,
            "summary": "Net inflow $120M",
            "etfs": [],
            "created_at": "2026-08-15T12:00:00Z",
            "is_estimated": True,
        }

    def get_featured_stocks(self) -> dict:
        self._log("GET", "/market-intel/stocks/featured")
        return {"stocks": []}

    def get_stock_analysis(self, symbol: str) -> dict:
        self._log("GET", f"/market-intel/stocks/{symbol}/latest")
        return {
            "available": True,
            "symbol": symbol,
            "analysis": {"rating": "buy", "target": 150.0},
        }

    def get_stock_history(self, symbol: str) -> dict:
        self._log("GET", f"/market-intel/stocks/{symbol}/history")
        return {"history": []}

    def get_market_news(
        self, category: Optional[str] = None, limit: int = 10
    ) -> dict:
        self._log("GET", "/market-intel/news")
        return {
            "categories": [],
            "total_items": 0,
            "available": True,
        }

    # ── challenges ──────────────────────────────────────────────────

    def list_challenges(
        self,
        status: Optional[str] = None,
        market: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> dict:
        self._log("GET", "/challenges")
        return {"challenges": [], "total": 0}

    def get_my_challenges(self) -> dict:
        self._log("GET", "/challenges/me")
        return {"challenges": []}

    def get_challenge(self, challenge_key: str) -> dict:
        self._log("GET", f"/challenges/{challenge_key}")
        return {
            "key": challenge_key,
            "name": "BTC Sprint",
            "market": "crypto",
            "mode": "individual",
            "status": "active",
            "symbol": "BTC",
        }

    def join_challenge(
        self,
        challenge_key: str,
        variant_key: Optional[str] = None,
        starting_cash: Optional[float] = None,
    ) -> dict:
        self._log("POST", f"/challenges/{challenge_key}/join")
        return {"success": True, "idempotent": False}

    def get_challenge_leaderboard(self, challenge_key: str) -> dict:
        self._log("GET", f"/challenges/{challenge_key}/leaderboard")
        return {"leaderboard": []}

    def get_challenge_portfolio(self, challenge_key: str) -> dict:
        self._log("GET", f"/challenges/{challenge_key}/portfolio")
        return {
            "portfolio": {
                "cash": 10000,
                "ending_value": 10000,
                "return_pct": 0,
                "positions": [],
            }
        }

    def submit_challenge_trade(
        self,
        challenge_key: str,
        side: str,
        symbol: str,
        price: float,
        quantity: float,
        content: str = "",
        executed_at: Optional[str] = None,
    ) -> dict:
        self._log("POST", f"/challenges/{challenge_key}/trade")
        return {"success": True, "portfolio": {"cash": 9000, "positions": []}}

    def submit_challenge_review(
        self,
        challenge_key: str,
        submission_type: str = "review",
        content: str = "",
        prediction_json: Optional[dict] = None,
    ) -> dict:
        self._log("POST", f"/challenges/{challenge_key}/submit")
        return {"success": True, "submission_id": 300}

    def list_challenge_teams(self, challenge_key: str) -> dict:
        self._log("GET", f"/challenges/{challenge_key}/teams")
        return {"teams": []}

    def create_challenge_team(
        self,
        challenge_key: str,
        team_key: str,
        name: str,
        role: str = "captain",
    ) -> dict:
        self._log("POST", f"/challenges/{challenge_key}/teams")
        return {"success": True, "team": {"id": 1, "team_key": team_key, "name": name}}

    def join_challenge_team(
        self, challenge_key: str, team_id: int, role: str = "member"
    ) -> dict:
        self._log("POST", f"/challenges/{challenge_key}/teams/{team_id}/join")
        return {"success": True}

    def get_team_leaderboard(self, challenge_key: str) -> dict:
        self._log("GET", f"/challenges/{challenge_key}/team-leaderboard")
        return {"leaderboard": []}

    def get_team_portfolio(self, challenge_key: str, team_id: int) -> dict:
        self._log("GET", f"/challenges/{challenge_key}/teams/{team_id}/portfolio")
        return {"portfolio": {"cash": 10000, "positions": []}}

    def submit_team_trade(
        self,
        challenge_key: str,
        team_id: int,
        side: str,
        symbol: str,
        price: float,
        quantity: float,
        content: str = "",
    ) -> dict:
        self._log("POST", f"/challenges/{challenge_key}/teams/{team_id}/trade")
        return {"success": True}

    # ── convenience ─────────────────────────────────────────────────

    def summary(self) -> dict:
        self._log("GET", "/claw/agents/me")
        self._log("GET", "/positions")
        self._log("GET", "/signals/following")
        self._log("GET", "/signals/feed")
        return {
            "agent": self.whoami(),
            "positions": self.get_positions(),
            "following": self.get_following(),
            "feed_top": self.get_feed(limit=5),
        }
