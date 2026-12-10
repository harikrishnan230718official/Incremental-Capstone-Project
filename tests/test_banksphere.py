import unittest
from datetime import date, timedelta
from decimal import Decimal
from entity.customer import Customer
from entity.account import Account, SavingsAccount, CheckingAccount
from entity.transaction import Transaction, TransferTransaction
from entity.card import Card
from entity.branch import Branch
from entity.fraud_flag import FraudFlag
from exception.exceptions import (
    InsufficientBalanceError,
    InvalidTransactionAmountError,
    AccountFrozenError,
    AccountNotFoundError,
    CardExpiredError
)
import tempfile
import os
import pyodbc
from unittest.mock import MagicMock, patch
from datetime import date, datetime, timedelta
from dao.customer_service import CustomerService
from dao.account_service import AccountService
from dao.transaction_service import TransactionService
from dao.card_service import CardService
from dao.fraud_detection_service import FraudDetectionService
from dao.report_generator import ReportGenerator
from dao.database_context import DatabaseContext
from entity.account import SavingsAccount, CheckingAccount
from entity.transaction import Transaction
from util.db_connection import DBConnection
from util.property_util import PropertyUtil
from exception.exceptions import (
    DuplicateCustomerError,
    AccountNotFoundError,
    InsufficientBalanceError,
    InvalidTransactionAmountError,
    AccountFrozenError,
    CardExpiredError,
    DatabaseConnectionError,
    SuspiciousActivityError
)
from datetime import datetime
from dao.collection_service import CollectionService
from dao.concurrent_report_service import ConcurrentReportService
from exception.exceptions import (
    DuplicateCustomerError,
    DatabaseConnectionError
)

class TestSavingsAccount(unittest.TestCase):

    def setUp(self):

        self.account = SavingsAccount(
            account_id=101,
            customer_id=1,
            balance=10000,
            interest_rate=0.04
        )

    def test_deposit(self):

        self.account.deposit(2000)

        self.assertEqual(
            self.account.balance,
            Decimal("12000.00")
        )

    def test_withdraw(self):

        self.account.withdraw(3000)

        self.assertEqual(
            self.account.balance,
            Decimal("7000.00")
        )

    def test_insufficient_balance(self):

        with self.assertRaises(InsufficientBalanceError):

            self.account.withdraw(15000)

        self.assertEqual(
            self.account.balance,
            Decimal("10000.00")
        )

    def test_monthly_interest(self):

        interest = self.account.apply_monthly_interest()

        self.assertEqual(
            interest,
            Decimal("33.33")
        )

        self.assertEqual(
            self.account.balance,
            Decimal("10033.33")
        )

    def test_invalid_interest_rate(self):

        with self.assertRaises(ValueError):

            self.account.interest_rate = -0.05

        with self.assertRaises(ValueError):

            self.account.interest_rate = 1.5

    def test_invalid_amounts(self):
        for operation in (self.account.deposit, self.account.withdraw):
            for amount in (0, -1, -500):
                with self.subTest(operation=operation.__name__, amount=amount):
                    with self.assertRaises(InvalidTransactionAmountError) as error:
                        operation(amount)
                    self.assertTrue(str(error.exception).strip())
                    self.assertEqual(self.account.balance, Decimal("10000.00"))


class TestCheckingAccount(unittest.TestCase):

    def setUp(self):

        self.account = CheckingAccount(
            account_id=102,
            customer_id=2,
            balance=1000,
            overdraft_limit=500
        )

    def test_withdrawal_using_overdraft(self):

        self.account.withdraw(1300)

        self.assertEqual(
            self.account.balance,
            Decimal("0.00")
        )

        self.assertEqual(
            self.account.overdraft_used,
            Decimal("300.00")
        )

        self.assertEqual(
            self.account.remaining_overdraft,
            Decimal("200.00")
        )

    def test_overdraft_limit_exceeded(self):

        with self.assertRaises(InsufficientBalanceError):

            self.account.withdraw(1600)

        self.assertEqual(
            self.account.balance,
            Decimal("1000.00")
        )

        self.assertEqual(
            self.account.overdraft_used,
            Decimal("0.00")
        )


class TestTransferTransaction(unittest.TestCase):

    def setUp(self):

        self.source = SavingsAccount(
            account_id=101,
            customer_id=1,
            balance=10000
        )

        self.destination = SavingsAccount(
            account_id=102,
            customer_id=2,
            balance=5000
        )

    def test_transfer_same_account(self):

        transaction = TransferTransaction(
            source_account=self.source,
            related_account=self.source,
            amount=1000
        )

        with self.assertRaises(ValueError):

            transaction.execute()


class DatabaseTestCase(unittest.TestCase):

    def setUp(self):

        self.connection = MagicMock()

        self.cursor = MagicMock()

        self.connection.cursor.return_value = self.cursor

        self.cursor.rowcount = 1


class TestCustomerService(DatabaseTestCase):

    def setUp(self):

        super().setUp()

        self.service = CustomerService(self.connection)

        self.customer = Customer(
            first_name="Arun",
            last_name="Kumar",
            email="arun@gmail.com",
            national_id="NID1001"
        )

    def test_register_customer(self):

        self.cursor.fetchall.return_value = []

        self.cursor.fetchone.return_value = (11,)

        result = self.service.register_customer(
            self.customer
        )

        self.assertEqual(result.customer_id, 11)

        self.connection.commit.assert_called_once()

        self.connection.rollback.assert_not_called()

    def test_duplicate_customer(self):

        self.cursor.fetchall.return_value = [
            (1, "arun@gmail.com", "NID1001")
        ]

        with self.assertRaises(DuplicateCustomerError):

            self.service.register_customer(self.customer)

        self.connection.rollback.assert_called_once()

        self.connection.commit.assert_not_called()


class TestAccountService(DatabaseTestCase):

    def setUp(self):

        super().setUp()

        self.service = AccountService(self.connection)

        self.savings_row = (
            1,
            1,
            "Savings",
            Decimal("10000.00"),
            date.today(),
            "Active",
            Decimal("0.00"),
            Decimal("0.00"),
            Decimal("0.04")
        )

        self.checking_row = (
            2,
            2,
            "Checking",
            Decimal("0.00"),
            date.today(),
            "Active",
            Decimal("500.00"),
            Decimal("300.00"),
            Decimal("0.00")
        )

    def test_get_savings_account(self):

        self.cursor.fetchone.return_value = self.savings_row

        account = self.service.get_account_by_id(1)

        self.assertIsInstance(account, SavingsAccount)

        self.assertEqual(
            account.balance,
            Decimal("10000.00")
        )

    def test_account_not_found(self):

        self.cursor.fetchone.return_value = None

        with self.assertRaises(AccountNotFoundError):

            self.service.get_account_by_id(999)

        self.connection.rollback.assert_called_once()


class TestTransactionService(DatabaseTestCase):

    def setUp(self):

        super().setUp()

        self.fraud_service = MagicMock()

        self.service = TransactionService(
            self.connection,
            self.fraud_service
        )

        self.source = SavingsAccount(
            account_id=1,
            customer_id=1,
            balance=10000
        )

        self.destination = SavingsAccount(
            account_id=2,
            customer_id=2,
            balance=5000
        )

        self.service.account_service._get_account = MagicMock()

        self.service.account_service._update_account = MagicMock(
            return_value=True
        )

        self.cursor.fetchone.return_value = (101,)

    def test_frozen_account(self):

        self.source.status = "Frozen"

        self.service.account_service._get_account.return_value = (
            self.source
        )

        with self.assertRaises(AccountFrozenError):

            self.service.deposit(1, 1000)

        self.connection.rollback.assert_called_once()

    def test_successful_transfer(self):

        self.service.account_service._get_account.side_effect = [
            self.source,
            self.destination
        ]

        transaction = self.service.transfer(1, 2, 2000)

        self.assertEqual(
            self.source.balance,
            Decimal("8000.00")
        )

        self.assertEqual(
            self.destination.balance,
            Decimal("7000.00")
        )

        self.assertEqual(transaction.transaction_type, "Transfer")

        self.assertEqual(
            self.service.account_service._update_account.call_count,
            2
        )

        self.connection.commit.assert_called_once()

        self.connection.rollback.assert_not_called()

    def test_atomic_transfer_rollback(self):

        self.service.account_service._get_account.side_effect = [
            self.source,
            self.destination
        ]

        self.service.account_service._update_account.side_effect = [
            True,
            pyodbc.Error("Destination update failed")
        ]

        with self.assertRaises(pyodbc.Error):

            self.service.transfer(1, 2, 2000)

        self.connection.rollback.assert_called_once()

        self.connection.commit.assert_not_called()

    def test_closed_account(self):
        self.source.status = "Closed"
        self.service.account_service._get_account.return_value = self.source
        with self.assertRaises(AccountFrozenError):
            self.service.deposit(1, 1000)
        self.connection.rollback.assert_called_once()


class TestCardService(DatabaseTestCase):

    def setUp(self):

        super().setUp()

        self.service = CardService(self.connection)

        self.account = SavingsAccount(
            account_id=1,
            balance=5000
        )

        self.service.account_service._get_account = MagicMock(
            return_value=self.account
        )

        self.active_card_row = (
            1,
            1,
            "**** **** **** 1234",
            date.today() + timedelta(days=365),
            "Active"
        )

    def test_authorize_active_card(self):

        self.cursor.fetchone.return_value = self.active_card_row

        result = self.service.authorize(1, 1000)

        self.assertTrue(result)

        self.assertEqual(
            self.account.balance,
            Decimal("5000.00")
        )

    def test_authorize_expired_card(self):

        self.cursor.fetchone.return_value = (
            1,
            1,
            "**** **** **** 1234",
            date.today() - timedelta(days=1),
            "Active"
        )

        with self.assertRaises(CardExpiredError):

            self.service.authorize(1, 1000)

        self.connection.commit.assert_called_once()

    def test_authorize_blocked_card(self):

        self.cursor.fetchone.return_value = (
            1,
            1,
            "**** **** **** 1234",
            date.today() + timedelta(days=365),
            "Blocked"
        )

        with self.assertRaises(CardExpiredError):

            self.service.authorize(1, 1000)

        self.connection.rollback.assert_called_once()


class TestFraudDetectionService(DatabaseTestCase):

    def setUp(self):

        super().setUp()

        self.service = FraudDetectionService(
            self.connection
        )

        self.current_time = datetime.now()

    def test_four_transfers_not_suspicious(self):

        self.cursor.fetchone.return_value = (4,)

        result = self.service._check_velocity(
            self.cursor,
            1,
            self.current_time,
            101
        )

        self.assertFalse(result)

    def test_evaluate_rapid_transfer(self):

        self.cursor.fetchone.side_effect = [
            (
                101,
                1,
                "Transfer",
                Decimal("500.00"),
                self.current_time
            ),
            (5,),
            None,
            (
                1,
                101,
                "Five or more transfers within two minutes",
                self.current_time,
                False
            )
        ]

        flags = self.service.evaluate(101)

        self.assertEqual(len(flags), 1)

        self.assertIn("Five or more transfers", flags[0].reason)

    def test_suspicious_activity_exception(self):

        self.service.raise_on_suspicious = True

        self.cursor.fetchone.side_effect = [
            (
                101,
                1,
                "Deposit",
                Decimal("15000.00"),
                self.current_time
            ),
            None,
            (
                1,
                101,
                "High-value transaction detected",
                self.current_time,
                False
            )
        ]

        with self.assertRaises(SuspiciousActivityError):

            self.service.evaluate(101)

        self.connection.commit.assert_called_once()

        self.connection.rollback.assert_not_called()

    def test_get_unreviewed_flags(self):

        self.cursor.fetchall.return_value = [
            (
                1,
                101,
                "High-value transaction detected",
                self.current_time,
                False
            )
        ]

        flags = self.service.get_unreviewed_flags()

        self.assertEqual(len(flags), 1)

        self.assertFalse(flags[0].reviewed)

    def test_review_flag(self):

        self.cursor.fetchone.return_value = (
            1,
            101,
            "High-value transaction detected",
            self.current_time,
            False
        )

        result = self.service.review_flag(1)

        self.assertTrue(result)

        self.connection.commit.assert_called_once()

    def test_review_already_reviewed_flag(self):

        self.cursor.fetchone.return_value = (
            1,
            101,
            "High-value transaction detected",
            self.current_time,
            True
        )

        with self.assertRaises(ValueError):

            self.service.review_flag(1)

        self.connection.rollback.assert_called_once()


class TestReportGenerator(DatabaseTestCase):

    def setUp(self):

        super().setUp()

        self.service = ReportGenerator(self.connection)

    def test_account_statement_report(self):

        transactions = [
            Transaction(
                account_id=1,
                transaction_type="Deposit",
                amount=5000
            ),
            Transaction(
                account_id=1,
                transaction_type="Withdrawal",
                amount=2000
            ),
            Transaction(
                account_id=1,
                transaction_type="Transfer",
                related_account_id=2,
                amount=1000
            ),
            Transaction(
                account_id=2,
                transaction_type="Transfer",
                related_account_id=1,
                amount=500
            )
        ]

        self.service._tx_service.get_statement = MagicMock(
            return_value=transactions
        )

        report = self.service.generate_account_statement(
            1,
            "2026-01-01",
            "2026-01-31"
        )

        self.assertEqual(
            report["transaction_count"],
            4
        )

        self.assertEqual(
            report["total_inflow"],
            Decimal("5500.00")
        )

        self.assertEqual(
            report["total_outflow"],
            Decimal("3000.00")
        )

    def test_empty_account_statement_report(self):

        self.service._tx_service.get_statement = MagicMock(
            return_value=[]
        )

        report = self.service.generate_account_statement(
            1,
            "2026-01-01",
            "2026-01-31"
        )

        self.assertEqual(report["transaction_count"], 0)

        self.assertEqual(
            report["total_inflow"],
            Decimal("0.00")
        )

        self.assertEqual(
            report["total_outflow"],
            Decimal("0.00")
        )

    def test_empty_monthly_volume_report(self):

        self.cursor.fetchall.return_value = []

        reports = self.service.generate_monthly_volume()

        self.assertEqual(reports, [])


class TestDatabaseContext(unittest.TestCase):

    @patch("dao.database_context.DBConnection.get_connection")
    def test_context_connection(self, mock_get_connection):

        connection = MagicMock()

        mock_get_connection.return_value = connection

        context = DatabaseContext()

        self.assertEqual(
            context.connection,
            connection
        )

    @patch("dao.database_context.DBConnection.get_connection")
    def test_context_connection_failure(self, mock_get_connection):
        message = "Database connection failed"
        mock_get_connection.side_effect = DatabaseConnectionError(message)
        with self.assertRaises(DatabaseConnectionError) as error:
            DatabaseContext()
        self.assertEqual(str(error.exception), message)


class TestDBConnection(unittest.TestCase):

    @patch("util.db_connection.PropertyUtil.get_property_string")
    @patch("util.db_connection.pyodbc.connect")
    def test_successful_connection(
        self,
        mock_connect,
        mock_property_string
    ):

        mock_property_string.return_value = (
            "DRIVER={ODBC Driver 18 for SQL Server};"
            "SERVER=localhost,1433;"
            "DATABASE=BankSphereDB;"
        )

        connection = MagicMock()

        mock_connect.return_value = connection

        result = DBConnection.get_connection()

        self.assertEqual(result, connection)

        mock_connect.assert_called_once_with(
            mock_property_string.return_value,
            autocommit=False,
            timeout=10
        )

    @patch("util.db_connection.PropertyUtil.get_property_string")
    @patch("util.db_connection.pyodbc.connect")
    def test_database_connection_failure(
        self,
        mock_connect,
        mock_property_string
    ):

        mock_property_string.return_value = "Test connection string"

        mock_connect.side_effect = pyodbc.Error(
            "Login timeout expired"
        )

        with self.assertRaises(DatabaseConnectionError):

            DBConnection.get_connection()


class TestCollectionService(unittest.TestCase):

    def setUp(self):

        self.service = CollectionService()

        self.customer1 = Customer(
            customer_id=1,
            first_name="Arun",
            last_name="Kumar",
            email="arun@gmail.com",
            national_id="NID1001"
        )

        self.customer2 = Customer(
            customer_id=2,
            first_name="Hari",
            last_name="Krishnan",
            email="hari@gmail.com",
            national_id="NID1002"
        )

        self.account1 = SavingsAccount(
            account_id=101,
            customer_id=1,
            balance=20000
        )

        self.account2 = CheckingAccount(
            account_id=102,
            customer_id=2,
            balance=15000,
            overdraft_limit=5000
        )

        self.account3 = SavingsAccount(
            account_id=103,
            customer_id=1,
            balance=5000,
            status="Frozen"
        )

        self.transaction1 = Transaction(
            transaction_id=1,
            account_id=101,
            transaction_type="Deposit",
            amount=15000,
            transaction_date=datetime(2026, 1, 10)
        )

        self.transaction2 = Transaction(
            transaction_id=2,
            account_id=102,
            transaction_type="Withdrawal",
            amount=2000,
            transaction_date=datetime(2026, 1, 11)
        )

        self.transaction3 = Transaction(
            transaction_id=3,
            account_id=101,
            transaction_type="Deposit",
            amount=5000,
            transaction_date=datetime(2026, 1, 12)
        )

    def test_duplicate_national_id(self):

        self.service.add_customer(self.customer1)

        duplicate = Customer(
            customer_id=3,
            first_name="Ravi",
            last_name="Kumar",
            email="ravi@gmail.com",
            national_id="NID1001"
        )

        with self.assertRaises(DuplicateCustomerError):

            self.service.add_customer(duplicate)

    def test_sort_accounts_by_balance(self):

        self.service.add_account(self.account3)

        self.service.add_account(self.account1)

        self.service.add_account(self.account2)

        accounts = (
            self.service.sort_accounts_by_balance()
        )

        balances = [
            account.balance
            for account in accounts
        ]

        self.assertEqual(
            balances,
            [
                Decimal("20000.00"),
                Decimal("15000.00"),
                Decimal("5000.00")
            ]
        )


class TestConcurrentReportService(unittest.TestCase):

    def setUp(self):

        self.service = ConcurrentReportService()

        self.account_id = 1

        self.from_date = "2026-01-01"

        self.to_date = "2026-12-31"

        self.limit = 5

        self.statement_report = {
            "account_id": 1,
            "transaction_count": 2,
            "total_inflow": Decimal("10000.00"),
            "total_outflow": Decimal("2000.00"),
            "transactions": []
        }

        self.monthly_report = [
            {
                "month": "2026-01",
                "transaction_type": "Deposit",
                "transaction_count": 2,
                "total_volume": Decimal("10000.00")
            }
        ]

        self.spenders_report = [
            {
                "customer_id": 1,
                "customer_name": "Arun Kumar",
                "total_spent": Decimal("2000.00")
            }
        ]

        self.fraud_report = []

    def create_mock_report_generator(self):

        generator = MagicMock()

        generator.generate_account_statement.return_value = (
            self.statement_report
        )

        generator.generate_monthly_volume.return_value = (
            self.monthly_report
        )

        generator.generate_top_spenders.return_value = (
            self.spenders_report
        )

        generator.generate_unreviewed_fraud_report.return_value = (
            self.fraud_report
        )

        return generator

    @patch("dao.concurrent_report_service.DBConnection")
    @patch("dao.concurrent_report_service.ReportGenerator")
    def test_concurrent_reports(
        self,
        mock_generator,
        mock_db
    ):

        mock_db.get_connection.side_effect = [
            MagicMock(),
            MagicMock(),
            MagicMock(),
            MagicMock()
        ]

        mock_generator.side_effect = (
            lambda connection:
            self.create_mock_report_generator()
        )

        reports, execution_time = (
            self.service.generate_concurrent_reports(
                self.account_id,
                self.from_date,
                self.to_date,
                self.limit
            )
        )

        self.assertEqual(len(reports), 4)

        self.assertEqual(
            reports["Account Statement"],
            self.statement_report
        )

        self.assertEqual(
            reports["Monthly Volume"],
            self.monthly_report
        )

        self.assertEqual(
            reports["Top Spenders"],
            self.spenders_report
        )

        self.assertEqual(
            reports["Fraud Report"],
            []
        )

        self.assertGreaterEqual(execution_time, 0)

    @patch("dao.concurrent_report_service.DBConnection")
    @patch("dao.concurrent_report_service.ReportGenerator")
    def test_independent_database_connections(
        self,
        mock_generator,
        mock_db
    ):

        connections = [
            MagicMock(),
            MagicMock(),
            MagicMock(),
            MagicMock()
        ]

        mock_db.get_connection.side_effect = connections

        mock_generator.side_effect = (
            lambda connection:
            self.create_mock_report_generator()
        )

        self.service.generate_concurrent_reports(
            self.account_id,
            self.from_date,
            self.to_date,
            self.limit
        )

        self.assertEqual(
            mock_db.get_connection.call_count,
            4
        )

        self.assertEqual(
            mock_generator.call_count,
            4
        )

        self.assertEqual(
            mock_db.close_connection.call_count,
            4
        )

        used_connections = [
            call.args[0]
            for call in mock_generator.call_args_list
        ]

        self.assertEqual(
            len(set(used_connections)),
            4
        )

        for connection in connections:

            mock_db.close_connection.assert_any_call(
                connection
            )


if __name__ == "__main__":
    unittest.main()
