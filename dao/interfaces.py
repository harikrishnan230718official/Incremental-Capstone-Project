from abc import ABC, abstractmethod


# ==========================================
# CUSTOMER SERVICE INTERFACE
# ==========================================

class ICustomerService(ABC):

    @abstractmethod
    def get_customer_by_id(self, customer_id):
        pass

    @abstractmethod
    def get_customer_by_national_id(self, national_id):
        pass

    @abstractmethod
    def register_customer(self, customer_data):
        pass

    @abstractmethod
    def update_customer(self, customer_data):
        pass

    @abstractmethod
    def delete_customer(self, customer_id):
        pass


# ==========================================
# ACCOUNT SERVICE INTERFACE
# ==========================================

class IAccountService(ABC):

    @abstractmethod
    def get_account_by_id(self, account_id):
        pass

    @abstractmethod
    def get_accounts_by_customer_id(self, customer_id):
        pass

    @abstractmethod
    def open_account(self, account_data):
        pass

    @abstractmethod
    def update_account(self, account_data):
        pass

    @abstractmethod
    def close_account(self, account_id):
        pass


# ==========================================
# TRANSACTION SERVICE INTERFACE
# ==========================================

class ITransactionService(ABC):

    @abstractmethod
    def deposit(self, account_id, amount):
        pass

    @abstractmethod
    def withdraw(self, account_id, amount):
        pass

    @abstractmethod
    def transfer(self, from_account_id, to_account_id, amount):
        pass

    @abstractmethod
    def get_statement(self, account_id, from_date, to_date):
        pass


# ==========================================
# CARD SERVICE INTERFACE
# ==========================================

class ICardService(ABC):

    @abstractmethod
    def get_cards_by_account_id(self, account_id):
        pass

    @abstractmethod
    def issue_card(self, account_id):
        pass

    @abstractmethod
    def block_card(self, card_id):
        pass

    @abstractmethod
    def authorize(self, card_id, amount):
        pass


# ==========================================
# FRAUD DETECTION SERVICE INTERFACE
# ==========================================

class IFraudDetectionService(ABC):

    @abstractmethod
    def evaluate(self, transaction_id):
        pass

    @abstractmethod
    def get_unreviewed_flags(self):
        pass

    @abstractmethod
    def review_flag(self, flag_id):
        pass