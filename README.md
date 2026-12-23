# Slipbridge (working name)

Imports bet history into one format. First source: Stake's bet archive (JSON).

## Run
Needs Python 3.11+. Database and accounts are in the Supabase project "Slipbridge"
(tables and access rules: `supabase/migrations/`).

    pip install -r requirements-dev.txt
    uvicorn slipbridge.api:app

Every request needs a Supabase sign-in token: `Authorization: Bearer TOKEN`.
`/docs` shows the endpoints. Tests: `pytest`.

## What Stake's archive gives
Has: bet ID, time, stake, currency, payout, odds, number of legs, market/fixture IDs,
and for player props the stat, line and over/under.
Missing: team, player, event, market and selection names.

## Rules
- Money is stored as integers: kobo for NGN, 8 decimal places for USDT and Polygon (POL/MATIC). Currencies are never added together.
- Reported odds are stored as given. For same-game bets the legs do not multiply to the total.
- payout 0 = lost; payout = stake x odds = won; anything else is flagged for review.
  Only settled wins and losses have been seen in real data. Void, cashout and pending are untested.
- Casino and crash games are skipped. IP address and Stake user ID are never stored.
- Never commit a real archive.

## Not built yet
Sign-in screens (the app will use Supabase Auth), rate limits, a delete-my-data endpoint,
a user interface, deployment.
