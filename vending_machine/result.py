"""Structured outcomes for vending-machine operations."""

from dataclasses import dataclass, field
from typing import Dict, Optional

from vending_machine.item import Item


@dataclass(frozen=True)
class OperationResult:
    """Result of insert, select, or cancel.

    Failed operations leave the machine in a consistent state and explain
    why the request was rejected.
    """

    success: bool
    message: str
    inserted_amount: float = 0.0
    change: float = 0.0
    change_coins: Dict[float, int] = field(default_factory=dict)
    item: Optional[Item] = None
    refund: float = 0.0
