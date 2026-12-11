from decimal import Decimal

import pytest

from src.services.event_service import EventService
from src.services.exceptions import (
    AccountNotFoundError,
    InsufficientFundsError,
    InvalidAmountError,
)
from src.storage.account_store import AccountStore


@pytest.fixture
def service():
    store = AccountStore()
    return EventService(store)


def test_deposit_creates_account(service):
    account = service.deposit("100", Decimal("50.00"))

    assert account.id == "100"
    assert account.balance == Decimal("50.00")


def test_deposit_increases_existing_account_balance(service):
    service.deposit("100", Decimal("50.00"))

    account = service.deposit("100", Decimal("30.00"))

    assert account.balance == Decimal("80.00")


def test_withdraw_decreases_account_balance(service):
    service.deposit("100", Decimal("100.00"))

    account = service.withdraw("100", Decimal("30.00"))

    assert account.balance == Decimal("70.00")


def test_withdraw_fails_when_account_does_not_exist(service):
    with pytest.raises(AccountNotFoundError):
        service.withdraw("100", Decimal("30.00"))


def test_withdraw_fails_when_balance_is_insufficient(service):
    service.deposit("100", Decimal("50.00"))

    with pytest.raises(InsufficientFundsError):
        service.withdraw("100", Decimal("80.00"))

    assert service.get_balance("100") == Decimal("50.00")


def test_transfer_moves_money_between_accounts(service):
    service.deposit("100", Decimal("100.00"))
    service.deposit("200", Decimal("50.00"))

    origin, destination = service.transfer(
        "100",
        "200",
        Decimal("20.00"),
    )

    assert origin.balance == Decimal("80.00")
    assert destination.balance == Decimal("70.00")


def test_transfer_fails_when_origin_does_not_exist(service):
    with pytest.raises(AccountNotFoundError):
        service.transfer("100", "200", Decimal("20.00"))


def test_transfer_fails_when_balance_is_insufficient(service):
    service.deposit("100", Decimal("10.00"))

    with pytest.raises(InsufficientFundsError):
        service.transfer("100", "200", Decimal("20.00"))

    assert service.get_balance("100") == Decimal("10.00")
    assert service._account_store.get("200") is None


@pytest.mark.parametrize(
    "amount",
    [
        Decimal("0"),
        Decimal("-10"),
        Decimal("NaN"),
        Decimal("Infinity"),
    ],
)
def test_deposit_rejects_invalid_amount(service, amount):
    with pytest.raises(InvalidAmountError):
        service.deposit("100", amount)

def test_get_balance_returns_account_balance(service):
    service.deposit("100", Decimal("50.00"))

    balance = service.get_balance("100")

    assert balance == Decimal("50.00")

def test_get_balance_fails_when_account_does_not_exist(service):
    with pytest.raises(AccountNotFoundError):
        service.get_balance("100")


def test_reset_clears_all_accounts(service):
    service.deposit("100", Decimal("50.00"))
    service.deposit("200", Decimal("30.00"))

    service.reset()

    with pytest.raises(AccountNotFoundError):
        service.get_balance("100")

    with pytest.raises(AccountNotFoundError):
        service.get_balance("200")
