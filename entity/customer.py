class Customer:

    def __init__(self, customer_id=None, first_name="",
                 last_name="", email="", national_id="",
                 accounts=None):

        self._customer_id = customer_id
        self._first_name = first_name
        self._last_name = last_name
        self._email = email
        self._national_id = national_id

        if accounts is None:
            self._accounts = []
        else:
            self._accounts = list(accounts)

    # Customer ID
    @property
    def customer_id(self):
        return self._customer_id

    @customer_id.setter
    def customer_id(self, value):
        self._customer_id = value

    # First Name
    @property
    def first_name(self):
        return self._first_name

    @first_name.setter
    def first_name(self, value):
        self._first_name = value

    # Last Name
    @property
    def last_name(self):
        return self._last_name

    @last_name.setter
    def last_name(self, value):
        self._last_name = value

    # Email
    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, value):
        self._email = value

    # National ID
    @property
    def national_id(self):
        return self._national_id

    @national_id.setter
    def national_id(self, value):
        self._national_id = value

    # Accounts
    @property
    def accounts(self):
        return self._accounts

    @accounts.setter
    def accounts(self, value):
        self._accounts = list(value)

    # Open Account
    def open_account(self, account):

        if account is None:
            raise ValueError("Account cannot be None")

        for existing_account in self._accounts:

            if existing_account is account:
                raise ValueError("Account already exists")

            if account.account_id is not None:
                if existing_account.account_id == account.account_id:
                    raise ValueError("Account already exists")

        account.customer_id = self._customer_id

        self._accounts.append(account)

    # Display Customer Details
    def __repr__(self):

        return (
            f"Customer ID: {self._customer_id}, "
            f"First Name: {self._first_name}, "
            f"Last Name: {self._last_name}, "
            f"Email: {self._email}, "
            f"National ID: {self._national_id}, "
            f"Total Accounts: {len(self._accounts)}"
        )