import random

from datetime import date
from decimal import Decimal, InvalidOperation

from dao.interfaces import ICardService
from dao.account_service import AccountService

from entity.card import Card
from entity.account import CheckingAccount

from exception.exceptions import (
    CardExpiredError,
    InsufficientBalanceError,
    InvalidTransactionAmountError
)

from util.db_connection import DBConnection


class CardService(ICardService):

    def __init__(self, connection=None):

        if connection is None:
            self.connection = DBConnection.get_connection()
        else:
            self.connection = connection

        self.account_service = AccountService(self.connection)

    # Convert Database Row into Card Object
    def _map_row(self, row):

        return Card(
            card_id=row[0],
            account_id=row[1],
            card_number_masked=row[2],
            expiry_date=row[3],
            status=row[4]
        )

    # Get Card by ID
    def _get_card(self, cursor, card_id):

        query = """
            SELECT CardID,
                   AccountID,
                   CardNumberMasked,
                   ExpiryDate,
                   Status
            FROM Card
            WHERE CardID = ?
        """

        cursor.execute(query, (card_id,))

        row = cursor.fetchone()

        if row is None:

            raise ValueError(
                f"Card {card_id} not found"
            )

        return self._map_row(row)

    # Generate Masked Card Number
    def _generate_card_number(self):

        last_four_digits = random.randint(1000, 9999)

        return f"**** **** **** {last_four_digits}"

    # Generate Expiry Date
    def _generate_expiry_date(self):

        today = date.today()

        expiry_date = date(
            today.year + 5,
            today.month,
            1
        )

        return expiry_date

    # Validate Transaction Amount
    def _validate_amount(self, amount):

        try:

            amount = Decimal(str(amount))

            if not amount.is_finite():

                raise InvalidTransactionAmountError(
                    "Invalid transaction amount"
                )

            amount = amount.quantize(Decimal("0.01"))

        except InvalidOperation:

            raise InvalidTransactionAmountError(
                "Invalid transaction amount"
            )

        if amount <= 0:

            raise InvalidTransactionAmountError(
                "Amount must be greater than zero"
            )

        return amount

    # ==========================================
    # GET ALL CARDS OF AN ACCOUNT
    # ==========================================

    def get_cards_by_account_id(self, account_id):

        cursor = self.connection.cursor()

        try:

            # Check Whether Account Exists
            self.account_service._get_account(
                cursor,
                account_id
            )

            # Update Expired Cards
            query = """
                UPDATE Card
                SET Status = 'Expired'
                WHERE AccountID = ?
                AND Status = 'Active'
                AND ExpiryDate < CAST(GETDATE() AS DATE)
            """

            cursor.execute(query, (account_id,))

            # Fetch Cards
            query = """
                SELECT CardID,
                       AccountID,
                       CardNumberMasked,
                       ExpiryDate,
                       Status
                FROM Card
                WHERE AccountID = ?
                ORDER BY CardID
            """

            cursor.execute(query, (account_id,))

            rows = cursor.fetchall()

            cards = []

            for row in rows:

                cards.append(
                    self._map_row(row)
                )

            self.connection.commit()

            return cards

        except Exception:

            self.connection.rollback()

            raise

        finally:

            cursor.close()

    # ==========================================
    # ISSUE NEW CARD
    # ==========================================

    def issue_card(self, account_id):

        cursor = self.connection.cursor()

        try:

            # Get and Lock Account
            account = self.account_service._get_account(
                cursor,
                account_id,
                lock=True
            )

            # Validate Account Status
            account._check_active()

            # Generate Card Details
            card_number = self._generate_card_number()

            expiry_date = self._generate_expiry_date()

            # Create Card Object
            card = Card(
                account_id=account_id,
                card_number_masked=card_number,
                expiry_date=expiry_date,
                status="Active"
            )

            # Insert Card into Database
            query = """
                INSERT INTO Card
                (
                    AccountID,
                    CardNumberMasked,
                    ExpiryDate,
                    Status
                )
                OUTPUT INSERTED.CardID
                VALUES (?, ?, ?, ?)
            """

            cursor.execute(
                query,
                (
                    card.account_id,
                    card.card_number_masked,
                    card.expiry_date,
                    card.status
                )
            )

            card_id = cursor.fetchone()[0]

            self.connection.commit()

            card.card_id = card_id

            return card

        except Exception:

            self.connection.rollback()

            raise

        finally:

            cursor.close()

    # ==========================================
    # BLOCK CARD
    # ==========================================

    def block_card(self, card_id):

        cursor = self.connection.cursor()

        try:

            # Get and Lock Card
            query = """
                SELECT CardID,
                       AccountID,
                       CardNumberMasked,
                       ExpiryDate,
                       Status
                FROM Card WITH (UPDLOCK, HOLDLOCK)
                WHERE CardID = ?
            """

            cursor.execute(query, (card_id,))

            row = cursor.fetchone()

            if row is None:

                raise ValueError(
                    f"Card {card_id} not found"
                )

            card = self._map_row(row)

            if card.status == "Blocked":

                raise ValueError(
                    "Card is already blocked"
                )

            # Block Card
            card.block()

            # Update Card Status
            query = """
                UPDATE Card
                SET Status = ?
                WHERE CardID = ?
            """

            cursor.execute(
                query,
                (
                    card.status,
                    card.card_id
                )
            )

            self.connection.commit()

            return True

        except Exception:

            self.connection.rollback()

            raise

        finally:

            cursor.close()

    # ==========================================
    # AUTHORIZE CARD TRANSACTION
    # ==========================================

    def authorize(self, card_id, amount):

        amount = self._validate_amount(amount)

        cursor = self.connection.cursor()

        expired = False

        try:

            # Get Card Details
            card = self._get_card(cursor, card_id)

            # Get and Lock Associated Account
            account = self.account_service._get_account(
                cursor,
                card.account_id,
                lock=True
            )

            # Get Latest Card Status and Lock Card
            query = """
                SELECT CardID,
                       AccountID,
                       CardNumberMasked,
                       ExpiryDate,
                       Status
                FROM Card WITH (UPDLOCK, HOLDLOCK)
                WHERE CardID = ?
            """

            cursor.execute(query, (card_id,))

            row = cursor.fetchone()

            if row is None:

                raise ValueError("Card not found")

            card = self._map_row(row)

            # Check Whether Card Is Blocked
            if card.status == "Blocked":

                raise CardExpiredError(
                    "Card is blocked"
                )

            # Check Card Expiry
            if card.is_expired():

                query = """
                    UPDATE Card
                    SET Status = 'Expired'
                    WHERE CardID = ?
                """

                cursor.execute(query, (card_id,))

                expired = True

            else:

                # Validate Account Status
                account._check_active()

                # Validate Card
                card.authorize_transaction(amount)

                # Calculate Available Funds
                if isinstance(account, CheckingAccount):

                    available_balance = account.available_funds

                else:

                    available_balance = account.balance

                # Check Sufficient Balance
                if amount > available_balance:

                    raise InsufficientBalanceError(
                        "Insufficient funds for card transaction"
                    )

            self.connection.commit()

        except Exception:

            self.connection.rollback()

            raise

        finally:

            cursor.close()

        if expired:

            raise CardExpiredError(
                "Card has expired"
            )

        return True