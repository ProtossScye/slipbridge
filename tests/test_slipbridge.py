"""All data here is made up."""
import json

import pytest

from slipbridge import stake


def record(bet_id="b1", kind="sportsbook", **data):
    base = {"id": bet_id, "iid": "sport:1", "type": kind, "status": "settled", "currency": "ngn",
            "amount": 195, "payout": 282.75, "potentialMultiplier": 1.45, "cashouts": [],
            "ip": "203.0.113.9", "userId": "secret-user",
            "outcomes": [{"odds": 1.45, "fixtureId": "f", "marketId": "m", "outcomeId": "o"}]}
    base.update(data)
    return {"created_at": "2026-12-17T02:27:54.259Z", "data": base}


def parse(*records):
    return stake.parse(json.dumps(list(records)))


def test_win_is_in_kobo():
    bet = parse(record()).bets[0]
    assert (bet.stake_minor, bet.payout_minor, bet.status) == (19500, 28275, "won")


def test_loss():
    assert parse(record(payout=0)).bets[0].status == "lost"


@pytest.mark.parametrize("change", [
    {"payout": 195}, {"payout": 100}, {"status": "active", "payout": 0},
    {"cashouts": [{"x": 1}]},
    {"payout": 0, "outcomes": [{"odds": 2, "cancel": True}]},
])
def test_unclear_results_are_flagged_not_guessed(change):
    bet = parse(record(**change)).bets[0]
    assert bet.status is None and bet.review_reason


def test_casino_is_skipped_and_private_fields_are_dropped():
    result = parse(record(), record("k", kind="casino"), record("c", kind="crash"))
    assert result.skipped_non_sports == 2 and len(result.bets) == 1
    assert "203.0.113.9" not in repr(result) and "secret-user" not in repr(result)


def test_player_prop_keeps_reported_odds():
    legs = [{"odds": 1.35, "lineType": "over", "outcome": {"line": 19.5, "statName": "points"}}] * 2
    bet = parse(record(kind="swish", odds=188.04317, payout=0, outcomes=legs)).bets[0]
    assert str(bet.odds) == "188.04317" and bet.legs[0].side == "over"


def test_usdt_keeps_small_amounts():
    bet = parse(record(currency="usdt", amount=0.0090057, payout=0)).bets[0]
    assert bet.stake_minor == 900570


@pytest.mark.parametrize("code", ["pol", "matic"])
def test_polygon(code):
    bet = parse(record(currency=code, amount=1.234567891234, payout=0)).bets[0]
    assert (bet.currency, bet.stake_minor) == (code.upper(), 123456789)


def test_small_crypto_refund_is_not_a_win():
    bet = parse(record(currency="usdt", amount=0.009, payout=0.009)).bets[0]
    assert bet.status is None


def test_bad_records_do_not_stop_the_import():
    result = parse(record(), {"nonsense": 1}, None, record("x", currency="xyz"),
                   record("y", amount=1.005), record("z", kind="lotto"))
    assert len(result.bets) == 1 and len(result.rejected) == 5


@pytest.mark.parametrize("raw", ["not json", "{}", b"\xff\xfe\x00"])
def test_bad_file(raw):
    with pytest.raises(stake.ImportError_):
        stake.parse(raw)


def test_api_sends_clean_bets_as_the_signed_in_user():
    import httpx
    from fastapi.testclient import TestClient

    from slipbridge.api import app, http_client

    seen = []

    def supabase(request):
        if request.headers["authorization"] != "Bearer good":
            return httpx.Response(401, json={})
        if request.url.path == "/auth/v1/user":
            return httpx.Response(200, json={"id": "u"})
        seen.append(json.loads(request.content))
        return httpx.Response(200, json={"added": 1, "updated": 0, "unchanged": 0})

    app.dependency_overrides[http_client] = lambda: httpx.Client(transport=httpx.MockTransport(supabase))
    client = TestClient(app)
    files = {"file": ("a.json", json.dumps([record()]))}
    ok = client.post("/v1/imports/stake", files=files, headers={"Authorization": "Bearer good"})
    assert ok.status_code == 200 and ok.json()["added"] == 1
    sent = seen[0]["p_bets"][0]
    assert (sent["stake_minor"], sent["odds"], sent["legs"][0]["odds"]) == (19500, "1.45", "1.45")
    assert "203.0.113.9" not in json.dumps(seen)
    bad = client.get("/v1/bets", headers={"Authorization": "Bearer bad"})
    assert bad.status_code == 401
