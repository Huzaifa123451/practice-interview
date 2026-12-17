"""Unit tests for currency helpers and coin validation."""

import pytest

from vending_machine.money import (
    ACCEPTED_COINS,
    add_money,
    describe_amount,
    format_coins,
    is_accepted_coin,
    make_change,
    match_accepted_coin,
    subtract_money,
    to_money,
)


def test_add_money_avoids_binary_float_drift():
    assert add_money(1.10, 0.20) == 1.30
    assert add_money(0.10, 0.20) == 0.30
    assert add_money(0.01, 0.01) == 0.02


def test_to_money_rounds_half_up_to_cents():
    assert to_money(1.005) == 1.01
    assert to_money(1.004) == 1.00
    assert to_money(1.3000000000000003) == 1.30


@pytest.mark.parametrize("value", [None, True, "1.00", float("nan"), float("inf"), float("-inf")])
def test_to_money_rejects_invalid_values(value):
    with pytest.raises(ValueError):
        to_money(value)


def test_integer_dollar_is_normalized():
    assert to_money(1) == 1.00
    assert match_accepted_coin(1) == 1.00


def test_subtract_money_returns_exact_change():
    assert subtract_money(1.35, 1.25) == 0.10
    assert subtract_money(1.00, 1.00) == 0.00


@pytest.mark.parametrize("coin", ACCEPTED_COINS)
def test_accepted_denominations(coin):
    assert is_accepted_coin(coin) is True
    assert match_accepted_coin(coin) == coin


@pytest.mark.parametrize(
    "coin",
    [0.00, 0.02, 0.03, 0.15, 0.20, 0.30, 2.00, -0.25, 0.249, 0.251, None, True, "0.25", float("nan")],
)
def test_rejected_coins(coin):
    assert is_accepted_coin(coin) is False
    assert match_accepted_coin(coin) is None


def test_make_change_greedy_breakdown():
    assert make_change(0.00) == {}
    assert make_change(0.41) == {0.25: 1, 0.10: 1, 0.05: 1, 0.01: 1}
    assert make_change(1.30) == {1.00: 1, 0.25: 1, 0.05: 1}


def test_make_change_rejects_negative_amount():
    with pytest.raises(ValueError):
        make_change(-0.10)


def test_format_coins_and_describe_amount():
    assert format_coins([]) == "none"
    assert format_coins([(0.25, 2), (0.05, 1)]) == "$0.25 x2, $0.05 x1"
    assert describe_amount(0.25) == "$0.25"
    assert describe_amount(None) == "None"
    assert describe_amount(True) == "True"
    assert describe_amount("quarter") == "'quarter'"
