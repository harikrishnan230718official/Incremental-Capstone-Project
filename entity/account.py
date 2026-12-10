from abc import ABC, abstractmethod
from datetime import date
from decimal import Decimal

from exception.exceptions import (
    InsufficientBalanceError,
    InvalidTransactionAmountError,
    AccountFrozenError
)


# ==========================================
# ABSTRACT ACCOUNT CLASS
# ==========================================

class Account(ABC):

    def __init__(self, account_id=None, customer_id=None,
                 account_type="", balance=0,
                 opened_date=None, status="Active"):

        self._account_id = account_id
        self._customer_id = customer_id
        self._account_type = account_type
        self.balance = balance
        self._opened_date = opened_date or date.today()
        self.status = status

    # Account ID
    @property
    def account_id(self):
        return self._account_id

    @account_id.setter
    def account_id(self, value):
        self._account_id = value

    # Customer ID
    @property
    def customer_id(self):
        return self._customer_id

    @customer_id.setter
    def customer_id(self, value):
        self._customer_id = value

    # Account Type
    @property
    def account_type(self):
        return self._account_type

    @account_type.setter
    def account_type(self, value):

        if value not in ("Savings", "Checking"):
            raise ValueError("Invalid account type")

        self._account_type = value

    # Balance
    @property
    def balance(self):
        return self._balance

    @balance.setter
    def balance(self, value):

        value = Decimal(str(value))

        if not value.is_finite():
            raise ValueError("Invalid balance")

        if value < 0:
            raise InsufficientBalanceError(
                "Balance cannot be negative"
            )

        self._balance = value.quantize(Decimal("0.01"))

    # Opened Date
    @property
    def opened_date(self):
        return self._opened_date

    @opened_date.setter
    def opened_date(self, value):
        self._opened_date = value

    # Status
    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):

        if value not in ("Active", "Frozen", "Closed"):
            raise ValueError("Invalid account status")

        self._status = value

    # Check Account Status
    def _check_active(self):

        if self._status != "Active":
            raise AccountFrozenError(
                f"Account {self._account_id} is {self._status}"
            )

    # Validate Transaction Amount
    def _validate_amount(self, amount):

        amount = Decimal(str(amount))

        if not amount.is_finite():
            raise InvalidTransactionAmountError(
                "Invalid transaction amount"
            )

        amount = amount.quantize(Decimal("0.01"))

        if amount <= 0:
            raise InvalidTransactionAmountError(
                "Amount must be greater than zero"
            )

        return amount

    # Deposit
    def deposit(self, amount):

        self._check_active()

        amount = self._validate_amount(amount)

        self._balance += amount

        return self._balance

    # Abstract Withdrawal Method
    @abstractmethod
    def withdraw(self, amount):
        pass

    # Display Account Details
    def __repr__(self):

        return (
            f"Account ID: {self._account_id}, "
            f"Customer ID: {self._customer_id}, "
            f"Account Type: {self._account_type}, "
            f"Balance: {self._balance:.2f}, "
            f"Opened Date: {self._opened_date}, "
            f"Status: {self._status}"
        )


# ==========================================
# SAVINGS ACCOUNT CLASS
# ==========================================

class SavingsAccount(Account):

    def __init__(self, account_id=None, customer_id=None,
                 balance=0, opened_date=None,
                 status="Active", interest_rate=0.04):

        super().__init__(
            account_id,
            customer_id,
            "Savings",
            balance,
            opened_date,
            status
        )

        self.interest_rate = interest_rate

    # Interest Rate
    @property
    def interest_rate(self):
        return self._interest_rate

    @interest_rate.setter
    def interest_rate(self, value):

        value = Decimal(str(value))

        if not value.is_finite():
            raise ValueError("Invalid interest rate")

        if value < 0 or value > 1:
            raise ValueError(
                "Interest rate must be between 0 and 1"
            )

        self._interest_rate = value.quantize(
            Decimal("0.0001")
        )

    # Withdraw Money
    def withdraw(self, amount):

        self._check_active()

        amount = self._validate_amount(amount)

        if amount > self._balance:
            raise InsufficientBalanceError(
                "Insufficient balance"
            )

        self._balance -= amount

        return self._balance

    # Apply Monthly Interest
    def apply_monthly_interest(self):

        self._check_active()

        monthly_interest = (
            self._balance * self._interest_rate / 12
        )

        monthly_interest = monthly_interest.quantize(
            Decimal("0.01")
        )

        self._balance += monthly_interest

        return monthly_interest

    # Display Savings Account Details
    def __repr__(self):

        return (
            super().__repr__() +
            f", Interest Rate: {self._interest_rate * 100:.2f}%"
        )


# ==========================================
# CHECKING ACCOUNT CLASS
# ==========================================

class CheckingAccount(Account):

    def __init__(self, account_id=None, customer_id=None,
                 balance=0, opened_date=None,
                 status="Active", overdraft_limit=500,
                 overdraft_used=0):

        super().__init__(
            account_id,
            customer_id,
            "Checking",
            balance,
            opened_date,
            status
        )

        self._overdraft_used = Decimal("0.00")

        self.overdraft_limit = overdraft_limit
        self.overdraft_used = overdraft_used

    # Overdraft Limit
    @property
    def overdraft_limit(self):
        return self._overdraft_limit

    @overdraft_limit.setter
    def overdraft_limit(self, value):

        value = Decimal(str(value))

        if not value.is_finite():
            raise ValueError("Invalid overdraft limit")

        value = value.quantize(Decimal("0.01"))

        if value < 0:
            raise ValueError(
                "Overdraft limit cannot be negative"
            )

        if value < self._overdraft_used:
            raise ValueError(
                "Overdraft limit cannot be less than overdraft used"
            )

        self._overdraft_limit = value

    # Overdraft Used
    @property
    def overdraft_used(self):
        return self._overdraft_used

    @overdraft_used.setter
    def overdraft_used(self, value):

        value = Decimal(str(value))

        if not value.is_finite():
            raise ValueError("Invalid overdraft amount")

        value = value.quantize(Decimal("0.01"))

        if value < 0:
            raise ValueError(
                "Overdraft used cannot be negative"
            )

        if value > self._overdraft_limit:
            raise InsufficientBalanceError(
                "Overdraft limit exceeded"
            )

        self._overdraft_used = value

    # Remaining Overdraft
    @property
    def remaining_overdraft(self):

        return (
            self._overdraft_limit - self._overdraft_used
        )

    # Total Available Funds
    @property
    def available_funds(self):

        return self._balance + self.remaining_overdraft

    # Withdraw Money
    def withdraw(self, amount):

        self._check_active()

        amount = self._validate_amount(amount)

        if amount > self.available_funds:
            raise InsufficientBalanceError(
                "Insufficient balance and overdraft limit"
            )

        if amount <= self._balance:

            self._balance -= amount

        else:

            extra_amount = amount - self._balance

            self._balance = Decimal("0.00")

            self._overdraft_used += extra_amount

        return self._balance

    # Deposit Money and Repay Overdraft
    def deposit(self, amount):

        self._check_active()

        amount = self._validate_amount(amount)

        if self._overdraft_used > 0:

            if amount >= self._overdraft_used:

                amount -= self._overdraft_used

                self._overdraft_used = Decimal("0.00")

            else:

                self._overdraft_used -= amount

                amount = Decimal("0.00")

        self._balance += amount

        return self._balance

    # Display Checking Account Details
    def __repr__(self):

        return (
            super().__repr__() +
            f", Overdraft Limit: {self._overdraft_limit:.2f}" +
            f", Overdraft Used: {self._overdraft_used:.2f}" +
            f", Remaining Overdraft: {self.remaining_overdraft:.2f}" +
            f", Available Funds: {self.available_funds:.2f}"
        )