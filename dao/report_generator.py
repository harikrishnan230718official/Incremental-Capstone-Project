from decimal import Decimal

from dao.transaction_service import TransactionService
from dao.fraud_detection_service import FraudDetectionService
from util.db_connection import DBConnection


class ReportGenerator:

    def __init__(self, connection=None):

        if connection is None:
            self._connection = DBConnection.get_connection()
        else:
            self._connection = connection

        self._tx_service = TransactionService(
            self._connection
        )

        self._fraud_service = FraudDetectionService(
            self._connection
        )

    # ==========================================
    # REPORT 1: ACCOUNT STATEMENT
    # ==========================================

    def generate_account_statement(self, account_id,
                                   from_date, to_date):

        account_id = int(account_id)

        transactions = self._tx_service.get_statement(
            account_id,
            from_date,
            to_date
        )

        total_inflow = Decimal("0.00")

        total_outflow = Decimal("0.00")

        for transaction in transactions:

            # Deposit and Interest
            if transaction.transaction_type in (
                "Deposit", "Interest"
            ):

                total_inflow += transaction.amount

            # Withdrawal
            elif transaction.transaction_type == "Withdrawal":

                total_outflow += transaction.amount

            # Transfer
            elif transaction.transaction_type == "Transfer":

                if transaction.account_id == account_id:

                    total_outflow += transaction.amount

                elif transaction.related_account_id == account_id:

                    total_inflow += transaction.amount

        report = {
            "account_id": account_id,
            "from_date": from_date,
            "to_date": to_date,
            "transaction_count": len(transactions),
            "total_inflow": total_inflow,
            "total_outflow": total_outflow,
            "transactions": transactions
        }

        return report

    # ==========================================
    # REPORT 2: MONTHLY TRANSACTION VOLUME
    # ==========================================

    def generate_monthly_volume(self):

        cursor = self._connection.cursor()

        try:

            query = """
                SELECT
                    CONVERT(CHAR(7), TransactionDate, 120)
                        AS TransactionMonth,
                    TransactionType,
                    COUNT(*) AS TransactionCount,
                    SUM(Amount) AS TotalVolume
                FROM [Transaction]
                GROUP BY
                    CONVERT(CHAR(7), TransactionDate, 120),
                    TransactionType
                ORDER BY
                    TransactionMonth DESC,
                    TransactionType ASC
            """

            cursor.execute(query)

            rows = cursor.fetchall()

            reports = []

            for row in rows:

                report = {
                    "month": row[0],
                    "transaction_type": row[1],
                    "transaction_count": row[2],
                    "total_volume": Decimal(str(row[3]))
                }

                reports.append(report)

            self._connection.commit()

            return reports

        except Exception:

            self._connection.rollback()

            raise

        finally:

            cursor.close()

    # ==========================================
    # REPORT 3: TOP SPENDING CUSTOMERS
    # ==========================================

    def generate_top_spenders(self, limit=5):

        limit = int(limit)

        if limit <= 0:

            raise ValueError(
                "Limit must be greater than zero"
            )

        cursor = self._connection.cursor()

        try:

            query = """
                SELECT
                    c.CustomerID,
                    c.FirstName,
                    c.LastName,
                    SUM(t.Amount) AS TotalSpent
                FROM Customer c
                INNER JOIN Account a
                    ON c.CustomerID = a.CustomerID
                INNER JOIN [Transaction] t
                    ON a.AccountID = t.AccountID
                WHERE t.TransactionType IN (
                    'Withdrawal',
                    'Transfer'
                )
                GROUP BY
                    c.CustomerID,
                    c.FirstName,
                    c.LastName
                ORDER BY
                    TotalSpent DESC,
                    c.CustomerID ASC
                OFFSET 0 ROWS
                FETCH NEXT ? ROWS ONLY
            """

            cursor.execute(query, (limit,))

            rows = cursor.fetchall()

            reports = []

            for row in rows:

                report = {
                    "customer_id": row[0],
                    "customer_name": f"{row[1]} {row[2]}",
                    "total_spent": Decimal(str(row[3]))
                }

                reports.append(report)

            self._connection.commit()

            return reports

        except Exception:

            self._connection.rollback()

            raise

        finally:

            cursor.close()

    # ==========================================
    # REPORT 4: UNREVIEWED FRAUD FLAGS
    # ==========================================

    def generate_unreviewed_fraud_report(self):

        flags = self._fraud_service.get_unreviewed_flags()

        return flags