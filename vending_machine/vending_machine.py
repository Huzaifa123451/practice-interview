"""Vending machine that accepts coins, vends items, and issues refunds."""

from typing import Dict, Optional

from vending_machine.item import Item
from vending_machine.money import (
    add_money,
    describe_amount,
    make_change,
    match_accepted_coin,
    subtract_money,
)
from vending_machine.result import OperationResult


class VendingMachine:
    """Holds slotted items and tracks the coins inserted for the current sale."""

    def __init__(self, items: Optional[Dict[str, Item]] = None) -> None:
        self._items: Dict[str, Item] = {}
        self._inserted_amount = 0.0
        if items:
            for slot, item in items.items():
                self.load_item(slot, item)

    @property
    def items(self) -> Dict[str, Item]:
        return dict(self._items)

    def load_item(self, slot: str, item: Item) -> None:
        """Place an item in a slot. Slot codes are stored in uppercase."""
        if not isinstance(item, Item):
            raise TypeError("Slot contents must be an Item.")

        normalized_slot = self._normalize_slot(slot)
        if not normalized_slot:
            raise ValueError("Slot code is required.")
        self._items[normalized_slot] = item

    def get_item(self, slot: str) -> Optional[Item]:
        return self._items.get(self._normalize_slot(slot))

    def inserted_amount(self) -> float:
        """Return the coins currently held for the active transaction."""
        return self._inserted_amount

    def insert_coin(self, coin: float) -> OperationResult:
        """Accept one coin of a supported denomination."""
        accepted_coin = match_accepted_coin(coin)
        if accepted_coin is None:
            return OperationResult(
                success=False,
                message="Coin {} is not accepted.".format(describe_amount(coin)),
                inserted_amount=self._inserted_amount,
            )

        self._inserted_amount = add_money(self._inserted_amount, accepted_coin)
        return OperationResult(
            success=True,
            message="Inserted ${:.2f}. Current balance: ${:.2f}.".format(
                accepted_coin, self._inserted_amount
            ),
            inserted_amount=self._inserted_amount,
        )

    def select_item(self, slot: str) -> OperationResult:
        """Vend the item in a slot when funds and stock allow.

        A completed purchase dispenses the item, decrements stock, returns
        change, and clears the inserted balance. Unknown slots and empty
        stock refund the inserted amount. Insufficient funds keep the coins
        so the customer can insert more or cancel.
        """
        normalized_slot = self._normalize_slot(slot)
        item = self._items.get(normalized_slot)

        if item is None:
            slot_label = normalized_slot or "(empty)"
            return self._fail_and_refund(
                "Slot {} does not exist.".format(slot_label)
            )

        if not item.is_in_stock():
            return self._fail_and_refund(
                "{} is out of stock.".format(item.name)
            )

        if self._inserted_amount < item.price:
            shortfall = subtract_money(item.price, self._inserted_amount)
            return OperationResult(
                success=False,
                message=(
                    "Insufficient funds for {}. Insert ${:.2f} more, "
                    "or cancel to receive a refund."
                ).format(item.name, shortfall),
                inserted_amount=self._inserted_amount,
            )

        change_due = subtract_money(self._inserted_amount, item.price)
        change_coins = make_change(change_due)
        item.dispense()
        self._inserted_amount = 0.0

        return OperationResult(
            success=True,
            message="Dispensed {}. Change: ${:.2f}.".format(item.name, change_due),
            inserted_amount=0.0,
            change=change_due,
            change_coins=change_coins,
            item=item,
        )

    def cancel(self) -> OperationResult:
        """Cancel the current transaction and refund every inserted coin."""
        return self._refund("Transaction cancelled.")

    def _fail_and_refund(self, reason: str) -> OperationResult:
        refund_result = self._refund(reason)
        return OperationResult(
            success=False,
            message="{} Refunded ${:.2f}.".format(reason, refund_result.refund),
            inserted_amount=0.0,
            refund=refund_result.refund,
            change=refund_result.change,
            change_coins=refund_result.change_coins,
        )

    def _refund(self, reason: str) -> OperationResult:
        refund_amount = self._inserted_amount
        self._inserted_amount = 0.0
        return OperationResult(
            success=True,
            message="{} Refunded ${:.2f}.".format(reason, refund_amount),
            inserted_amount=0.0,
            refund=refund_amount,
            change=refund_amount,
            change_coins=make_change(refund_amount),
        )

    @staticmethod
    def _normalize_slot(slot: object) -> str:
        if not isinstance(slot, str) or not slot.strip():
            return ""
        return slot.strip().upper()
