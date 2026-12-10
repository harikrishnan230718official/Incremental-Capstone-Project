from datetime import datetime
from decimal import Decimal, InvalidOperation

from exception.exceptions import (
    InvalidTransactionAmountError,
    AccountNotFoundError
)


# ==========================================
# TRANSACTION CLASS
# ==========================================

class Transaction:

    def __init__(self, transaction_id=None, account_id=None,
                 transaction_type="Deposit", amount=1,
                 transaction_date=None, related_account_id=None,
                 account=None):

        self._transaction_id = transaction_id
        self._account_id = account_id
        self.transaction_type = transaction_type
        self.amount = amount
        self._transaction_date = transaction_date or datetime.now()
        self._related_account_id = related_account_id
        self._account = account

        self._executed = False
        self._reversed = False

        if account is not None:
            self._account_id = account.account_id

    # Transaction ID
    @property
    def transaction_id(self):
        return self._transaction_id

    @transaction_id.setter
    def transaction_id(self, value):
        self._transaction_id = value

    # Account ID
    @property
    def account_id(self):
        return self._account_id

    @account_id.setter
    def account_id(self, value):
        self._account_id = value

    # Transaction Type
    @property
    def transaction_type(self):
        return self._transaction_type

    @transaction_type.setter
    def transaction_type(self, value):

        if value not in (
            "Deposit", "Withdrawal", "Transfer", "Interest"
        ):
            raise ValueError("Invalid transaction type")

        self._transaction_type = value

    # Amount
    @property
    def amount(self):
        return self._amount

    @amount.setter
    def amount(self, value):

        try:
            value = Decimal(str(value))

            if not value.is_finite():
                raise InvalidTransactionAmountError(
                    "Invalid transaction amount"
                )

            value = value.quantize(Decimal("0.01"))

        except InvalidOperation:
            raise InvalidTransactionAmountError(
                "Invalid transaction amount"
            )

        if value <= 0:
            raise InvalidTransactionAmountError(
                "Transaction amount must be greater than zero"
            )

        self._amount = value

    # Transaction Date
    @property
    def transaction_date(self):
        return self._transaction_date

    @transaction_date.setter
    def transaction_date(self, value):
        self._transaction_date = value

    # Related Account ID
    @property
    def related_account_id(self):
        return self._related_account_id

    @related_account_id.setter
    def related_account_id(self, value):
        self._related_account_id = value

    # Account Object
    @property
    def account(self):
        return self._account

    @account.setter
    def account(self, value):

        self._account = value

        if value is not None:
            self._account_id = value.account_id

    # Execution Status
    @property
    def executed(self):
        return self._executed

    # Reversal Status
    @property
    def reversed(self):
        return self._reversed

    # Execute Transaction
    def execute(self):

        if self._executed:
            raise RuntimeError(
                "Transaction has already been executed"
            )

        if self._account is None:
            raise AccountNotFoundError(
                "Account not found"
            )

        if self._transaction_type == "Deposit":

            self._account.deposit(self._amount)

        elif self._transaction_type == "Withdrawal":

            self._account.withdraw(self._amount)

        elif self._transaction_type == "Interest":

            self._account.deposit(self._amount)

        else:

            raise ValueError(
                "Use TransferTransaction for transfers"
            )

        self._executed = True

        return True

    # Reverse Transaction
    def reverse(self):

        if not self._executed:
            raise RuntimeError(
                "Transaction has not been executed"
            )

        if self._reversed:
            raise RuntimeError(
                "Transaction has already been reversed"
            )

        if self._account is None:
            raise AccountNotFoundError(
                "Account not found"
            )

        if self._transaction_type == "Deposit":

            self._account.withdraw(self._amount)

        elif self._transaction_type == "Withdrawal":

            self._account.deposit(self._amount)

        elif self._transaction_type == "Interest":

            self._account.withdraw(self._amount)

        else:

            raise ValueError(
                "Use TransferTransaction for transfers"
            )

        self._reversed = True

        return True

    # Display Transaction Details
    def __repr__(self):

        return (
            f"Transaction ID: {self._transaction_id}, "
            f"Account ID: {self._account_id}, "
            f"Transaction Type: {self._transaction_type}, "
            f"Amount: {self._amount:.2f}, "
            f"Transaction Date: {self._transaction_date}, "
            f"Related Account ID: {self._related_account_id}"
        )


# ==========================================
# TRANSFER TRANSACTION CLASS
# ==========================================

class TransferTransaction(Transaction):

    def __init__(self, transaction_id=None, account_id=None,
                 amount=1, transaction_date=None,
                 related_account_id=None, source_account=None,
                 related_account=None):

        super().__init__(
            transaction_id=transaction_id,
            account_id=account_id,
            transaction_type="Transfer",
            amount=amount,
            transaction_date=transaction_date,
            related_account_id=related_account_id,
            account=source_account
        )

        self._related_account = related_account

        if related_account is not None:
            self._related_account_id = related_account.account_id

    # Source Account
    @property
    def source_account(self):
        return self._account

    @source_account.setter
    def source_account(self, value):
        self.account = value

    # Related Account
    @property
    def related_account(self):
        return self._related_account

    @related_account.setter
    def related_account(self, value):

        self._related_account = value

        if value is not None:
            self._related_account_id = value.account_id

    # Validate Source and Destination Accounts
    def _validate_accounts(self):

        if self._account is None:
            raise AccountNotFoundError(
                "Source account not found"
            )

        if self._related_account is None:
            raise AccountNotFoundError(
                "Destination account not found"
            )

        if self._account is self._related_account:
            raise ValueError(
                "Source and destination accounts must be different"
            )

        source_id = self._account.account_id
        destination_id = self._related_account.account_id

        if source_id is not None and destination_id is not None:

            if source_id == destination_id:
                raise ValueError(
                    "Source and destination accounts must be different"
                )

        self._account._check_active()
        self._related_account._check_active()

    # Save Account State
    def _save_account_state(self, account):

        balance = account.balance
        overdraft_used = None

        if hasattr(account, "overdraft_used"):
            overdraft_used = account.overdraft_used

        return balance, overdraft_used

    # Restore Account State
    def _restore_account_state(self, account, state):

        balance, overdraft_used = state

        account.balance = balance

        if overdraft_used is not None:
            account.overdraft_used = overdraft_used

    # Transfer Money Safely
    def _transfer_money(self, source, destination):

        source_state = self._save_account_state(source)

        destination_state = self._save_account_state(destination)

        try:

            source.withdraw(self._amount)

            destination.deposit(self._amount)

        except Exception:

            self._restore_account_state(
                source, source_state
            )

            self._restore_account_state(
                destination, destination_state
            )

            raise

    # Execute Transfer
    def execute(self):

        if self._executed:
            raise RuntimeError(
                "Transfer has already been executed"
            )

        self._validate_accounts()

        self._transfer_money(
            self._account,
            self._related_account
        )

        self._executed = True

        return True

    # Reverse Transfer
    def reverse(self):

        if not self._executed:
            raise RuntimeError(
                "Transfer has not been executed"
            )

        if self._reversed:
            raise RuntimeError(
                "Transfer has already been reversed"
            )

        self._validate_accounts()

        self._transfer_money(
            self._related_account,
            self._account
        )

        self._reversed = True

        return True

    # Display Transfer Details
    def __repr__(self):

        return (
            f"Transaction ID: {self._transaction_id}, "
            f"Transaction Type: Transfer, "
            f"Source Account ID: {self._account_id}, "
            f"Destination Account ID: {self._related_account_id}, "
            f"Amount: {self._amount:.2f}, "
            f"Transaction Date: {self._transaction_date}"
        )