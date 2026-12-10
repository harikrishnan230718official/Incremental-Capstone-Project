from collections import deque
from decimal import Decimal

from exception.exceptions import DuplicateCustomerError


class CollectionService:

    def __init__(self):

        self.customers = {}

        self.accounts = {}

        self.transactions = []

        self.national_ids = set()

        self.pending_transactions = deque()

    # ==========================================
    # DICTIONARY AND SET - CUSTOMER MANAGEMENT
    # ==========================================

    def add_customer(self, customer):

        if customer.customer_id in self.customers:

            raise DuplicateCustomerError(
                "Customer ID already exists"
            )

        if customer.national_id in self.national_ids:

            raise DuplicateCustomerError(
                "National ID already exists"
            )

        self.customers[customer.customer_id] = customer

        self.national_ids.add(customer.national_id)

        return True

    def get_customer(self, customer_id):

        return self.customers.get(customer_id)

    def get_all_customers(self):

        return list(self.customers.values())

    # ==========================================
    # DICTIONARY - ACCOUNT MANAGEMENT
    # ==========================================

    def add_account(self, account):

        if account.account_id in self.accounts:

            raise ValueError("Account already exists")

        self.accounts[account.account_id] = account

        return True

    def get_account(self, account_id):

        return self.accounts.get(account_id)

    def get_all_accounts(self):

        return list(self.accounts.values())

    # ==========================================
    # FILTERING ACCOUNTS
    # ==========================================

    def get_active_accounts(self):

        return [
            account
            for account in self.accounts.values()
            if account.status == "Active"
        ]

    def get_accounts_by_customer(self, customer_id):

        return [
            account
            for account in self.accounts.values()
            if account.customer_id == customer_id
        ]

    def get_accounts_by_type(self, account_type):

        return [
            account
            for account in self.accounts.values()
            if account.account_type == account_type
        ]

    # ==========================================
    # SORTING ACCOUNTS
    # ==========================================

    def sort_accounts_by_balance(self):

        return sorted(
            self.accounts.values(),
            key=lambda account: account.balance,
            reverse=True
        )

    # ==========================================
    # LIST - TRANSACTION MANAGEMENT
    # ==========================================

    def add_transaction(self, transaction):

        self.transactions.append(transaction)

        return True

    def get_all_transactions(self):

        return list(self.transactions)

    def get_transactions_by_account(self, account_id):

        return [
            transaction
            for transaction in self.transactions
            if transaction.account_id == account_id
            or transaction.related_account_id == account_id
        ]

    def get_high_value_transactions(self, minimum_amount=10000):

        minimum_amount = Decimal(str(minimum_amount))

        return [
            transaction
            for transaction in self.transactions
            if transaction.amount >= minimum_amount
        ]

    # ==========================================
    # SORTING TRANSACTIONS
    # ==========================================

    def sort_transactions_by_amount(self):

        return sorted(
            self.transactions,
            key=lambda transaction: transaction.amount,
            reverse=True
        )

    def sort_transactions_by_date(self):

        return sorted(
            self.transactions,
            key=lambda transaction: transaction.transaction_date,
            reverse=True
        )

    # ==========================================
    # GROUPING TRANSACTIONS USING DICTIONARY
    # ==========================================

    def group_transactions_by_type(self):

        grouped_transactions = {}

        for transaction in self.transactions:

            transaction_type = transaction.transaction_type

            if transaction_type not in grouped_transactions:

                grouped_transactions[transaction_type] = []

            grouped_transactions[transaction_type].append(
                transaction
            )

        return grouped_transactions

    # ==========================================
    # TRANSACTION AGGREGATION
    # ==========================================

    def calculate_total_transaction_amount(self):

        total = Decimal("0.00")

        for transaction in self.transactions:

            total += transaction.amount

        return total

    def calculate_amount_by_type(self):

        totals = {}

        for transaction in self.transactions:

            transaction_type = transaction.transaction_type

            if transaction_type not in totals:

                totals[transaction_type] = Decimal("0.00")

            totals[transaction_type] += transaction.amount

        return totals

    def count_transactions_by_type(self):

        counts = {}

        for transaction in self.transactions:

            transaction_type = transaction.transaction_type

            if transaction_type not in counts:

                counts[transaction_type] = 0

            counts[transaction_type] += 1

        return counts

    # ==========================================
    # SET - UNIQUE ACCOUNT TYPES
    # ==========================================

    def get_unique_account_types(self):

        return {
            account.account_type
            for account in self.accounts.values()
        }

    def get_unique_transaction_types(self):

        return {
            transaction.transaction_type
            for transaction in self.transactions
        }

    # ==========================================
    # DEQUE - PENDING TRANSACTION QUEUE
    # ==========================================

    def enqueue_transaction(self, transaction):

        self.pending_transactions.append(transaction)

        return True

    def dequeue_transaction(self):

        if not self.pending_transactions:

            return None

        return self.pending_transactions.popleft()

    def get_pending_transactions(self):

        return list(self.pending_transactions)

    def get_pending_count(self):

        return len(self.pending_transactions)


# ==========================================
# MAIN FUNCTION - COLLECTION DEMONSTRATION
# ==========================================

def main():

    from entity.customer import Customer
    from entity.account import SavingsAccount, CheckingAccount
    from entity.transaction import Transaction

    service = CollectionService()

    # Create Customers

    customer1 = Customer(
        customer_id=1,
        first_name="Arun",
        last_name="Kumar",
        email="arun@gmail.com",
        national_id="NID1001"
    )

    customer2 = Customer(
        customer_id=2,
        first_name="Hari",
        last_name="Krishnan",
        email="hari@gmail.com",
        national_id="NID1002"
    )

    service.add_customer(customer1)

    service.add_customer(customer2)

    # Create Accounts

    account1 = SavingsAccount(
        account_id=101,
        customer_id=1,
        balance=20000
    )

    account2 = CheckingAccount(
        account_id=102,
        customer_id=2,
        balance=15000,
        overdraft_limit=5000
    )

    account3 = SavingsAccount(
        account_id=103,
        customer_id=1,
        balance=5000,
        status="Frozen"
    )

    service.add_account(account1)

    service.add_account(account2)

    service.add_account(account3)

    # Create Transactions

    transaction1 = Transaction(
        transaction_id=1,
        account_id=101,
        transaction_type="Deposit",
        amount=15000
    )

    transaction2 = Transaction(
        transaction_id=2,
        account_id=102,
        transaction_type="Withdrawal",
        amount=2000
    )

    transaction3 = Transaction(
        transaction_id=3,
        account_id=101,
        transaction_type="Deposit",
        amount=5000
    )

    service.add_transaction(transaction1)

    service.add_transaction(transaction2)

    service.add_transaction(transaction3)

    # Dictionary Demonstration

    print("\n===== ALL CUSTOMERS =====")

    for customer in service.get_all_customers():

        print(customer)

    print("\n===== ALL ACCOUNTS =====")

    for account in service.get_all_accounts():

        print(account)

    # Filtering Demonstration

    print("\n===== ACTIVE ACCOUNTS =====")

    for account in service.get_active_accounts():

        print(account)

    print("\n===== SAVINGS ACCOUNTS =====")

    for account in service.get_accounts_by_type("Savings"):

        print(account)

    # Sorting Demonstration

    print("\n===== ACCOUNTS SORTED BY BALANCE =====")

    for account in service.sort_accounts_by_balance():

        print(account)

    print("\n===== TRANSACTIONS SORTED BY AMOUNT =====")

    for transaction in service.sort_transactions_by_amount():

        print(transaction)

    # High Value Transactions

    print("\n===== HIGH VALUE TRANSACTIONS =====")

    for transaction in service.get_high_value_transactions():

        print(transaction)

    # Grouping Demonstration

    print("\n===== GROUPED TRANSACTIONS =====")

    grouped = service.group_transactions_by_type()

    for transaction_type, transactions in grouped.items():

        print("\nTransaction Type:", transaction_type)

        for transaction in transactions:

            print(transaction)

    # Aggregation Demonstration

    print("\n===== TOTAL TRANSACTION AMOUNT =====")

    print(service.calculate_total_transaction_amount())

    print("\n===== AMOUNT BY TRANSACTION TYPE =====")

    for transaction_type, amount in (
        service.calculate_amount_by_type().items()
    ):

        print(transaction_type, ":", amount)

    print("\n===== TRANSACTION COUNT BY TYPE =====")

    print(service.count_transactions_by_type())

    # Set Demonstration

    print("\n===== UNIQUE ACCOUNT TYPES =====")

    print(service.get_unique_account_types())

    print("\n===== UNIQUE TRANSACTION TYPES =====")

    print(service.get_unique_transaction_types())

    # Duplicate Customer Demonstration

    print("\n===== DUPLICATE CUSTOMER CHECK =====")

    try:

        service.add_customer(customer1)

    except DuplicateCustomerError as error:

        print("Error:", error)

    # Deque Demonstration

    print("\n===== PENDING TRANSACTION QUEUE =====")

    service.enqueue_transaction(transaction1)

    service.enqueue_transaction(transaction2)

    service.enqueue_transaction(transaction3)

    print("Pending Count:", service.get_pending_count())

    while service.get_pending_count() > 0:

        transaction = service.dequeue_transaction()

        print(
            "Dequeued Transaction:",
            transaction.transaction_id
        )

    print("Remaining Pending Count:", service.get_pending_count())

    print("\nCollection demonstration completed")


if __name__ == "__main__":

    main()