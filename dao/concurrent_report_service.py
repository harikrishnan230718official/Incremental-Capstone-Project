from concurrent.futures import ThreadPoolExecutor
from time import perf_counter
from threading import current_thread

from dao.report_generator import ReportGenerator
from util.db_connection import DBConnection


class ConcurrentReportService:

    # ==========================================
    # GENERATE INDIVIDUAL REPORT
    # ==========================================

    def _generate_report(self, report_name, *args):

        connection = DBConnection.get_connection()

        try:

            report_generator = ReportGenerator(connection)

            print(
                f"Generating {report_name} "
                f"using {current_thread().name}"
            )

            if report_name == "Account Statement":

                result = (
                    report_generator
                    .generate_account_statement(*args)
                )

            elif report_name == "Monthly Volume":

                result = (
                    report_generator
                    .generate_monthly_volume()
                )

            elif report_name == "Top Spenders":

                result = (
                    report_generator
                    .generate_top_spenders(*args)
                )

            elif report_name == "Fraud Report":

                result = (
                    report_generator
                    .generate_unreviewed_fraud_report()
                )

            else:

                raise ValueError("Invalid report name")

            return result

        except Exception:

            connection.rollback()

            raise

        finally:

            DBConnection.close_connection(connection)

    # ==========================================
    # SEQUENTIAL REPORT GENERATION
    # ==========================================

    def generate_sequential_reports(
        self,
        account_id,
        from_date,
        to_date,
        limit=5
    ):

        print("\n===== SEQUENTIAL REPORT GENERATION =====")

        start_time = perf_counter()

        reports = {}

        reports["Account Statement"] = self._generate_report(
            "Account Statement",
            account_id,
            from_date,
            to_date
        )

        reports["Monthly Volume"] = self._generate_report(
            "Monthly Volume"
        )

        reports["Top Spenders"] = self._generate_report(
            "Top Spenders",
            limit
        )

        reports["Fraud Report"] = self._generate_report(
            "Fraud Report"
        )

        end_time = perf_counter()

        execution_time = end_time - start_time

        print(
            f"\nSequential Execution Time: "
            f"{execution_time:.4f} seconds"
        )

        return reports, execution_time

    # ==========================================
    # CONCURRENT REPORT GENERATION
    # ==========================================

    def generate_concurrent_reports(
        self,
        account_id,
        from_date,
        to_date,
        limit=5
    ):

        print("\n===== CONCURRENT REPORT GENERATION =====")

        start_time = perf_counter()

        reports = {}

        with ThreadPoolExecutor(max_workers=4) as executor:

            statement_future = executor.submit(
                self._generate_report,
                "Account Statement",
                account_id,
                from_date,
                to_date
            )

            monthly_future = executor.submit(
                self._generate_report,
                "Monthly Volume"
            )

            spenders_future = executor.submit(
                self._generate_report,
                "Top Spenders",
                limit
            )

            fraud_future = executor.submit(
                self._generate_report,
                "Fraud Report"
            )

            reports["Account Statement"] = (
                statement_future.result()
            )

            reports["Monthly Volume"] = (
                monthly_future.result()
            )

            reports["Top Spenders"] = (
                spenders_future.result()
            )

            reports["Fraud Report"] = (
                fraud_future.result()
            )

        end_time = perf_counter()

        execution_time = end_time - start_time

        print(
            f"\nConcurrent Execution Time: "
            f"{execution_time:.4f} seconds"
        )

        return reports, execution_time

    # ==========================================
    # DISPLAY GENERATED REPORTS
    # ==========================================

    def display_reports(self, reports):

        print("\n" + "=" * 60)

        print("              BANKSPHERE REPORTS")

        print("=" * 60)

        for report_name, report_data in reports.items():

            print(f"\n===== {report_name.upper()} =====")

            if not report_data:

                print("No records found")

                continue

            if isinstance(report_data, (list, tuple)):

                for record in report_data:

                    print(record)

            elif isinstance(report_data, dict):

                for key, value in report_data.items():

                    print(f"{key}: {value}")

            else:

                print(report_data)

        print("\n" + "=" * 60)

    # ==========================================
    # COMPARE EXECUTION TIMES
    # ==========================================

    def compare_performance(
        self,
        account_id,
        from_date,
        to_date,
        limit=5
    ):

        sequential_reports, sequential_time = (
            self.generate_sequential_reports(
                account_id,
                from_date,
                to_date,
                limit
            )
        )

        concurrent_reports, concurrent_time = (
            self.generate_concurrent_reports(
                account_id,
                from_date,
                to_date,
                limit
            )
        )

        # Display actual generated reports

        self.display_reports(concurrent_reports)

        # Performance comparison

        print("\n" + "=" * 60)

        print("          PERFORMANCE COMPARISON")

        print("=" * 60)

        print(
            f"Sequential Time : "
            f"{sequential_time:.4f} seconds"
        )

        print(
            f"Concurrent Time : "
            f"{concurrent_time:.4f} seconds"
        )

        time_difference = sequential_time - concurrent_time

        if concurrent_time > 0:

            speedup = sequential_time / concurrent_time

            print(f"Speedup         : {speedup:.2f}x")

        if sequential_time > 0:

            improvement = (
                time_difference / sequential_time
            ) * 100

            print(f"Improvement     : {improvement:.2f}%")

        if concurrent_time < sequential_time:

            print("Result          : Concurrent execution is faster")

            print(
                f"Time Saved      : "
                f"{time_difference:.4f} seconds"
            )

        elif sequential_time < concurrent_time:

            print("Result          : Sequential execution is faster")

            print(
                f"Additional Time : "
                f"{abs(time_difference):.4f} seconds"
            )

        else:

            print("Result          : Both execution times are equal")

        print("=" * 60)

        return {
            "sequential_reports": sequential_reports,
            "concurrent_reports": concurrent_reports,
            "sequential_time": sequential_time,
            "concurrent_time": concurrent_time
        }


# ==========================================
# MAIN FUNCTION
# ==========================================

def main():

    try:

        service = ConcurrentReportService()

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

        service.compare_performance(
            account_id,
            from_date,
            to_date,
            limit
        )

    except Exception as error:

        print("Error:", error)


if __name__ == "__main__":

    main()