from datetime import datetime
from decimal import Decimal, InvalidOperation

from dao.interfaces import ITransactionService
from dao.account_service import AccountService
from dao.fraud_detection_service import FraudDetectionService

from entity.transaction import Transaction, TransferTransaction
from entity.account import SavingsAccount

from exception.exceptions import InvalidTransactionAmountError
from util.db_connection import DBConnection


class TransactionService(ITransactionService):

    def __init__(self, connection=None, fraud_service=None):

        if connection is None:
            self.connection = DBConnection.get_connection()
        else:
            self.connection = connection

        self.account_service = AccountService(self.connection)

        if fraud_service is None:

            self.fraud_service = FraudDetectionService(
                self.connection
            )

        else:

            self.fraud_service = fraud_service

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

    # Convert Database Row into Transaction Object
    def _map_row(self, row):

        if row[2] == "Transfer":

            return TransferTransaction(
                transaction_id=row[0],
                account_id=row[1],
                amount=row[3],
                transaction_date=row[4],
                related_account_id=row[5]
            )

        return Transaction(
            transaction_id=row[0],
            account_id=row[1],
            transaction_type=row[2],
            amount=row[3],
            transaction_date=row[4],
            related_account_id=row[5]
        )

    # Insert Transaction Record
    # No Separate Commit
    def _record_transaction(self, cursor, transaction):

        query = """
            INSERT INTO [Transaction]
            (
                AccountID,
                TransactionType,
                Amount,
                TransactionDate,
                RelatedAccountID
            )
            OUTPUT INSERTED.TransactionID
            VALUES (?, ?, ?, ?, ?)
        """

        cursor.execute(
            query,
            (
                transaction.account_id,
                transaction.transaction_type,
                transaction.amount,
                transaction.transaction_date,
                transaction.related_account_id
            )
        )

        transaction.transaction_id = cursor.fetchone()[0]

        return transaction

    # Evaluate Fraud Using the Same Cursor
    def _check_fraud(self, cursor, transaction):

        self.fraud_service.evaluate(
            transaction.transaction_id,
            cursor=cursor
        )

    # ==========================================
    # DEPOSIT
    # ==========================================

    def deposit(self, account_id, amount):

        amount = self._validate_amount(amount)

        cursor = self.connection.cursor()

        try:

            # Get and Lock Account
            account = self.account_service._get_account(
                cursor,
                account_id,
                lock=True
            )

            # Create Deposit Transaction
            transaction = Transaction(
                account_id=account_id,
                transaction_type="Deposit",
                amount=amount,
                account=account
            )

            # Execute Deposit
            transaction.execute()

            # Update Account Balance and Overdraft
            self.account_service._update_account(
                cursor,
                account
            )

            # Save Transaction
            self._record_transaction(
                cursor,
                transaction
            )

            # Check Fraud
            self._check_fraud(cursor, transaction)

            # Commit All Changes
            self.connection.commit()

            return transaction

        except Exception:

            self.connection.rollback()

            raise

        finally:

            cursor.close()

    # ==========================================
    # WITHDRAW
    # ==========================================

    def withdraw(self, account_id, amount):

        amount = self._validate_amount(amount)

        cursor = self.connection.cursor()

        try:

            # Get and Lock Account
            account = self.account_service._get_account(
                cursor,
                account_id,
                lock=True
            )

            # Create Withdrawal Transaction
            transaction = Transaction(
                account_id=account_id,
                transaction_type="Withdrawal",
                amount=amount,
                account=account
            )

            # Execute Withdrawal
            transaction.execute()

            # Update Balance and Overdraft
            self.account_service._update_account(
                cursor,
                account
            )

            # Save Transaction
            self._record_transaction(
                cursor,
                transaction
            )

            # Check Fraud
            self._check_fraud(cursor, transaction)

            # Commit All Changes
            self.connection.commit()

            return transaction

        except Exception:

            self.connection.rollback()

            raise

        finally:

            cursor.close()

    # ==========================================
    # TRANSFER
    # ==========================================

    def transfer(self, from_account_id, to_account_id, amount):

        amount = self._validate_amount(amount)

        from_account_id = int(from_account_id)
        to_account_id = int(to_account_id)

        if from_account_id == to_account_id:

            raise ValueError(
                "Source and destination accounts must be different"
            )

        cursor = self.connection.cursor()

        try:

            # Lock Accounts in Ascending ID Order
            # Reduces the Risk of Deadlocks
            if from_account_id < to_account_id:

                source_account = self.account_service._get_account(
                    cursor,
                    from_account_id,
                    lock=True
                )

                destination_account = self.account_service._get_account(
                    cursor,
                    to_account_id,
                    lock=True
                )

            else:

                destination_account = self.account_service._get_account(
                    cursor,
                    to_account_id,
                    lock=True
                )

                source_account = self.account_service._get_account(
                    cursor,
                    from_account_id,
                    lock=True
                )

            # Create Transfer Transaction
            transaction = TransferTransaction(
                account_id=from_account_id,
                related_account_id=to_account_id,
                amount=amount,
                source_account=source_account,
                related_account=destination_account
            )

            # Withdraw from Source and Deposit into Destination
            transaction.execute()

            # Update Source Account
            self.account_service._update_account(
                cursor,
                source_account
            )

            # Update Destination Account
            self.account_service._update_account(
                cursor,
                destination_account
            )

            # Save Transfer Record
            self._record_transaction(
                cursor,
                transaction
            )

            # Check Fraud
            self._check_fraud(cursor, transaction)

            # Single Commit for All Operations
            self.connection.commit()

            return transaction

        except Exception:

            # Rollback All Changes if Any Operation Fails
            self.connection.rollback()

            raise

        finally:

            cursor.close()

    # ==========================================
    # GET ACCOUNT STATEMENT
    # ==========================================

    def get_statement(self, account_id, from_date, to_date):

        if from_date is None or to_date is None:

            raise ValueError(
                "Start date and end date are required"
            )

        if isinstance(from_date, str):

            from_date = datetime.strptime(
                from_date, "%Y-%m-%d"
            ).date()

        if isinstance(to_date, str):

            to_date = datetime.strptime(
                to_date, "%Y-%m-%d"
            ).date()

        if isinstance(from_date, datetime):
            from_date = from_date.date()

        if isinstance(to_date, datetime):
            to_date = to_date.date()

        if from_date > to_date:

            raise ValueError(
                "Start date cannot be greater than end date"
            )

        cursor = self.connection.cursor()

        try:

            # Check Whether Account Exists
            self.account_service._get_account(
                cursor,
                account_id
            )

            # Fetch Incoming and Outgoing Transactions
            query = """
                SELECT TransactionID,
                       AccountID,
                       TransactionType,
                       Amount,
                       TransactionDate,
                       RelatedAccountID
                FROM [Transaction]
                WHERE
                    (
                        AccountID = ?
                        OR RelatedAccountID = ?
                    )
                AND TransactionDate >= ?
                AND TransactionDate < DATEADD(
                    DAY, 1, CAST(? AS DATE)
                )
                ORDER BY TransactionDate, TransactionID
            """

            cursor.execute(
                query,
                (
                    account_id,
                    account_id,
                    from_date,
                    to_date
                )
            )

            rows = cursor.fetchall()

            transactions = []

            for row in rows:

                transactions.append(
                    self._map_row(row)
                )

            self.connection.commit()

            return transactions

        except Exception:

            self.connection.rollback()

            raise

        finally:

            cursor.close()

    # ==========================================
    # APPLY MONTHLY INTEREST
    # ==========================================

    def apply_monthly_interest(self, account_id):

        cursor = self.connection.cursor()

        try:

            # Get and Lock Account
            account = self.account_service._get_account(
                cursor,
                account_id,
                lock=True
            )

            if not isinstance(account, SavingsAccount):

                raise ValueError(
                    "Interest is applicable only to savings accounts"
                )

            account._check_active()

            current_date = datetime.now()

            # Check Whether Interest Was Already Applied
            query = """
                SELECT COUNT(*)
                FROM [Transaction]
                WHERE AccountID = ?
                AND TransactionType = 'Interest'
                AND YEAR(TransactionDate) = ?
                AND MONTH(TransactionDate) = ?
            """

            cursor.execute(
                query,
                (
                    account_id,
                    current_date.year,
                    current_date.month
                )
            )

            count = cursor.fetchone()[0]

            if count > 0:

                raise ValueError(
                    "Interest already applied for this month"
                )

            # Calculate and Apply Interest
            interest = account.apply_monthly_interest()

            if interest <= 0:

                self.connection.commit()

                return None

            # Create Interest Transaction
            transaction = Transaction(
                account_id=account_id,
                transaction_type="Interest",
                amount=interest,
                transaction_date=current_date
            )

            # Update Account Balance
            self.account_service._update_account(
                cursor,
                account
            )

            # Save Interest Transaction
            self._record_transaction(
                cursor,
                transaction
            )

            self.connection.commit()

            return transaction

        except Exception:

            self.connection.rollback()

            raise

        finally:

            cursor.close()