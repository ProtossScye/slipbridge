"""Turn a Stake bet-archive JSON export into Slipbridge bet records.

Only sports bets are kept. IP address, Stake user ID and seeds are never copied.
Anything not clearly a win or a loss is flagged for review rather than guessed.
"""
import json
from dataclasses import dataclass, field
from datetime import datetime
from decimal import ROUND_HALF_EVEN, Decimal, InvalidOperation

SPORTS_TYPES = {"sportsbook", "swish"}
NON_SPORTS_TYPES = {"casino", "crash"}
# Decimal places per currency. Add a currency only after checking it.
# Polygon's token is POL (formerly MATIC). Which code Stake exports is unconfirmed, so accept both.
EXPONENTS = {"ngn": 2, "usdt": 8, "pol": 8, "matic": 8}
CRYPTO = {"usdt", "pol", "matic"}    # extra decimals are rounded to 8 places


class ImportError_(ValueError):
    """The file or one record cannot be read."""


@dataclass
class Leg:
    position: int
    odds: Decimal | None
    fixture_ref: str | None
    market_ref: str | None
    outcome_ref: str | None
    sport: str | None
    stat: str | None
    line: Decimal | None
    side: str | None


@dataclass
class Bet:
    external_id: str
    display_ref: str | None
    product: str                 # 'sportsbook' or 'swish' (player props)
    placed_at: datetime
    currency: str
    stake_minor: int
    payout_minor: int
    odds: Decimal | None         # the combined odds Stake reports; never recomputed
    status: str | None           # won / lost, or None when it needs review
    review_reason: str | None
    legs: list[Leg] = field(default_factory=list)


@dataclass
class ParseResult:
    bets: list[Bet]
    skipped_non_sports: int
    rejected: list[dict]         # {"index": int, "reason": str}


def _dec(value) -> Decimal | None:
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, Decimal)):
        raise ImportError_("number expected")
    d = Decimal(value)
    if not d.is_finite():
        raise ImportError_("number is not finite")
    return d


def to_minor(amount, currency: str) -> int:
    d = _dec(amount)
    if d is None or d < 0 or d > Decimal("1e10"):
        raise ImportError_("amount missing or out of range")
    if currency not in EXPONENTS:
        raise ImportError_(f"unsupported currency {currency!r}")
    scaled = d.scaleb(EXPONENTS[currency])
    if currency in CRYPTO:
        scaled = scaled.to_integral_value(rounding=ROUND_HALF_EVEN)
    if scaled != scaled.to_integral_value():
        raise ImportError_(f"amount {d} has too many decimal places for {currency}")
    return int(scaled)


def _outcome(data, stake: Decimal, payout: Decimal, odds: Decimal | None, unit: Decimal):
    if data.get("status") != "settled":
        return None, f"unseen bet status {data.get('status')!r}"
    if data.get("cashouts"):
        return None, "cashed out"
    if any(leg.get("cancel") for leg in data["outcomes"]):
        return None, "has a cancelled leg"
    if stake == 0:
        return None, "zero stake"
    if payout == 0:
        return "lost", None
    if odds is not None and odds > 1 and abs(payout - stake * odds) <= 2 * unit:
        return "won", None
    return None, "payout does not match stake x odds"


def _leg(position: int, raw: dict, product: str) -> Leg:
    detail = raw.get("outcome") or {}
    return Leg(
        position=position,
        odds=_dec(raw.get("odds")),
        fixture_ref=raw.get("fixtureId"),
        market_ref=raw.get("marketId") or detail.get("marketId"),
        outcome_ref=raw.get("outcomeId"),
        sport=detail.get("sportEnum"),
        stat=detail.get("statName"),
        line=_dec(detail.get("line")),
        side=raw.get("lineType") if product == "swish" else None,
    )


def _bet(data: dict, created_at: str) -> Bet:
    product = data["type"]
    currency = str(data["currency"]).lower()
    legs_raw = data.get("outcomes")
    if not isinstance(legs_raw, list) or not legs_raw:
        raise ImportError_("bet has no legs")
    odds = _dec(data.get("odds") if product == "swish" else data.get("potentialMultiplier"))
    stake, payout = _dec(data["amount"]), _dec(data["payout"])
    stake_minor, payout_minor = to_minor(stake, currency), to_minor(payout, currency)
    unit = Decimal(1).scaleb(-EXPONENTS[currency])
    status, reason = _outcome(data, stake, payout, odds, unit)
    placed_at = datetime.fromisoformat(created_at)
    if placed_at.tzinfo is None:
        raise ImportError_("date has no time zone")
    if not isinstance(data.get("id"), str) or not data["id"]:
        raise ImportError_("bet has no id")
    return Bet(
        external_id=data["id"], display_ref=data.get("iid"), product=product,
        placed_at=placed_at, currency=currency.upper(), stake_minor=stake_minor,
        payout_minor=payout_minor, odds=odds, status=status, review_reason=reason,
        legs=[_leg(i, leg, product) for i, leg in enumerate(legs_raw)],
    )


def parse(raw: bytes | str) -> ParseResult:
    try:
        records = json.loads(raw, parse_float=Decimal)
    except (json.JSONDecodeError, UnicodeDecodeError, RecursionError) as exc:
        raise ImportError_("not valid JSON") from exc
    if not isinstance(records, list):
        raise ImportError_("expected a list of bets")
    result = ParseResult([], 0, [])
    for index, record in enumerate(records):
        try:
            data = record["data"]
            kind = data["type"]
            if kind in NON_SPORTS_TYPES:
                result.skipped_non_sports += 1
            elif kind in SPORTS_TYPES:
                result.bets.append(_bet(data, record["created_at"]))
            else:
                result.rejected.append({"index": index, "reason": f"unknown bet type {kind!r}"})
        except ImportError_ as exc:
            result.rejected.append({"index": index, "reason": str(exc)})
        except (KeyError, TypeError, AttributeError, ValueError, InvalidOperation):
            result.rejected.append({"index": index, "reason": "record is missing or has bad fields"})
    return result
