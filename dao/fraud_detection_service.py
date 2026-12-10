from decimal import Decimal
from datetime import timedelta

from dao.interfaces import IFraudDetectionService
from entity.fraud_flag import FraudFlag
from exception.exceptions import SuspiciousActivityError
from util.db_connection import DBConnection


class FraudDetectionService(IFraudDetectionService):

    HIGH_VALUE_THRESHOLD = Decimal("10000.00")

    VELOCITY_WINDOW_MINUTES = 2

    VELOCITY_MAX_TRANSFERS = 5

    def __init__(self, connection=None,
                 raise_on_suspicious=False):

        if connection is None:
            self.connection = DBConnection.get_connection()
        else:
            self.connection = connection

        self.raise_on_suspicious = raise_on_suspicious

    # Convert Database Row into FraudFlag Object
    def _map_row(self, row):

        return FraudFlag(
            flag_id=row[0],
            transaction_id=row[1],
            reason=row[2],
            flagged_on=row[3],
            reviewed=row[4]
        )

    # ==========================================
    # CREATE FRAUD FLAG
    # ==========================================

    def _create_flag(self, cursor, transaction_id, reason):

        # Check Whether Fraud Flag Already Exists
        query = """
            SELECT FlagID
            FROM FraudFlag WITH (UPDLOCK, HOLDLOCK)
            WHERE TransactionID = ?
            AND Reason = ?
        """

        cursor.execute(
            query,
            (transaction_id, reason)
        )

        if cursor.fetchone() is not None:

            return None

        # Insert New Fraud Flag
        query = """
            INSERT INTO FraudFlag
            (
                TransactionID,
                Reason,
                FlaggedOn,
                Reviewed
            )
            OUTPUT INSERTED.FlagID,
                   INSERTED.TransactionID,
                   INSERTED.Reason,
                   INSERTED.FlaggedOn,
                   INSERTED.Reviewed
            VALUES (?, ?, GETDATE(), 0)
        """

        cursor.execute(
            query,
            (transaction_id, reason)
        )

        row = cursor.fetchone()

        return self._map_row(row)

    # ==========================================
    # HIGH VALUE TRANSACTION CHECK
    # ==========================================

    def _check_high_value(self, amount):

        if amount >= self.HIGH_VALUE_THRESHOLD:

            return True

        return False

    # ==========================================
    # RAPID TRANSFER CHECK
    # ==========================================

    def _check_velocity(self, cursor, account_id,
                        transaction_date, transaction_id):

        start_time = transaction_date - timedelta(
            minutes=self.VELOCITY_WINDOW_MINUTES
        )

        query = """
            SELECT COUNT(*)
            FROM [Transaction]
            WHERE AccountID = ?
            AND TransactionType = 'Transfer'
            AND TransactionDate >= ?
            AND TransactionDate <= ?
            AND TransactionID <= ?
        """

        cursor.execute(
            query,
            (
                account_id,
                start_time,
                transaction_date,
                transaction_id
            )
        )

        transfer_count = cursor.fetchone()[0]

        if transfer_count >= self.VELOCITY_MAX_TRANSFERS:

            return True

        return False

    # ==========================================
    # EVALUATE TRANSACTION
    # ==========================================

    def evaluate(self, transaction_id, cursor=None):

        own_cursor = False

        if cursor is None:

            cursor = self.connection.cursor()

            own_cursor = True

        flags = []

        suspicious = False

        try:

            # Get Transaction Details
            query = """
                SELECT TransactionID,
                       AccountID,
                       TransactionType,
                       Amount,
                       TransactionDate
                FROM [Transaction]
                WHERE TransactionID = ?
            """

            cursor.execute(
                query,
                (transaction_id,)
            )

            row = cursor.fetchone()

            if row is None:

                raise ValueError(
                    f"Transaction {transaction_id} not found"
                )

            account_id = row[1]
            transaction_type = row[2]
            amount = row[3]
            transaction_date = row[4]

            # Rule 1: High Value Transaction
            if self._check_high_value(amount):

                suspicious = True

                reason = "High-value transaction detected"

                flag = self._create_flag(
                    cursor,
                    transaction_id,
                    reason
                )

                if flag is not None:

                    flags.append(flag)

            # Rule 2: Rapid Transfers
            if transaction_type == "Transfer":

                if self._check_velocity(
                    cursor,
                    account_id,
                    transaction_date,
                    transaction_id
                ):

                    suspicious = True

                    reason = (
                        "Five or more transfers within two minutes"
                    )

                    flag = self._create_flag(
                        cursor,
                        transaction_id,
                        reason
                    )

                    if flag is not None:

                        flags.append(flag)

            # Commit Only When Using Own Cursor
            if own_cursor:

                self.connection.commit()

        except Exception:

            # Rollback Only When Using Own Cursor
            if own_cursor:

                self.connection.rollback()

            raise

        finally:

            # Close Only When Using Own Cursor
            if own_cursor:

                cursor.close()

        # Raise Warning Only After Standalone Commit
        if own_cursor and suspicious and self.raise_on_suspicious:

            raise SuspiciousActivityError(
                f"Transaction {transaction_id} is suspicious. "
                "Fraud evaluation completed."
            )

        return flags

    # ==========================================
    # GET UNREVIEWED FRAUD FLAGS
    # ==========================================

    def get_unreviewed_flags(self):

        cursor = self.connection.cursor()

        try:

            query = """
                SELECT FlagID,
                       TransactionID,
                       Reason,
                       FlaggedOn,
                       Reviewed
                FROM FraudFlag
                WHERE Reviewed = 0
                ORDER BY FlaggedOn DESC, FlagID DESC
            """

            cursor.execute(query)

            rows = cursor.fetchall()

            flags = []

            for row in rows:

                flags.append(
                    self._map_row(row)
                )

            self.connection.commit()

            return flags

        except Exception:

            self.connection.rollback()

            raise

        finally:

            cursor.close()

    # ==========================================
    # REVIEW FRAUD FLAG
    # ==========================================

    def review_flag(self, flag_id):

        cursor = self.connection.cursor()

        try:

            # Get and Lock Fraud Flag
            query = """
                SELECT FlagID,
                       TransactionID,
                       Reason,
                       FlaggedOn,
                       Reviewed
                FROM FraudFlag WITH (UPDLOCK, HOLDLOCK)
                WHERE FlagID = ?
            """

            cursor.execute(
                query,
                (flag_id,)
            )

            row = cursor.fetchone()

            if row is None:

                raise ValueError(
                    f"Fraud flag {flag_id} not found"
                )

            flag = self._map_row(row)

            # Mark Flag as Reviewed
            flag.mark_reviewed()

            # Update Database
            query = """
                UPDATE FraudFlag
                SET Reviewed = 1
                WHERE FlagID = ?
            """

            cursor.execute(
                query,
                (flag_id,)
            )

            self.connection.commit()

            return True

        except Exception:

            self.connection.rollback()

            raise

        finally:

            cursor.close()