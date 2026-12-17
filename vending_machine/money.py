"""Money helpers that keep coin amounts stable as two-decimal floats."""

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Iterable, Optional, Tuple, Union

# Fixed set of accepted US coin denominations, stored as dollars.
ACCEPTED_COINS: Tuple[float, ...] = (0.01, 0.05, 0.10, 0.25, 0.50, 1.00)

_CENT = Decimal("0.01")
_COIN_EPSILON = 1e-9
Number = Union[int, float]


def _require_number(amount: object) -> Number:
    if isinstance(amount, bool) or not isinstance(amount, (int, float)):
        raise ValueError("Amount must be a finite number.")
    return amount


def to_money(amount: Number) -> float:
    """Normalize a numeric amount to a two-decimal currency float."""
    amount = _require_number(amount)

    try:
        decimal_amount = Decimal(str(amount))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValueError("Amount must be a finite number.") from exc

    if not decimal_amount.is_finite():
        raise ValueError("Amount must be a finite number.")

    quantized = decimal_amount.quantize(_CENT, rounding=ROUND_HALF_UP)
    return float(quantized)


def add_money(left: Number, right: Number) -> float:
    """Add two currency amounts without binary floating-point drift."""
    total = Decimal(str(to_money(left))) + Decimal(str(to_money(right)))
    return to_money(float(total))


def subtract_money(left: Number, right: Number) -> float:
    """Subtract two currency amounts without binary floating-point drift."""
    difference = Decimal(str(to_money(left))) - Decimal(str(to_money(right)))
    return to_money(float(difference))


def match_accepted_coin(coin: object) -> Optional[float]:
    """Return the canonical denomination when the value is an accepted coin."""
    if isinstance(coin, bool) or not isinstance(coin, (int, float)):
        return None

    value = float(coin)

    if value != value or value in (float("inf"), float("-inf")):
        return None

    for denomination in ACCEPTED_COINS:
        if abs(value - denomination) <= _COIN_EPSILON:
            return denomination
    return None


def is_accepted_coin(coin: object) -> bool:
    """Return True when the value matches an accepted denomination."""
    return match_accepted_coin(coin) is not None


def make_change(amount: Number) -> dict:
    """Break an amount into accepted coins using a greedy US-coin strategy.

    The machine assumes unlimited change, so any non-negative amount can be
    paid out. Coin counts are returned keyed by denomination.
    """
    normalized = to_money(amount)
    if normalized < 0:
        raise ValueError("Change amount cannot be negative.")

    remaining_cents = int(Decimal(str(normalized)) / _CENT)
    change = {}

    for denomination in sorted(ACCEPTED_COINS, reverse=True):
        coin_cents = int(Decimal(str(denomination)) / _CENT)
        count, remaining_cents = divmod(remaining_cents, coin_cents)
        if count:
            change[denomination] = count

    return change


def format_coins(coins: Iterable[Tuple[float, int]]) -> str:
    parts = ["${:.2f} x{}".format(denomination, count) for denomination, count in coins]
    return ", ".join(parts) if parts else "none"


def describe_amount(value: object) -> str:
    """Format a value for error messages without raising on bad input."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return repr(value)
    try:
        return "${:.2f}".format(to_money(value))
    except ValueError:
        return repr(value)
