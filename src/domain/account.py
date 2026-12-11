from dataclasses import dataclass
from decimal import Decimal


@dataclass
class Account:
    id: str
    balance: Decimal = Decimal("0")
