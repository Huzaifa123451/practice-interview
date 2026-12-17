"""Unit tests for Item validation and stock changes."""

import pytest

from vending_machine.item import Item


def test_item_stores_normalized_fields():
    item = Item("  Cola  ", 1.255, 3)
    assert item.name == "Cola"
    assert item.price == 1.26
    assert item.quantity == 3
    assert item.is_in_stock() is True
    assert "Cola" in repr(item)


@pytest.mark.parametrize("name", ["", "   ", None, 12])
def test_item_rejects_invalid_name(name):
    with pytest.raises(ValueError):
        Item(name, 1.00, 1)


@pytest.mark.parametrize("price", [-0.01, None, "1.00", float("nan")])
def test_item_rejects_invalid_price(price):
    with pytest.raises(ValueError):
        Item("Cola", price, 1)


@pytest.mark.parametrize("quantity", [-1, 1.5, True, "2"])
def test_item_rejects_invalid_quantity(quantity):
    with pytest.raises(ValueError):
        Item("Cola", 1.00, quantity)


def test_zero_price_and_zero_stock_are_allowed():
    free = Item("Water", 0.0, 1)
    empty = Item("Gum", 0.50, 0)
    assert free.price == 0.0
    assert empty.is_in_stock() is False


def test_dispense_decrements_stock_and_blocks_when_empty():
    item = Item("Chips", 0.75, 1)
    item.dispense()
    assert item.quantity == 0
    with pytest.raises(ValueError):
        item.dispense()


def test_restock_adds_units_and_rejects_invalid_amounts():
    item = Item("Cola", 1.25, 0)
    item.restock(2)
    assert item.quantity == 2
    with pytest.raises(ValueError):
        item.restock(-1)
    with pytest.raises(ValueError):
        item.restock(True)
