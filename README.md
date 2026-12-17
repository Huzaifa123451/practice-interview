# Vending Machine Simulator

A small Python vending-machine simulator. Insert accepted coins, select a slot, and receive the item plus change. If a purchase cannot be completed, the machine refunds the inserted amount. A transaction can also be cancelled for a full refund.

## Design

- `Item` stores `name`, `price`, and `quantity`.
- `VendingMachine` keeps items keyed by slot code (`"A1"`, `"B2"`).
- Coin values are normalized to two decimal places so totals such as `$1.10 + $0.20` stay `$1.30`.
- Operations return an `OperationResult` so success, change, refunds, and error messages stay explicit.

Accepted coins: `$0.01`, `$0.05`, `$0.10`, `$0.25`, `$0.50`, `$1.00`.

## Edge cases covered

- Invalid, negative, zero, or non-denomination coins
- Coin values that would round incorrectly (for example `0.249` as a quarter)
- Floating-point running totals
- Unknown, blank, or mixed-case slot codes
- Insufficient funds, including completing the sale after more coins are inserted
- Out-of-stock items and the last remaining unit
- Exact payment, overpayment, and a zero-price item
- Cancel with a balance and cancel with an empty balance
- Invalid `Item` construction and empty-slot loading

## Run the demo

```bash
python3 demo.py
```

## Run tests and coverage

```bash
python3 -m pytest --cov=vending_machine --cov=demo --cov-report=term-missing --cov-fail-under=90
```
