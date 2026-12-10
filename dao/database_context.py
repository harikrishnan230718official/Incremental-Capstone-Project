from util.db_connection import DBConnection


class DatabaseContext:

    def __init__(self):

        self._connection = DBConnection.get_connection()

    # Get Database Connection
    @property
    def connection(self):

        if self._connection is None:

            self._connection = DBConnection.get_connection()

        return self._connection

    # Create Cursor
    def get_cursor(self):

        return self.connection.cursor()

    # Commit Transaction
    def commit(self):

        if self._connection is not None:

            self._connection.commit()

    # Rollback Transaction
    def rollback(self):

        if self._connection is not None:

            self._connection.rollback()

    # Close Database Connection
    def close(self):

        if self._connection is not None:

            DBConnection.close_connection(self._connection)

            self._connection = None

    # Context Manager Entry
    def __enter__(self):

        return self

    # Context Manager Exit
    def __exit__(self, exc_type, exc_value, traceback):

        try:

            if exc_type is None:

                self.commit()

            else:

                self.rollback()

        finally:

            self.close()

        return False