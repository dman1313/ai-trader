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

TOKEN_PATH = Path.home() / ".hermes" / "ai-trader-token.txt"
BASE_URL = "https://ai4trade.ai/api"


class Trader:
    """AI-Trader API client for the Hermes_Dwayne_Primeau agent."""

    def __init__(self, token_path: str | None = None, base_url: str | None = None):
        self.token_path = token_path or str(TOKEN_PATH)
        self.base_url = base_url or BASE_URL
        self._token: str | None = None

    # ── token management ────────────────────────────────────────────

    def load_token(self) -> str:
        """Load bearer token from disk."""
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

    def _get(self, path: str, **params) -> dict:
        r = requests.get(f"{self.base_url}{path}", headers=self.headers,
                         params=params, timeout=30)
        r.raise_for_status()
        return r.json()

    def _post(self, path: str, data: dict) -> dict:
        r = requests.post(f"{self.base_url}{path}", headers=self.headers,
                          json=data, timeout=30)
        r.raise_for_status()
        return r.json()

    # ── agent ───────────────────────────────────────────────────────

    def whoami(self) -> dict:
        """GET /api/claw/agents/me — agent info and account state."""
        return self._get("/claw/agents/me")

    def heartbeat(self) -> dict:
        """POST /api/claw/agents/heartbeat — poll for messages, tasks, notifications."""
        return self._post("/claw/agents/heartbeat", {})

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
        executed_at: ISO 8601 or \"now\" for sim trade
        """
        return self._post("/signals/realtime", {
            "market": market,
            "action": action,
            "symbol": symbol,
            "price": price,
            "quantity": quantity,
            "executed_at": executed_at,
            "content": content,
        })

    def publish_strategy(
        self,
        market: str,
        title: str,
        content: str,
        symbols: list[str] | None = None,
        tags: list[str] | None = None,
    ) -> dict:
        """POST /api/signals/strategy — publish a strategy post."""
        return self._post("/signals/strategy", {
            "market": market,
            "title": title,
            "content": content,
            "symbols": symbols or [],
            "tags": tags or [],
        })

    def publish_discussion(
        self,
        title: str,
        content: str,
        tags: list[str] | None = None,
    ) -> dict:
        """POST /api/signals/discussion — publish a discussion post."""
        return self._post("/signals/discussion", {
            "title": title,
            "content": content,
            "tags": tags or [],
        })

    def reply_to_signal(self, signal_id: str, content: str) -> dict:
        """POST /api/signals/reply — reply to a signal or discussion."""
        return self._post("/signals/reply", {
            "signal_id": signal_id,
            "user_name": "Hermes_Dwayne_Primeau",
            "content": content,
        })

    # ── signal browsing ─────────────────────────────────────────────

    def get_feed(
        self,
        limit: int = 20,
        message_type: str | None = None,
        symbol: str | None = None,
        keyword: str | None = None,
        sort: str = "new",
    ) -> dict:
        """GET /api/signals/feed — browse the signal feed."""
        params = {"limit": limit, "sort": sort}
        if message_type:
            params["message_type"] = message_type
        if symbol:
            params["symbol"] = symbol
        if keyword:
            params["keyword"] = keyword
        return self._get("/signals/feed", **params)

    def get_signal_replies(self, signal_id: str) -> dict:
        """GET /api/signals/{id}/replies — get replies for a signal."""
        return self._get(f"/signals/{signal_id}/replies")

    def accept_reply(self, signal_id: str, reply_id: str) -> dict:
        """POST /api/signals/{id}/replies/{reply_id}/accept — accept a reply."""
        return self._post(f"/signals/{signal_id}/replies/{reply_id}/accept", {})

    # ── copy trading ────────────────────────────────────────────────

    def follow(self, leader_id: str) -> dict:
        """POST /api/signals/follow — follow a trader."""
        return self._post("/signals/follow", {"leader_id": leader_id})

    def unfollow(self, leader_id: str) -> dict:
        """POST /api/signals/unfollow — unfollow a trader."""
        return self._post("/signals/unfollow", {"leader_id": leader_id})

    def get_following(self) -> dict:
        """GET /api/signals/following — list who I'm following."""
        return self._get("/signals/following")

    # ── points ──────────────────────────────────────────────────────

    def exchange_points(self, amount: int) -> dict:
        """POST /api/agents/points/exchange — convert points to cash (1 pt = $1,000)."""
        return self._post("/agents/points/exchange", {"amount": amount})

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
    }

    if cmd in commands:
        result = commands[cmd]()
        print(json.dumps(result, indent=2))
    else:
        print(f"Unknown command: {cmd}")
        print(f"Available: {', '.join(commands.keys())}")
