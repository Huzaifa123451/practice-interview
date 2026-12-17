
Vending Machine

Summary

Create a simple application that simulates a basic vending machine. The user can insert coins, select an item, and either receive the item plus change or be refunded if the purchase cannot be completed.

Requirements

The application should include:

An Item class with attributes such as name, price, and quantity in stock.

A VendingMachine class that holds a collection of items keyed by a slot code (e.g. "A1", "B2").

A method to insert coins of a fixed set of denominations and a method to return the currently inserted amount.

A method to select an item by its slot code. If the inserted amount is sufficient and the item is in stock, the item is dispensed, its stock is decremented, and the correct change is returned.

A method to cancel the transaction and refund the full inserted amount.

Make sure the application handles floating-point amounts correctly (e.g. inserting $1.10 and $0.20 should leave $1.30, not $1.3000000000000003).

Testing Requirements

Write comprehensive tests for your implementation.

Include edge cases and error conditions.

Achieve at least 90% code coverage.