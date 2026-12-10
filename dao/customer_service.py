import pyodbc

from dao.interfaces import ICustomerService
from entity.customer import Customer
from exception.exceptions import DuplicateCustomerError
from util.db_connection import DBConnection


class CustomerService(ICustomerService):

    def __init__(self, connection=None):

        if connection is None:
            self.connection = DBConnection.get_connection()
        else:
            self.connection = connection

    # Convert Database Row into Customer Object
    def _map_row(self, row):

        return Customer(
            customer_id=row[0],
            first_name=row[1],
            last_name=row[2],
            email=row[3],
            national_id=row[4]
        )

    # Validate Customer Details
    def _validate_customer(self, customer):

        if not customer.first_name.strip():
            raise ValueError("First name cannot be empty")

        if not customer.last_name.strip():
            raise ValueError("Last name cannot be empty")

        if not customer.email.strip():
            raise ValueError("Email cannot be empty")

        if "@" not in customer.email:
            raise ValueError("Invalid email address")

        if not customer.national_id.strip():
            raise ValueError("National ID cannot be empty")

    # Check Duplicate National ID and Email
    def _check_duplicate(self, cursor, customer):

        query = """
            SELECT CustomerID, Email, NationalID
            FROM Customer
            WHERE NationalID = ? OR Email = ?
        """

        cursor.execute(
            query,
            (
                customer.national_id,
                customer.email
            )
        )

        rows = cursor.fetchall()

        for row in rows:

            if row[0] != customer.customer_id:

                raise DuplicateCustomerError(
                    "National ID or email already exists"
                )

    # Get Customer by ID
    def get_customer_by_id(self, customer_id):

        cursor = self.connection.cursor()

        try:

            query = """
                SELECT CustomerID, FirstName, LastName,
                       Email, NationalID
                FROM Customer
                WHERE CustomerID = ?
            """

            cursor.execute(query, (customer_id,))

            row = cursor.fetchone()

            self.connection.commit()

            if row is not None:
                return self._map_row(row)

            return None

        except Exception:

            self.connection.rollback()
            raise

        finally:

            cursor.close()

    # Get Customer by National ID
    def get_customer_by_national_id(self, national_id):

        cursor = self.connection.cursor()

        try:

            query = """
                SELECT CustomerID, FirstName, LastName,
                       Email, NationalID
                FROM Customer
                WHERE NationalID = ?
            """

            cursor.execute(query, (national_id,))

            row = cursor.fetchone()

            self.connection.commit()

            if row is not None:
                return self._map_row(row)

            return None

        except Exception:

            self.connection.rollback()
            raise

        finally:

            cursor.close()

    # Register New Customer
    def register_customer(self, customer_data):

        self._validate_customer(customer_data)

        if customer_data.customer_id is not None:
            raise ValueError("New customer must not have a Customer ID")

        cursor = self.connection.cursor()

        try:

            self._check_duplicate(cursor, customer_data)

            query = """
                INSERT INTO Customer
                (FirstName, LastName, Email, NationalID)
                OUTPUT INSERTED.CustomerID
                VALUES (?, ?, ?, ?)
            """

            cursor.execute(
                query,
                (
                    customer_data.first_name,
                    customer_data.last_name,
                    customer_data.email,
                    customer_data.national_id
                )
            )

            customer_id = cursor.fetchone()[0]

            self.connection.commit()

            customer_data.customer_id = customer_id

            return customer_data

        except pyodbc.IntegrityError as error:

            self.connection.rollback()

            if "2627" in str(error) or "2601" in str(error):

                raise DuplicateCustomerError(
                    "National ID or email already exists"
                )

            raise

        except Exception:

            self.connection.rollback()
            raise

        finally:

            cursor.close()

    # Update Existing Customer
    def update_customer(self, customer_data):

        self._validate_customer(customer_data)

        if customer_data.customer_id is None:
            raise ValueError("Customer ID is required")

        cursor = self.connection.cursor()

        try:

            self._check_duplicate(cursor, customer_data)

            query = """
                UPDATE Customer
                SET FirstName = ?,
                    LastName = ?,
                    Email = ?,
                    NationalID = ?
                WHERE CustomerID = ?
            """

            cursor.execute(
                query,
                (
                    customer_data.first_name,
                    customer_data.last_name,
                    customer_data.email,
                    customer_data.national_id,
                    customer_data.customer_id
                )
            )

            updated = cursor.rowcount > 0

            self.connection.commit()

            return updated

        except pyodbc.IntegrityError as error:

            self.connection.rollback()

            if "2627" in str(error) or "2601" in str(error):

                raise DuplicateCustomerError(
                    "National ID or email already exists"
                )

            raise

        except Exception:

            self.connection.rollback()
            raise

        finally:

            cursor.close()

    # Delete Customer
    def delete_customer(self, customer_id):

        cursor = self.connection.cursor()

        try:

            query = """
                SELECT COUNT(*)
                FROM Account
                WHERE CustomerID = ?
            """

            cursor.execute(query, (customer_id,))

            account_count = cursor.fetchone()[0]

            if account_count > 0:

                raise ValueError(
                    "Cannot delete customer with existing accounts"
                )

            query = """
                DELETE FROM Customer
                WHERE CustomerID = ?
            """

            cursor.execute(query, (customer_id,))

            deleted = cursor.rowcount > 0

            self.connection.commit()

            return deleted

        except Exception:

            self.connection.rollback()
            raise

        finally:

            cursor.close()