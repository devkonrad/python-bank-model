
from decimal import Decimal
from threading import Lock

from src.domain.account import Account
from src.services.exceptions import (
    AccountNotFoundError,
    InsufficientFundsError,
    InvalidAmountError,
)
from src.storage.account_store import AccountStore


class EventService:
    def __init__(self, account_store: AccountStore):
        self._account_store = account_store
        self._lock = Lock()

    def _validate_amount(self, amount: Decimal) -> None:
        if not amount.is_finite() or amount <= 0:
            raise InvalidAmountError("Amount must be greater than zero")

    def deposit(self, destination_id: str, amount: Decimal) -> Account:
        with self._lock:
            self._validate_amount(amount)

            account = self._account_store.get(destination_id)

            if account is None:
                account = Account(id=destination_id)

            account.balance += amount
            self._account_store.save(account)

            return account

    def withdraw(self, origin_id: str, amount: Decimal) -> Account:
        with self._lock:
            self._validate_amount(amount)

            account = self._account_store.get(origin_id)

            if account is None:
                raise AccountNotFoundError("Origin account not found")

            if account.balance < amount:
                raise InsufficientFundsError("Insufficient funds")

            account.balance -= amount
            self._account_store.save(account)

            return account

    def transfer(
        self,
        origin_id: str,
        destination_id: str,
        amount: Decimal,
    ) -> tuple[Account, Account]:
        with self._lock:
            self._validate_amount(amount)

            origin = self._account_store.get(origin_id)

            if origin is None:
                raise AccountNotFoundError("Origin account not found")

            if origin.balance < amount:
                raise InsufficientFundsError("Insufficient funds")

            destination = self._account_store.get(destination_id)

            if destination is None:
                destination = Account(id=destination_id)

            origin.balance -= amount
            destination.balance += amount

            self._account_store.save(origin)
            self._account_store.save(destination)

            return origin, destination

    def get_balance(self, account_id: str) -> Decimal:
        with self._lock:
            account = self._account_store.get(account_id)

            if account is None:
                raise AccountNotFoundError("Account not found")

            return account.balance

    def reset(self) -> None:
        with self._lock:
            self._account_store.clear()
