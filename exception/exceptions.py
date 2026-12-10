class BankSphereError(Exception):
    pass


class InsufficientBalanceError(BankSphereError):
    pass


class InvalidTransactionAmountError(BankSphereError):
    pass


class AccountFrozenError(BankSphereError):
    pass


class DuplicateCustomerError(BankSphereError):
    pass


class CardExpiredError(BankSphereError):
    pass


class AccountNotFoundError(BankSphereError):
    pass


class SuspiciousActivityError(BankSphereError):
    pass


class DatabaseConnectionError(BankSphereError):
    pass