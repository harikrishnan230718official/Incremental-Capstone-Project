from datetime import date
from decimal import Decimal

from exception.exceptions import (
    CardExpiredError,
    InvalidTransactionAmountError
)


class Card:

    def __init__(self, card_id=None, account_id=None,
                 card_number_masked="", expiry_date=None,
                 status="Active"):

        self._card_id = card_id
        self._account_id = account_id
        self._card_number_masked = card_number_masked
        self._expiry_date = expiry_date or date.today()
        self.status = status

    # Card ID
    @property
    def card_id(self):
        return self._card_id

    @card_id.setter
    def card_id(self, value):
        self._card_id = value

    # Account ID
    @property
    def account_id(self):
        return self._account_id

    @account_id.setter
    def account_id(self, value):
        self._account_id = value

    # Masked Card Number
    @property
    def card_number_masked(self):
        return self._card_number_masked

    @card_number_masked.setter
    def card_number_masked(self, value):
        self._card_number_masked = value

    # Expiry Date
    @property
    def expiry_date(self):
        return self._expiry_date

    @expiry_date.setter
    def expiry_date(self, value):
        self._expiry_date = value

    # Card Status
    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):

        if value not in ("Active", "Blocked", "Expired"):
            raise ValueError("Invalid card status")

        self._status = value

    # Block Card
    def block(self):

        self._status = "Blocked"

    # Check Card Expiry
    def is_expired(self, reference_date=None):

        check_date = reference_date or date.today()

        if self._status == "Expired":
            return True

        if self._expiry_date < check_date:

            if self._status != "Blocked":
                self._status = "Expired"

            return True

        return False

    # Authorize Transaction
    def authorize_transaction(self, amount=0):

        if self._status == "Blocked":

            raise CardExpiredError(
                "Blocked card cannot authorize transactions"
            )

        if self.is_expired():

            raise CardExpiredError(
                "Expired card cannot authorize transactions"
            )

        amount = Decimal(str(amount))

        if not amount.is_finite() or amount < 0:

            raise InvalidTransactionAmountError(
                "Invalid transaction amount"
            )

        return True

    # Display Card Details
    def __repr__(self):

        return (
            f"Card ID: {self._card_id}, "
            f"Account ID: {self._account_id}, "
            f"Card Number: {self._card_number_masked}, "
            f"Expiry Date: {self._expiry_date}, "
            f"Status: {self._status}"
        )