from src.domain.account import Account


class AccountStore:
    def __init__(self):
        self._accounts: dict[str, Account] = {}

    def get(self, account_id: str) -> Account | None:
        return self._accounts.get(account_id)

    def save(self, account: Account) -> None:
        self._accounts[account.id] = account

    def clear(self) -> None:
        self._accounts.clear()
