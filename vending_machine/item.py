"""Product stored in a vending-machine slot."""

from vending_machine.money import to_money


class Item:
    """A sellable product with a name, price, and remaining stock."""

    def __init__(self, name: str, price: float, quantity: int) -> None:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Item name is required.")
        if isinstance(quantity, bool) or not isinstance(quantity, int):
            raise ValueError("Item quantity must be an integer.")
        if quantity < 0:
            raise ValueError("Item quantity cannot be negative.")

        self._name = name.strip()
        try:
            self._price = to_money(price)
        except ValueError as exc:
            raise ValueError("Item price must be a finite number.") from exc
        if self._price < 0:
            raise ValueError("Item price cannot be negative.")
        self._quantity = quantity

    @property
    def name(self) -> str:
        return self._name

    @property
    def price(self) -> float:
        return self._price

    @property
    def quantity(self) -> int:
        return self._quantity

    def is_in_stock(self) -> bool:
        return self._quantity > 0

    def dispense(self) -> None:
        """Remove one unit from stock after a successful vend."""
        if not self.is_in_stock():
            raise ValueError("{} is out of stock.".format(self._name))
        self._quantity -= 1

    def restock(self, quantity: int) -> None:
        """Add units back into the slot."""
        if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity < 0:
            raise ValueError("Restock quantity must be a non-negative integer.")
        self._quantity += quantity

    def __repr__(self) -> str:
        return "Item(name={!r}, price={:.2f}, quantity={})".format(
            self._name, self._price, self._quantity
        )
