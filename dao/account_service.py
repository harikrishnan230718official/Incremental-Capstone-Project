from decimal import Decimal

from dao.interfaces import IAccountService
from entity.account import SavingsAccount, CheckingAccount
from exception.exceptions import AccountNotFoundError
from util.db_connection import DBConnection


class AccountService(IAccountService):

    def __init__(self, connection=None):

        if connection is None:
            self.connection = DBConnection.get_connection()
        else:
            self.connection = connection

    # Convert Database Row into Account Object
    def _map_row(self, row):

        if row[2] == "Checking":

            return CheckingAccount(
                account_id=row[0],
                customer_id=row[1],
                balance=row[3],
                opened_date=row[4],
                status=row[5],
                overdraft_limit=row[6],
                overdraft_used=row[7]
            )

        elif row[2] == "Savings":

            return SavingsAccount(
                account_id=row[0],
                customer_id=row[1],
                balance=row[3],
                opened_date=row[4],
                status=row[5],
                interest_rate=row[8]
            )

        else:

            raise ValueError("Invalid account type")

    # Get Overdraft and Interest Details
    def _get_account_details(self, account):

        overdraft_limit = Decimal("0.00")
        overdraft_used = Decimal("0.00")
        interest_rate = Decimal("0.00")

        if isinstance(account, CheckingAccount):

            overdraft_limit = account.overdraft_limit
            overdraft_used = account.overdraft_used

        elif isinstance(account, SavingsAccount):

            interest_rate = account.interest_rate

        else:

            raise ValueError("Invalid account type")

        return overdraft_limit, overdraft_used, interest_rate

    # Get Account Using Existing Cursor
    # Used by TransactionService
    def _get_account(self, cursor, account_id, lock=False):

        if lock:

            query = """
                SELECT AccountID, CustomerID, AccountType,
                       Balance, OpenedDate, Status,
                       OverdraftLimit, OverdraftUsed,
                       InterestRate
                FROM Account WITH (UPDLOCK, HOLDLOCK)
                WHERE AccountID = ?
            """

        else:

            query = """
                SELECT AccountID, CustomerID, AccountType,
                       Balance, OpenedDate, Status,
                       OverdraftLimit, OverdraftUsed,
                       InterestRate
                FROM Account
                WHERE AccountID = ?
            """

        cursor.execute(query, (account_id,))

        row = cursor.fetchone()

        if row is None:

            raise AccountNotFoundError(
                f"Account with ID {account_id} not found"
            )

        return self._map_row(row)

    # Get Account by ID
    def get_account_by_id(self, account_id):

        cursor = self.connection.cursor()

        try:

            account = self._get_account(cursor, account_id)

            self.connection.commit()

            return account

        except Exception:

            self.connection.rollback()
            raise

        finally:

            cursor.close()

    # Get All Accounts of a Customer
    def get_accounts_by_customer_id(self, customer_id):

        cursor = self.connection.cursor()

        try:

            query = """
                SELECT AccountID, CustomerID, AccountType,
                       Balance, OpenedDate, Status,
                       OverdraftLimit, OverdraftUsed,
                       InterestRate
                FROM Account
                WHERE CustomerID = ?
                ORDER BY AccountID
            """

            cursor.execute(query, (customer_id,))

            rows = cursor.fetchall()

            accounts = []

            for row in rows:

                accounts.append(self._map_row(row))

            self.connection.commit()

            return accounts

        except Exception:

            self.connection.rollback()
            raise

        finally:

            cursor.close()

    # Open New Account
    def open_account(self, account_data):

        if account_data.account_id is not None:

            raise ValueError(
                "New account must not have an Account ID"
            )

        if account_data.customer_id is None:

            raise ValueError("Customer ID is required")

        if account_data.status != "Active":

            raise ValueError("New account must be active")

        cursor = self.connection.cursor()

        try:

            # Check Whether Customer Exists
            query = """
                SELECT CustomerID
                FROM Customer
                WHERE CustomerID = ?
            """

            cursor.execute(
                query,
                (account_data.customer_id,)
            )

            if cursor.fetchone() is None:

                raise ValueError("Customer not found")

            # Get Account-Specific Details
            overdraft_limit, overdraft_used, interest_rate = (
                self._get_account_details(account_data)
            )

            if overdraft_used > 0:

                raise ValueError(
                    "New account cannot have existing overdraft debt"
                )

            # Insert New Account
            query = """
                INSERT INTO Account
                (
                    CustomerID,
                    AccountType,
                    Balance,
                    OpenedDate,
                    Status,
                    OverdraftLimit,
                    OverdraftUsed,
                    InterestRate
                )
                OUTPUT INSERTED.AccountID
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """

            cursor.execute(
                query,
                (
                    account_data.customer_id,
                    account_data.account_type,
                    account_data.balance,
                    account_data.opened_date,
                    account_data.status,
                    overdraft_limit,
                    overdraft_used,
                    interest_rate
                )
            )

            account_id = cursor.fetchone()[0]

            self.connection.commit()

            account_data.account_id = account_id

            return account_data

        except Exception:

            self.connection.rollback()
            raise

        finally:

            cursor.close()

    # Update Account Using Existing Cursor
    # Used by TransactionService
    # No Commit or Rollback Here
    def _update_account(self, cursor, account_data):

        overdraft_limit, overdraft_used, interest_rate = (
            self._get_account_details(account_data)
        )

        query = """
            UPDATE Account
            SET Balance = ?,
                Status = ?,
                OverdraftLimit = ?,
                OverdraftUsed = ?,
                InterestRate = ?
            WHERE AccountID = ?
        """

        cursor.execute(
            query,
            (
                account_data.balance,
                account_data.status,
                overdraft_limit,
                overdraft_used,
                interest_rate,
                account_data.account_id
            )
        )

        if cursor.rowcount == 0:

            raise AccountNotFoundError(
                f"Account {account_data.account_id} not found"
            )

        return True

    # Update Existing Account Details
    def update_account(self, account_data):

        if account_data.account_id is None:

            raise ValueError("Account ID is required")

        cursor = self.connection.cursor()

        try:

            existing_account = self._get_account(
                cursor,
                account_data.account_id,
                lock=True
            )

            if existing_account.account_type != account_data.account_type:

                raise ValueError("Account type cannot be changed")

            if existing_account.customer_id != account_data.customer_id:

                raise ValueError("Account owner cannot be changed")

            if existing_account.status == "Closed":

                raise ValueError("Closed account cannot be updated")

            if existing_account.balance != account_data.balance:

                raise ValueError(
                    "Use TransactionService to change balance"
                )

            if isinstance(existing_account, CheckingAccount):

                if existing_account.overdraft_used != account_data.overdraft_used:

                    raise ValueError(
                        "Use TransactionService to change overdraft usage"
                    )

            if account_data.status == "Closed":

                raise ValueError(
                    "Use close_account() to close an account"
                )

            updated = self._update_account(
                cursor,
                account_data
            )

            self.connection.commit()

            return updated

        except Exception:

            self.connection.rollback()
            raise

        finally:

            cursor.close()

    # Close Account
    def close_account(self, account_id):

        cursor = self.connection.cursor()

        try:

            account = self._get_account(
                cursor,
                account_id,
                lock=True
            )

            if account.status == "Closed":

                raise ValueError("Account is already closed")

            if account.balance > 0:

                raise ValueError(
                    "Withdraw remaining balance before closing account"
                )

            if isinstance(account, CheckingAccount):

                if account.overdraft_used > 0:

                    raise ValueError(
                        "Repay overdraft amount before closing account"
                    )

            # Close Account
            account.status = "Closed"

            self._update_account(cursor, account)

            # Block Active Cards Associated with Account
            query = """
                UPDATE Card
                SET Status = 'Blocked'
                WHERE AccountID = ?
                AND Status = 'Active'
            """

            cursor.execute(query, (account_id,))

            self.connection.commit()

            return True

        except Exception:

            self.connection.rollback()
            raise

        finally:

            cursor.close()