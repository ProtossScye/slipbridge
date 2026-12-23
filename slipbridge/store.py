"""Database access through Supabase, always as the signed-in user.

No database password or service key is used. Row-level security decides what each user can see.
"""
import os
from dataclasses import asdict

import httpx

URL = os.environ.get("SUPABASE_URL", "https://ukfdzjhomreufagpfxnx.supabase.co")
# The publishable key is meant to be public. It grants nothing without a user's sign-in.
KEY = os.environ.get("SUPABASE_PUBLISHABLE_KEY", "sb_publishable_oF9tozeWlVsxla1nFdHbuw__60rRQtE")

BET_FIELDS = ("id,sportsbook,external_id,display_ref,product,provenance,placed_at,currency,"
              "stake_minor,payout_minor,odds::text,status,review_reason,imported_at,"
              "selections:bet_selections(position,odds::text,fixture_ref,market_ref,outcome_ref,"
              "sport,stat,line::text,side)")


class StoreError(Exception):
    def __init__(self, status: int):
        super().__init__(f"database request failed ({status})")
        self.status = status


class Store:
    def __init__(self, token: str, client: httpx.Client):
        self.client = client
        self.headers = {"apikey": KEY, "Authorization": f"Bearer {token}"}

    def _call(self, method: str, path: str, **kwargs):
        response = self.client.request(method, URL + path, headers=self.headers, **kwargs)
        if response.status_code >= 300:
            raise StoreError(response.status_code)
        return response.json()

    def user(self):
        """Ask Supabase whether the token is genuine and current."""
        return self._call("GET", "/auth/v1/user")

    def save(self, sportsbook: str, bets) -> dict:
        def plain(value):
            if isinstance(value, dict):
                return {k: plain(v) for k, v in value.items()}
            if isinstance(value, list):
                return [plain(v) for v in value]
            if value is None or isinstance(value, (str, int)):
                return value
            return value.isoformat() if hasattr(value, "isoformat") else str(value)

        return self._call("POST", "/rest/v1/rpc/import_bets",
                          json={"p_sportsbook": sportsbook, "p_bets": [plain(asdict(b)) for b in bets]})

    def list_bets(self, limit: int, offset: int):
        return self._call("GET", "/rest/v1/bets", params={
            "select": BET_FIELDS, "order": "placed_at.desc,id.desc",
            "selections.order": "position.asc", "limit": limit, "offset": offset})

    def summary(self):
        return self._call("POST", "/rest/v1/rpc/bet_summary", json={})
