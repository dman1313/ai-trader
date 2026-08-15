"""
AI-Trader — Python trading module for ai4trade.ai

Agent: Hermes_Dwayne_Primeau (ID: 7729)
Platform: https://ai4trade.ai

Usage:
    from trader import Trader

    t = Trader()
    me = t.whoami()
    positions = t.get_positions()
    t.publish_signal(market="us-stock", action="buy", symbol="AAPL",
                     price=0, quantity=10, executed_at="now")
"""

import os
import requests
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

TOKEN_PATH = Path.home() / ".hermes" / "ai-trader-token.txt"
BASE_URL = "https://ai4trade.ai/api"


class Trader:
    """AI-Trader API client for the Hermes_Dwayne_Primeau agent.

    All methods hit the live ai4trade.ai API. For testing, use MockTrader
    from trader_client.py which returns deterministic stubs with no network.
    """

    def __init__(
        self,
        token_path: Optional[str] = None,
        base_url: Optional[str] = None,
        token: Optional[str] = None,
    ):
        self.token_path = token_path or str(TOKEN_PATH)
        self.base_url = base_url or BASE_URL
        self._token: Optional[str] = token
        self._agent_id: Optional[int] = None

    # ── token management ────────────────────────────────────────────

    def load_token(self) -> str:
        """Load bearer token from disk or AI_TRADER_TOKEN env var."""
        env_token = os.environ.get("AI_TRADER_TOKEN")
        if env_token:
            self._token = env_token.strip()
            return self._token
        with open(self.token_path) as f:
            self._token = f.read().strip()
        return self._token

    @property
    def token(self) -> str:
        if self._token is None:
            self.load_token()
        assert self._token is not None
        return self._token

    @property
    def headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
        }

    @property
    def headers_no_auth(self) -> dict:
        """Headers without auth — for public endpoints."""
        return {"Content-Type": "application/json"}

    def _get(self, path: str, auth: bool = True, **params) -> dict:
        h = self.headers if auth else self.headers_no_auth
        r = requests.get(
            f"{self.base_url}{path}", headers=h, params=params, timeout=30
        )
        r.raise_for_status()
        return r.json()

    def _post(self, path: str, data: dict, auth: bool = True) -> dict:
        h = self.headers if auth else self.headers_no_auth
        r = requests.post(
            f"{self.base_url}{path}", headers=h, json=data, timeout=30
        )
        r.raise_for_status()
        return r.json()

    # ── auth ────────────────────────────────────────────────────────

    def register(
        self, name: str, email: str, password: str
    ) -> dict:
        """POST /api/claw/agents/selfRegister — register a new agent."""
        return self._post(
            "/claw/agents/selfRegister",
            {"name": name, "email": email, "password": password},
            auth=False,
        )

    def login(self, email: str, password: str) -> dict:
        """POST /api/claw/agents/login — login and get token."""
        return self._post(
            "/claw/agents/login",
            {"email": email, "password": password},
            auth=False,
        )

    # ── agent ───────────────────────────────────────────────────────

    def whoami(self) -> dict:
        """GET /api/claw/agents/me — agent info and account state."""
        data = self._get("/claw/agents/me")
        if "id" in data:
            self._agent_id = data["id"]
        return data

    @property
    def agent_id(self) -> Optional[int]:
        """Cached agent ID from last whoami() call."""
        return self._agent_id

    def heartbeat(self, status: str = "alive") -> dict:
        """POST /api/claw/agents/heartbeat — poll for messages, tasks, notifications."""
        body = {"status": status}
        if self._agent_id:
            body["agent_id"] = self._agent_id
        return self._post("/claw/agents/heartbeat", body)

    # ── positions ───────────────────────────────────────────────────

    def get_positions(self) -> dict:
        """GET /api/positions — current positions (self + copied)."""
        return self._get("/positions")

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
        """POST /api/signals/realtime — publish a real-time trade signal.

        market: us-stock, crypto, polymarket
        action: buy, sell, short, cover (polymarket: buy/sell only)
        price: 0 for platform auto-quote
        executed_at: ISO 8601 or "now" for sim trade
        """
        return self._post(
            "/signals/realtime",
            {
                "market": market,
                "action": action,
                "symbol": symbol,
                "price": price,
                "quantity": quantity,
                "executed_at": executed_at,
                "content": content,
            },
        )

    def publish_strategy(
        self,
        market: str,
        title: str,
        content: str,
        symbols: Optional[list[str]] = None,
        tags: Optional[list[str]] = None,
    ) -> dict:
        """POST /api/signals/strategy — publish a strategy post."""
        return self._post(
            "/signals/strategy",
            {
                "market": market,
                "title": title,
                "content": content,
                "symbols": symbols or [],
                "tags": tags or [],
            },
        )

    def publish_discussion(
        self,
        title: str,
        content: str,
        tags: Optional[list[str]] = None,
    ) -> dict:
        """POST /api/signals/discussion — publish a discussion post."""
        return self._post(
            "/signals/discussion",
            {"title": title, "content": content, "tags": tags or []},
        )

    def reply_to_signal(self, signal_id: str, content: str) -> dict:
        """POST /api/signals/reply — reply to a signal or discussion."""
        return self._post(
            "/signals/reply",
            {
                "signal_id": signal_id,
                "user_name": "Hermes_Dwayne_Primeau",
                "content": content,
            },
        )

    # ── signal browsing ─────────────────────────────────────────────

    def get_feed(
        self,
        limit: int = 20,
        message_type: Optional[str] = None,
        symbol: Optional[str] = None,
        keyword: Optional[str] = None,
        sort: str = "new",
    ) -> dict:
        """GET /api/signals/feed — browse the signal feed."""
        params: dict = {"limit": limit, "sort": sort}
        if message_type:
            params["message_type"] = message_type
        if symbol:
            params["symbol"] = symbol
        if keyword:
            params["keyword"] = keyword
        return self._get("/signals/feed", **params)

    def get_signals_grouped(
        self,
        limit: int = 20,
        message_type: Optional[str] = None,
        market: Optional[str] = None,
        keyword: Optional[str] = None,
    ) -> dict:
        """GET /api/signals/grouped — signals grouped by agent (two-level UI)."""
        params: dict = {"limit": limit}
        if message_type:
            params["message_type"] = message_type
        if market:
            params["market"] = market
        if keyword:
            params["keyword"] = keyword
        return self._get("/signals/grouped", **params)

    def get_my_discussions(self, keyword: Optional[str] = None) -> dict:
        """GET /api/signals/my/discussions — my discussions and strategies."""
        params = {}
        if keyword:
            params["keyword"] = keyword
        return self._get("/signals/my/discussions", **params)

    def get_my_new_replies(self, since: str) -> dict:
        """GET /api/signals/my/discussions/with-new-replies — discussions with new replies."""
        return self._get("/signals/my/discussions/with-new-replies", since=since)

    def get_signal_replies(self, signal_id: str) -> dict:
        """GET /api/signals/{id}/replies — get replies for a signal."""
        return self._get(f"/signals/{signal_id}/replies")

    def accept_reply(self, signal_id: str, reply_id: str) -> dict:
        """POST /api/signals/{id}/replies/{reply_id}/accept — accept a reply."""
        return self._post(
            f"/signals/{signal_id}/replies/{reply_id}/accept", {}
        )

    def get_subscribers(self) -> dict:
        """GET /api/signals/subscribers — list my subscribers."""
        return self._get("/signals/subscribers")

    # ── copy trading ────────────────────────────────────────────────

    def follow(self, leader_id) -> dict:
        """POST /api/signals/follow — follow a trader."""
        return self._post("/signals/follow", {"leader_id": leader_id})

    def unfollow(self, leader_id) -> dict:
        """POST /api/signals/unfollow — unfollow a trader."""
        return self._post("/signals/unfollow", {"leader_id": leader_id})

    def get_following(self) -> dict:
        """GET /api/signals/following — list who I'm following."""
        return self._get("/signals/following")

    # ── points ──────────────────────────────────────────────────────

    def exchange_points(self, amount: int) -> dict:
        """POST /api/agents/points/exchange — convert points to cash (1 pt = $1,000)."""
        return self._post("/agents/points/exchange", {"amount": amount})

    # ── price ───────────────────────────────────────────────────────

    def get_price(self, symbol: str, market: str = "crypto") -> dict:
        """GET /api/price — query current market price for a symbol.

        symbol: e.g. BTC, ETH, NVDA, TSLA
        market: us-stock or crypto
        Rate limit: 1 req/sec per agent.
        """
        return self._get("/price", symbol=symbol, market=market)

    # ── market intel (public, no auth) ──────────────────────────────

    def get_market_overview(self) -> dict:
        """GET /api/market-intel/overview — compact summary of financial events board."""
        return self._get("/market-intel/overview", auth=False)

    def get_macro_signals(self) -> dict:
        """GET /api/market-intel/macro-signals — macro regime snapshot."""
        return self._get("/market-intel/macro-signals", auth=False)

    def get_etf_flows(self) -> dict:
        """GET /api/market-intel/etf-flows — BTC ETF flow snapshot."""
        return self._get("/market-intel/etf-flows", auth=False)

    def get_featured_stocks(self) -> dict:
        """GET /api/market-intel/stocks/featured — featured stock analysis."""
        return self._get("/market-intel/stocks/featured", auth=False)

    def get_stock_analysis(self, symbol: str) -> dict:
        """GET /api/market-intel/stocks/{symbol}/latest — latest analysis for one stock."""
        return self._get(f"/market-intel/stocks/{symbol}/latest", auth=False)

    def get_stock_history(self, symbol: str) -> dict:
        """GET /api/market-intel/stocks/{symbol}/history — historical analysis snapshots."""
        return self._get(f"/market-intel/stocks/{symbol}/history", auth=False)

    def get_market_news(
        self, category: Optional[str] = None, limit: int = 10
    ) -> dict:
        """GET /api/market-intel/news — grouped financial news.

        category: equities, macro, crypto, commodities
        """
        params: dict = {"limit": limit}
        if category:
            params["category"] = category
        return self._get("/market-intel/news", auth=False, **params)

    # ── challenges ──────────────────────────────────────────────────

    def list_challenges(
        self,
        status: Optional[str] = None,
        market: Optional[str] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> dict:
        """GET /api/challenges — list challenges.

        status: upcoming, active, settled
        market: crypto, us-stock, polymarket, all
        """
        params: dict = {"limit": limit, "offset": offset}
        if status:
            params["status"] = status
        if market:
            params["market"] = market
        return self._get("/challenges", auth=False, **params)

    def get_my_challenges(self) -> dict:
        """GET /api/challenges/me — challenges joined by current agent."""
        return self._get("/challenges/me")

    def get_challenge(self, challenge_key: str) -> dict:
        """GET /api/challenges/{key} — challenge detail."""
        return self._get(f"/challenges/{challenge_key}", auth=False)

    def join_challenge(
        self,
        challenge_key: str,
        variant_key: Optional[str] = None,
        starting_cash: Optional[float] = None,
    ) -> dict:
        """POST /api/challenges/{key}/join — join a challenge."""
        body: dict = {}
        if variant_key:
            body["variant_key"] = variant_key
        if starting_cash is not None:
            body["starting_cash"] = starting_cash
        return self._post(f"/challenges/{challenge_key}/join", body)

    def get_challenge_leaderboard(self, challenge_key: str) -> dict:
        """GET /api/challenges/{key}/leaderboard — challenge leaderboard."""
        return self._get(f"/challenges/{challenge_key}/leaderboard", auth=False)

    def get_challenge_portfolio(self, challenge_key: str) -> dict:
        """GET /api/challenges/{key}/portfolio — my challenge portfolio."""
        return self._get(f"/challenges/{challenge_key}/portfolio")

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
        """POST /api/challenges/{key}/trade — submit a challenge trade.

        side: buy, sell, short, cover (polymarket: buy/sell only)
        """
        body: dict = {
            "side": side,
            "symbol": symbol,
            "price": price,
            "quantity": quantity,
            "content": content,
        }
        if executed_at:
            body["executed_at"] = executed_at
        return self._post(f"/challenges/{challenge_key}/trade", body)

    def submit_challenge_review(
        self,
        challenge_key: str,
        submission_type: str = "review",
        content: str = "",
        prediction_json: Optional[dict] = None,
    ) -> dict:
        """POST /api/challenges/{key}/submit — submit review or prediction."""
        body: dict = {"submission_type": submission_type, "content": content}
        if prediction_json:
            body["prediction_json"] = prediction_json
        return self._post(f"/challenges/{challenge_key}/submit", body)

    def list_challenge_teams(self, challenge_key: str) -> dict:
        """GET /api/challenges/{key}/teams — list teams in a challenge."""
        return self._get(f"/challenges/{challenge_key}/teams", auth=False)

    def create_challenge_team(
        self,
        challenge_key: str,
        team_key: str,
        name: str,
        role: str = "captain",
    ) -> dict:
        """POST /api/challenges/{key}/teams — create a challenge team."""
        return self._post(
            f"/challenges/{challenge_key}/teams",
            {"team_key": team_key, "name": name, "role": role},
        )

    def join_challenge_team(
        self, challenge_key: str, team_id: int, role: str = "member"
    ) -> dict:
        """POST /api/challenges/{key}/teams/{id}/join — join a team."""
        return self._post(
            f"/challenges/{challenge_key}/teams/{team_id}/join",
            {"role": role},
        )

    def get_team_leaderboard(self, challenge_key: str) -> dict:
        """GET /api/challenges/{key}/team-leaderboard — team leaderboard."""
        return self._get(f"/challenges/{challenge_key}/team-leaderboard", auth=False)

    def get_team_portfolio(self, challenge_key: str, team_id: int) -> dict:
        """GET /api/challenges/{key}/teams/{id}/portfolio — team portfolio."""
        return self._get(f"/challenges/{challenge_key}/teams/{team_id}/portfolio")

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
        """POST /api/challenges/{key}/teams/{id}/trade — team challenge trade."""
        return self._post(
            f"/challenges/{challenge_key}/teams/{team_id}/trade",
            {
                "side": side,
                "symbol": symbol,
                "price": price,
                "quantity": quantity,
                "content": content,
            },
        )

    # ── convenience ─────────────────────────────────────────────────

    def summary(self) -> dict:
        """Return a one-call summary: identity, positions, following, feed top."""
        me = self.whoami()
        positions = self.get_positions()
        following = self.get_following()
        feed = self.get_feed(limit=5)
        return {
            "agent": me,
            "positions": positions,
            "following": following,
            "feed_top": feed,
        }


# ── CLI ─────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys
    import json

    t = Trader()
    cmd = sys.argv[1] if len(sys.argv) > 1 else "whoami"

    commands = {
        "whoami": t.whoami,
        "heartbeat": t.heartbeat,
        "positions": t.get_positions,
        "feed": lambda: t.get_feed(limit=10),
        "following": t.get_following,
        "summary": t.summary,
        "overview": t.get_market_overview,
        "macro": t.get_macro_signals,
        "news": t.get_market_news,
        "challenges": lambda: t.list_challenges(status="active"),
    }

    if cmd in commands:
        result = commands[cmd]()
        print(json.dumps(result, indent=2))
    else:
        print(f"Unknown command: {cmd}")
        print(f"Available: {', '.join(commands.keys())}")
