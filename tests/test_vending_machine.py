"""Unit tests for vending-machine purchase, refund, and edge cases."""

import pytest

from vending_machine import Item, VendingMachine


def build_machine() -> VendingMachine:
    return VendingMachine(
        {
            "A1": Item("Cola", 1.25, 2),
            "B2": Item("Chips", 0.75, 1),
            "C3": Item("Water", 0.00, 1),
            "D4": Item("Gum", 0.50, 0),
        }
    )


def insert_all(machine: VendingMachine, coins) -> None:
    for coin in coins:
        result = machine.insert_coin(coin)
        assert result.success is True


def test_constructor_and_slot_lookup_are_case_insensitive():
    machine = build_machine()
    assert machine.get_item("a1").name == "Cola"
    assert machine.get_item(" B2 ").name == "Chips"
    assert "A1" in machine.items
    snapshot = machine.items
    snapshot.clear()
    assert machine.get_item("A1") is not None


def test_load_item_rejects_blank_slot_and_non_item():
    machine = VendingMachine()
    with pytest.raises(ValueError):
        machine.load_item("  ", Item("Cola", 1.25, 1))
    with pytest.raises(ValueError):
        machine.load_item(None, Item("Cola", 1.25, 1))
    with pytest.raises(TypeError):
        machine.load_item("A1", "Cola")


def test_insert_accepted_coins_and_track_balance():
    machine = build_machine()
    insert_all(machine, [1.00, 0.10, 0.10, 0.10])
    assert machine.inserted_amount() == 1.30


def test_float_running_total_matches_spec_example():
    machine = build_machine()
    # $1.10 as a dollar plus a dime, then $0.20 as two dimes.
    insert_all(machine, [1.00, 0.10, 0.10, 0.10])
    assert machine.inserted_amount() == 1.30
    assert machine.inserted_amount() != 1.3000000000000003


@pytest.mark.parametrize("coin", [0.03, 0.20, 2.00, -0.25, 0.249, None, "0.25", True])
def test_invalid_coins_are_rejected_without_changing_balance(coin):
    machine = build_machine()
    machine.insert_coin(0.25)
    result = machine.insert_coin(coin)
    assert result.success is False
    assert "not accepted" in result.message
    assert machine.inserted_amount() == 0.25


def test_exact_payment_returns_no_change_and_decrements_stock():
    machine = build_machine()
    insert_all(machine, [1.00, 0.25])
    result = machine.select_item("A1")
    assert result.success is True
    assert result.item.name == "Cola"
    assert result.change == 0.0
    assert result.change_coins == {}
    assert machine.inserted_amount() == 0.0
    assert machine.get_item("A1").quantity == 1


def test_overpayment_returns_correct_change_breakdown():
    machine = build_machine()
    insert_all(machine, [1.00, 0.50])
    result = machine.select_item("a1")
    assert result.success is True
    assert result.change == 0.25
    assert result.change_coins == {0.25: 1}
    assert machine.get_item("A1").quantity == 1


def test_zero_price_item_vends_with_no_coins():
    machine = build_machine()
    result = machine.select_item("C3")
    assert result.success is True
    assert result.item.name == "Water"
    assert result.change == 0.0
    assert machine.get_item("C3").quantity == 0


def test_insufficient_funds_keeps_coins_and_stock():
    machine = build_machine()
    machine.insert_coin(0.25)
    result = machine.select_item("B2")
    assert result.success is False
    assert "Insufficient funds" in result.message
    assert machine.inserted_amount() == 0.25
    assert machine.get_item("B2").quantity == 1

    machine.insert_coin(0.50)
    completed = machine.select_item("B2")
    assert completed.success is True
    assert completed.change == 0.0
    assert machine.get_item("B2").quantity == 0


def test_select_with_no_coins_is_insufficient_unless_item_is_free():
    machine = build_machine()
    result = machine.select_item("A1")
    assert result.success is False
    assert machine.inserted_amount() == 0.0
    assert machine.get_item("A1").quantity == 2


@pytest.mark.parametrize("slot", ["Z9", "", "   ", None, 12])
def test_unknown_or_invalid_slot_refunds_inserted_amount(slot):
    machine = build_machine()
    insert_all(machine, [0.50, 0.25])
    result = machine.select_item(slot)
    assert result.success is False
    assert "does not exist" in result.message
    assert result.refund == 0.75
    assert machine.inserted_amount() == 0.0
    assert machine.get_item("A1").quantity == 2


def test_out_of_stock_refunds_and_does_not_go_negative():
    machine = build_machine()
    insert_all(machine, [1.00])
    result = machine.select_item("D4")
    assert result.success is False
    assert "out of stock" in result.message
    assert result.refund == 1.00
    assert result.change_coins == {1.00: 1}
    assert machine.get_item("D4").quantity == 0
    assert machine.inserted_amount() == 0.0


def test_last_item_can_be_sold_then_next_customer_is_refunded():
    machine = build_machine()
    insert_all(machine, [0.50, 0.25])
    first = machine.select_item("B2")
    assert first.success is True

    insert_all(machine, [1.00])
    second = machine.select_item("B2")
    assert second.success is False
    assert second.refund == 1.00
    assert machine.get_item("B2").quantity == 0


def test_cancel_refunds_full_inserted_amount():
    machine = build_machine()
    insert_all(machine, [1.00, 0.10, 0.10, 0.10])
    result = machine.cancel()
    assert result.success is True
    assert result.refund == 1.30
    assert result.change_coins == {1.00: 1, 0.25: 1, 0.05: 1}
    assert machine.inserted_amount() == 0.0


def test_cancel_with_empty_balance_is_safe():
    machine = build_machine()
    result = machine.cancel()
    assert result.success is True
    assert result.refund == 0.0
    assert result.change_coins == {}


def test_second_purchase_starts_from_zero_balance():
    machine = build_machine()
    insert_all(machine, [1.00, 0.25])
    assert machine.select_item("A1").success is True
    insert_all(machine, [0.50, 0.25])
    second = machine.select_item("B2")
    assert second.success is True
    assert machine.get_item("A1").quantity == 1
    assert machine.get_item("B2").quantity == 0


def test_get_item_returns_none_for_missing_slot():
    machine = build_machine()
    assert machine.get_item("Z9") is None
    assert machine.get_item(None) is None


def test_replacing_a_slot_overwrites_previous_item():
    machine = build_machine()
    machine.load_item("a1", Item("Diet Cola", 1.50, 4))
    item = machine.get_item("A1")
    assert item.name == "Diet Cola"
    assert item.price == 1.50
    assert item.quantity == 4
