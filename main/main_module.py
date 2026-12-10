from decimal import Decimal

from dao.database_context import DatabaseContext
from dao.customer_service import CustomerService
from dao.account_service import AccountService
from dao.transaction_service import TransactionService
from dao.card_service import CardService
from dao.fraud_detection_service import FraudDetectionService
from dao.report_generator import ReportGenerator
from dao.concurrent_report_service import ConcurrentReportService
from dao.collection_service import main as collection_demo

from entity.customer import Customer
from entity.account import SavingsAccount, CheckingAccount

from exception.exceptions import BankSphereError
from util.db_connection import DBConnection


class MainModule:

    def __init__(self):

        self.db_context = DatabaseContext()

        connection = self.db_context.connection

        self.customer_service = CustomerService(connection)

        self.account_service = AccountService(connection)

        self.fraud_service = FraudDetectionService(connection)

        self.transaction_service = TransactionService(
            connection,
            self.fraud_service
        )

        self.card_service = CardService(connection)

        self.report_generator = ReportGenerator(connection)

        self.concurrent_report_service = ConcurrentReportService()

    # ==========================================
    # DISPLAY RECORDS
    # ==========================================

    def display_records(self, records):

        if not records:

            print("No records found")

            return

        for record in records:

            print(record)

            print("-" * 60)

    # ==========================================
    # CUSTOMER MANAGEMENT
    # ==========================================

    def customer_menu(self):

        while True:

            print("\n===== CUSTOMER MANAGEMENT =====")

            print("1. Register Customer")
            print("2. Get Customer by ID")
            print("3. Get Customer by National ID")
            print("4. Update Customer")
            print("5. Delete Customer")
            print("0. Back")

            choice = input("Enter your choice: ")

            try:

                if choice == "1":

                    first_name = input("Enter first name: ")
                    last_name = input("Enter last name: ")
                    email = input("Enter email: ")
                    national_id = input("Enter National ID: ")

                    customer = Customer(
                        first_name=first_name,
                        last_name=last_name,
                        email=email,
                        national_id=national_id
                    )

                    result = self.customer_service.register_customer(
                        customer
                    )

                    print("Customer registered successfully")

                    print(result)

                elif choice == "2":

                    customer_id = int(
                        input("Enter Customer ID: ")
                    )

                    customer = (
                        self.customer_service
                        .get_customer_by_id(customer_id)
                    )

                    if customer is None:

                        print("Customer not found")

                    else:

                        print(customer)

                elif choice == "3":

                    national_id = input("Enter National ID: ")

                    customer = (
                        self.customer_service
                        .get_customer_by_national_id(national_id)
                    )

                    if customer is None:

                        print("Customer not found")

                    else:

                        print(customer)

                elif choice == "4":

                    customer_id = int(
                        input("Enter Customer ID: ")
                    )

                    customer = (
                        self.customer_service
                        .get_customer_by_id(customer_id)
                    )

                    if customer is None:

                        print("Customer not found")

                        continue

                    customer.first_name = input(
                        "Enter new first name: "
                    )

                    customer.last_name = input(
                        "Enter new last name: "
                    )

                    customer.email = input(
                        "Enter new email: "
                    )

                    customer.national_id = input(
                        "Enter new National ID: "
                    )

                    result = self.customer_service.update_customer(
                        customer
                    )

                    if result:

                        print("Customer updated successfully")

                    else:

                        print("Customer update failed")

                elif choice == "5":

                    customer_id = int(
                        input("Enter Customer ID: ")
                    )

                    confirm = input(
                        "Confirm deletion (yes/no): "
                    )

                    if confirm.lower() != "yes":

                        print("Deletion cancelled")

                        continue

                    result = self.customer_service.delete_customer(
                        customer_id
                    )

                    if result:

                        print("Customer deleted successfully")

                    else:

                        print("Customer not found")

                elif choice == "0":

                    break

                else:

                    print("Invalid choice")

            except Exception as error:

                print("Error:", error)

    # ==========================================
    # ACCOUNT MANAGEMENT
    # ==========================================

    def account_menu(self):

        while True:

            print("\n===== ACCOUNT MANAGEMENT =====")

            print("1. Open Savings Account")
            print("2. Open Checking Account")
            print("3. Get Account by ID")
            print("4. Get Accounts by Customer ID")
            print("5. Update Account Status")
            print("6. Close Account")
            print("7. Update Interest Rate")
            print("8. Update Overdraft Limit")
            print("0. Back")

            choice = input("Enter your choice: ")

            try:

                if choice == "1":

                    customer_id = int(
                        input("Enter Customer ID: ")
                    )

                    balance = Decimal(
                        input("Enter initial balance: ")
                    )

                    account = SavingsAccount(
                        customer_id=customer_id,
                        balance=balance
                    )

                    result = self.account_service.open_account(
                        account
                    )

                    print("Savings account opened successfully")

                    print(result)

                elif choice == "2":

                    customer_id = int(
                        input("Enter Customer ID: ")
                    )

                    balance = Decimal(
                        input("Enter initial balance: ")
                    )

                    overdraft_limit = Decimal(
                        input("Enter overdraft limit: ")
                    )

                    account = CheckingAccount(
                        customer_id=customer_id,
                        balance=balance,
                        overdraft_limit=overdraft_limit
                    )

                    result = self.account_service.open_account(
                        account
                    )

                    print("Checking account opened successfully")

                    print(result)

                elif choice == "3":

                    account_id = int(
                        input("Enter Account ID: ")
                    )

                    account = (
                        self.account_service
                        .get_account_by_id(account_id)
                    )

                    print(account)

                elif choice == "4":

                    customer_id = int(
                        input("Enter Customer ID: ")
                    )

                    accounts = (
                        self.account_service
                        .get_accounts_by_customer_id(customer_id)
                    )

                    self.display_records(accounts)

                elif choice == "5":

                    account_id = int(
                        input("Enter Account ID: ")
                    )

                    account = (
                        self.account_service
                        .get_account_by_id(account_id)
                    )

                    print("1. Active")
                    print("2. Frozen")

                    status_choice = input(
                        "Enter status choice: "
                    )

                    if status_choice == "1":

                        account.status = "Active"

                    elif status_choice == "2":

                        account.status = "Frozen"

                    else:

                        print("Invalid status")

                        continue

                    self.account_service.update_account(account)

                    print("Account status updated successfully")

                elif choice == "6":

                    account_id = int(
                        input("Enter Account ID: ")
                    )

                    confirm = input(
                        "Confirm account closure (yes/no): "
                    )

                    if confirm.lower() != "yes":

                        print("Account closure cancelled")

                        continue

                    self.account_service.close_account(account_id)

                    print("Account closed successfully")

                elif choice == "7":

                    account_id = int(
                        input("Enter Account ID: ")
                    )

                    account = (
                        self.account_service
                        .get_account_by_id(account_id)
                    )

                    if not isinstance(account, SavingsAccount):

                        print(
                            "Only savings accounts have interest rates"
                        )

                        continue

                    rate = Decimal(
                        input("Enter interest rate (example 0.04): ")
                    )

                    account.interest_rate = rate

                    self.account_service.update_account(account)

                    print("Interest rate updated successfully")

                elif choice == "8":

                    account_id = int(
                        input("Enter Account ID: ")
                    )

                    account = (
                        self.account_service
                        .get_account_by_id(account_id)
                    )

                    if not isinstance(account, CheckingAccount):

                        print(
                            "Only checking accounts have overdraft limits"
                        )

                        continue

                    limit = Decimal(
                        input("Enter new overdraft limit: ")
                    )

                    account.overdraft_limit = limit

                    self.account_service.update_account(account)

                    print("Overdraft limit updated successfully")

                elif choice == "0":

                    break

                else:

                    print("Invalid choice")

            except Exception as error:

                print("Error:", error)

    # ==========================================
    # TRANSACTION MANAGEMENT
    # ==========================================

    def transaction_menu(self):

        while True:

            print("\n===== TRANSACTION MANAGEMENT =====")

            print("1. Deposit Money")
            print("2. Withdraw Money")
            print("3. Transfer Money")
            print("4. View Account Statement")
            print("5. Apply Monthly Interest")
            print("0. Back")

            choice = input("Enter your choice: ")

            try:

                if choice == "1":

                    account_id = int(
                        input("Enter Account ID: ")
                    )

                    amount = Decimal(
                        input("Enter deposit amount: ")
                    )

                    transaction = self.transaction_service.deposit(
                        account_id,
                        amount
                    )

                    print("Deposit successful")

                    print(transaction)

                elif choice == "2":

                    account_id = int(
                        input("Enter Account ID: ")
                    )

                    amount = Decimal(
                        input("Enter withdrawal amount: ")
                    )

                    transaction = self.transaction_service.withdraw(
                        account_id,
                        amount
                    )

                    print("Withdrawal successful")

                    print(transaction)

                elif choice == "3":

                    from_account_id = int(
                        input("Enter source Account ID: ")
                    )

                    to_account_id = int(
                        input("Enter destination Account ID: ")
                    )

                    amount = Decimal(
                        input("Enter transfer amount: ")
                    )

                    transaction = self.transaction_service.transfer(
                        from_account_id,
                        to_account_id,
                        amount
                    )

                    print("Transfer successful")

                    print(transaction)

                elif choice == "4":

                    account_id = int(
                        input("Enter Account ID: ")
                    )

                    from_date = input(
                        "Enter start date (YYYY-MM-DD): "
                    )

                    to_date = input(
                        "Enter end date (YYYY-MM-DD): "
                    )

                    transactions = (
                        self.transaction_service.get_statement(
                            account_id,
                            from_date,
                            to_date
                        )
                    )

                    self.display_records(transactions)

                elif choice == "5":

                    account_id = int(
                        input("Enter savings Account ID: ")
                    )

                    transaction = (
                        self.transaction_service
                        .apply_monthly_interest(account_id)
                    )

                    if transaction is None:

                        print("No interest amount to credit")

                    else:

                        print(
                            "Monthly interest credited successfully"
                        )

                        print(transaction)

                elif choice == "0":

                    break

                else:

                    print("Invalid choice")

            except Exception as error:

                print("Error:", error)

    # ==========================================
    # CARD MANAGEMENT
    # ==========================================

    def card_menu(self):

        while True:

            print("\n===== CARD MANAGEMENT =====")

            print("1. Issue Card")
            print("2. View Cards by Account ID")
            print("3. Block Card")
            print("4. Authorize Card Transaction")
            print("0. Back")

            choice = input("Enter your choice: ")

            try:

                if choice == "1":

                    account_id = int(
                        input("Enter Account ID: ")
                    )

                    card = self.card_service.issue_card(
                        account_id
                    )

                    print("Card issued successfully")

                    print(card)

                elif choice == "2":

                    account_id = int(
                        input("Enter Account ID: ")
                    )

                    cards = (
                        self.card_service
                        .get_cards_by_account_id(account_id)
                    )

                    self.display_records(cards)

                elif choice == "3":

                    card_id = int(
                        input("Enter Card ID: ")
                    )

                    self.card_service.block_card(card_id)

                    print("Card blocked successfully")

                elif choice == "4":

                    card_id = int(
                        input("Enter Card ID: ")
                    )

                    amount = Decimal(
                        input("Enter transaction amount: ")
                    )

                    result = self.card_service.authorize(
                        card_id,
                        amount
                    )

                    if result:

                        print(
                            "Card transaction authorized successfully"
                        )

                        print("No money has been deducted")

                elif choice == "0":

                    break

                else:

                    print("Invalid choice")

            except Exception as error:

                print("Error:", error)

    # ==========================================
    # FRAUD DETECTION MANAGEMENT
    # ==========================================

    def fraud_menu(self):

        while True:

            print("\n===== FRAUD DETECTION =====")

            print("1. Evaluate Transaction")
            print("2. View Unreviewed Fraud Flags")
            print("3. Review Fraud Flag")
            print("0. Back")

            choice = input("Enter your choice: ")

            try:

                if choice == "1":

                    transaction_id = int(
                        input("Enter Transaction ID: ")
                    )

                    flags = self.fraud_service.evaluate(
                        transaction_id
                    )

                    if flags:

                        print("Suspicious activity detected")

                        self.display_records(flags)

                    else:

                        print("No new fraud flags created")

                elif choice == "2":

                    flags = (
                        self.fraud_service
                        .get_unreviewed_flags()
                    )

                    self.display_records(flags)

                elif choice == "3":

                    flag_id = int(
                        input("Enter Fraud Flag ID: ")
                    )

                    self.fraud_service.review_flag(flag_id)

                    print("Fraud flag reviewed successfully")

                elif choice == "0":

                    break

                else:

                    print("Invalid choice")

            except Exception as error:

                print("Error:", error)

    # ==========================================
    # ACCOUNT STATEMENT REPORT
    # ==========================================

    def display_account_statement(self):

        account_id = int(
            input("Enter Account ID: ")
        )

        from_date = input(
            "Enter start date (YYYY-MM-DD): "
        )

        to_date = input(
            "Enter end date (YYYY-MM-DD): "
        )

        report = (
            self.report_generator.generate_account_statement(
                account_id,
                from_date,
                to_date
            )
        )

        print("\n===== ACCOUNT STATEMENT =====")

        print("Account ID:", report["account_id"])

        print("From Date:", report["from_date"])

        print("To Date:", report["to_date"])

        print("Total Transactions:", report["transaction_count"])

        print("Total Inflow:", report["total_inflow"])

        print("Total Outflow:", report["total_outflow"])

        print("\nTransaction Details:")

        self.display_records(report["transactions"])

    # ==========================================
    # MONTHLY VOLUME REPORT
    # ==========================================

    def display_monthly_volume(self):

        reports = (
            self.report_generator.generate_monthly_volume()
        )

        print("\n===== MONTHLY TRANSACTION VOLUME =====")

        if not reports:

            print("No transactions found")

            return

        for report in reports:

            print("Month:", report["month"])

            print("Transaction Type:", report["transaction_type"])

            print("Transaction Count:", report["transaction_count"])

            print("Total Volume:", report["total_volume"])

            print("-" * 60)

    # ==========================================
    # TOP SPENDERS REPORT
    # ==========================================

    def display_top_spenders(self):

        limit = int(
            input("Enter number of top customers: ")
        )

        reports = (
            self.report_generator.generate_top_spenders(limit)
        )

        print("\n===== TOP SPENDING CUSTOMERS =====")

        if not reports:

            print("No records found")

            return

        rank = 1

        for report in reports:

            print("Rank:", rank)

            print("Customer ID:", report["customer_id"])

            print("Customer Name:", report["customer_name"])

            print("Total Spent:", report["total_spent"])

            print("-" * 60)

            rank += 1

    # ==========================================
    # FRAUD REPORT
    # ==========================================

    def display_fraud_report(self):

        flags = (
            self.report_generator
            .generate_unreviewed_fraud_report()
        )

        print("\n===== UNREVIEWED FRAUD REPORT =====")

        print("Total Unreviewed Flags:", len(flags))

        self.display_records(flags)

    # ==========================================
    # REPORT MANAGEMENT
    # ==========================================

    def report_menu(self):

        while True:

            print("\n===== REPORTS AND ANALYTICS =====")

            print("1. Account Statement Report")
            print("2. Monthly Transaction Volume")
            print("3. Top Spending Customers")
            print("4. Unreviewed Fraud Report")
            print("5. Generate All Reports")
            print("0. Back")

            choice = input("Enter your choice: ")

            try:

                if choice == "1":

                    self.display_account_statement()

                elif choice == "2":

                    self.display_monthly_volume()

                elif choice == "3":

                    self.display_top_spenders()

                elif choice == "4":

                    self.display_fraud_report()

                elif choice == "5":

                    self.display_account_statement()

                    self.display_monthly_volume()

                    self.display_top_spenders()

                    self.display_fraud_report()

                elif choice == "0":

                    break

                else:

                    print("Invalid choice")

            except Exception as error:

                print("Error:", error)

    # ==========================================
    # DATABASE CONTEXT DEMONSTRATION
    # ==========================================

    def database_menu(self):

        while True:

            print("\n===== DATABASE MANAGEMENT =====")

            print("1. Test Database Connection")
            print("2. Display Table Record Counts")
            print("3. Context Manager Demonstration")
            print("0. Back")

            choice = input("Enter your choice: ")

            try:

                if choice == "1":

                    DBConnection.test_connection()

                elif choice == "2":

                    tables = [
                        "Customer",
                        "Account",
                        "[Transaction]",
                        "Branch",
                        "Card",
                        "FraudFlag"
                    ]

                    with DatabaseContext() as context:

                        cursor = context.get_cursor()

                        try:

                            for table in tables:

                                query = (
                                    f"SELECT COUNT(*) FROM {table}"
                                )

                                cursor.execute(query)

                                count = cursor.fetchone()[0]

                                print(table, ":", count)

                        finally:

                            cursor.close()

                elif choice == "3":

                    with DatabaseContext() as context:

                        cursor = context.get_cursor()

                        try:

                            cursor.execute("SELECT DB_NAME()")

                            database_name = cursor.fetchone()[0]

                            print(
                                "Connected Database:",
                                database_name
                            )

                        finally:

                            cursor.close()

                    print(
                        "Context manager completed successfully"
                    )

                    print("Connection closed automatically")

                elif choice == "0":

                    break

                else:

                    print("Invalid choice")

            except Exception as error:

                print("Error:", error)

    # ==========================================
    # OOP DEMONSTRATION
    # ==========================================

    def oop_demo(self):

        print("\n===== OOP DEMONSTRATION =====")

        print("\nSavings Account:")

        savings = SavingsAccount(
            account_id=101,
            customer_id=1,
            balance=10000
        )

        print(savings)

        savings.deposit(2000)

        print("After deposit:", savings.balance)

        savings.withdraw(1000)

        print("After withdrawal:", savings.balance)

        interest = savings.apply_monthly_interest()

        print("Monthly Interest:", interest)

        print("Final Balance:", savings.balance)

        print("\nChecking Account:")

        checking = CheckingAccount(
            account_id=102,
            customer_id=2,
            balance=1000,
            overdraft_limit=500
        )

        print(checking)

        checking.withdraw(1300)

        print("After withdrawal:")

        print("Balance:", checking.balance)

        print("Overdraft Used:", checking.overdraft_used)

        print(
            "Remaining Overdraft:",
            checking.remaining_overdraft
        )

        checking.deposit(500)

        print("After depositing 500:")

        print("Balance:", checking.balance)

        print("Overdraft Used:", checking.overdraft_used)

        print("\nPolymorphism Demonstration:")

        accounts = [savings, checking]

        for account in accounts:

            account.deposit(100)

            print(account)

        print("\nException Handling Demonstration:")

        try:

            savings.withdraw(1000000)

        except BankSphereError as error:

            print("Custom Exception:", error)

        print("\nOOP demonstration completed")

        print("Demo accounts are not saved in the database")

    # ==========================================
    # CONCURRENT REPORT DEMONSTRATION
    # ==========================================

    def concurrent_report_demo(self):

        try:

            print("\n===== CONCURRENT REPORT GENERATION =====")

            account_id = int(
                input("Enter Account ID: ")
            )

            from_date = input(
                "Enter start date (YYYY-MM-DD): "
            )

            to_date = input(
                "Enter end date (YYYY-MM-DD): "
            )

            limit = int(
                input("Enter number of top customers: ")
            )

            self.concurrent_report_service.compare_performance(
                account_id,
                from_date,
                to_date,
                limit
            )

        except Exception as error:

            print("Error:", error)

    # ==========================================
    # COLLECTION DEMONSTRATION
    # ==========================================

    def collection_service_demo(self):

        try:

            print("\n===== COLLECTION DEMONSTRATION =====")

            collection_demo()

        except Exception as error:

            print("Error:", error)

    # ==========================================
    # MAIN MENU
    # ==========================================

    def run(self):

        while True:

            print("\n" + "=" * 60)

            print("          BANKSPHERE DIGITAL BANKING SYSTEM")

            print("=" * 60)

            print("1. Customer Management")
            print("2. Account Management")
            print("3. Transaction Management")
            print("4. Card Management")
            print("5. Fraud Detection")
            print("6. Reports and Analytics")
            print("7. Database Management")
            print("8. OOP Demonstration")
            print("9. Concurrent Report Demonstration")
            print("10. Collection Demonstration")
            print("0. Exit")

            print("=" * 60)

            choice = input("Enter your choice: ")

            if choice == "1":

                self.customer_menu()

            elif choice == "2":

                self.account_menu()

            elif choice == "3":

                self.transaction_menu()

            elif choice == "4":

                self.card_menu()

            elif choice == "5":

                self.fraud_menu()

            elif choice == "6":

                self.report_menu()

            elif choice == "7":

                self.database_menu()

            elif choice == "8":

                self.oop_demo()

            elif choice == "9":

                self.concurrent_report_demo()

            elif choice == "10":

                self.collection_service_demo()

            elif choice == "0":

                print("\nThank you for using BankSphere")

                break

            else:

                print("Invalid choice. Please try again.")

    # ==========================================
    # CLOSE APPLICATION
    # ==========================================

    def close(self):

        self.db_context.close()


# ==========================================
# MAIN FUNCTION
# ==========================================

def main():

    application = None

    try:

        application = MainModule()

        application.run()

    except BankSphereError as error:

        print("BankSphere Error:", error)

    except KeyboardInterrupt:

        print("\nApplication stopped by user")

    except Exception as error:

        print("Application Error:", error)

    finally:

        if application is not None:

            try:

                application.close()

                print("Database connection closed")

            except Exception as error:

                print("Connection closing error:", error)


if __name__ == "__main__":

    main()