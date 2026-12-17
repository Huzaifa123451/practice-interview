"""Walk through the core vending-machine workflow."""

from vending_machine import Item, VendingMachine


def show(result) -> None:
    print(result.message)
    if result.success and result.item is not None:
        print("  item:", result.item.name)
        print("  change: ${:.2f}".format(result.change))
        print("  change coins:", result.change_coins)
    if result.refund:
        print("  refund: ${:.2f}".format(result.refund))
    print("  inserted: ${:.2f}".format(result.inserted_amount))
    print()


def main() -> None:
    machine = VendingMachine(
        {
            "A1": Item("Cola", 1.25, 2),
            "B2": Item("Chips", 0.75, 1),
        }
    )

    print("=== Successful purchase with change ===")
    show(machine.insert_coin(1.00))
    show(machine.insert_coin(0.25))
    show(machine.insert_coin(0.10))
    show(machine.select_item("A1"))
    print("Cola stock:", machine.get_item("A1").quantity)
    print()

    print("=== Floating-point coin total ===")
    # $1.10 as $1.00 + $0.10, then $0.20 as two dimes. Balance must be $1.30.
    show(machine.insert_coin(1.00))
    show(machine.insert_coin(0.10))
    show(machine.insert_coin(0.10))
    show(machine.insert_coin(0.10))
    print("Balance should be $1.30:", machine.inserted_amount())
    show(machine.cancel())

    print("=== Insufficient funds keeps the inserted coins ===")
    show(machine.insert_coin(0.25))
    show(machine.select_item("B2"))
    show(machine.cancel())

    print("=== Out of stock refunds the purchase ===")
    show(machine.insert_coin(1.00))
    show(machine.select_item("B2"))  # last chips bag
    show(machine.insert_coin(1.00))
    show(machine.select_item("B2"))  # now empty


if __name__ == "__main__":
    main()
