import pyodbc

from util.property_util import PropertyUtil
from exception.exceptions import DatabaseConnectionError


class DBConnection:

    # Create a New Database Connection
    @staticmethod
    def get_connection():

        try:

            connection_string = PropertyUtil.get_property_string()

            connection = pyodbc.connect(
                connection_string,
                autocommit=False,
                timeout=10
            )

            return connection

        except pyodbc.Error as error:

            raise DatabaseConnectionError(
                f"Database connection failed: {error}"
            )

    # Close Database Connection
    @staticmethod
    def close_connection(connection):

        if connection is not None:

            try:

                connection.close()

            except pyodbc.Error as error:

                raise DatabaseConnectionError(
                    f"Error closing database connection: {error}"
                )

    # Test Database Connection
    @staticmethod
    def test_connection():

        connection = None
        cursor = None

        try:

            connection = DBConnection.get_connection()

            cursor = connection.cursor()

            cursor.execute("SELECT 1")

            result = cursor.fetchone()

            if result[0] == 1:

                print("Database connected successfully")

                return True

            return False

        except (DatabaseConnectionError, pyodbc.Error) as error:

            print(error)

            return False

        finally:

            if cursor is not None:
                cursor.close()

            if connection is not None:
                DBConnection.close_connection(connection)


if __name__ == "__main__":

    DBConnection.test_connection()