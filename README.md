# BankSphere – Digital Banking Platform

> Hexaware Foundation Training | Python Track | Console-based Banking Application

## 1. Project Overview

BankSphere is a console-based retail banking application designed to manage customers, bank accounts, financial transactions, payment cards, fraud alerts and banking reports. The project applies Python object-oriented programming, SQL Server database integration, collections, concurrency, exception handling and automated testing in a layered architecture.

The latest version uses a fresh SQL Server database named `SBankSphereDB`, leaving the earlier `BankSphereDB` database unchanged.

## Contents

- [2. Objectives](#2-objectives)
- [3. Technology Stack](#3-technology-stack)
- [4. Application Functionalities](#4-application-functionalities)
- [5. Application Architecture](#5-application-architecture)
- [6. Project Structure](#6-project-structure)
- [7. Database Design](#7-database-design)
- [8. Object-Oriented Programming](#8-object-oriented-programming)
- [9. Service Operations](#9-service-operations)
- [10. Business Rules and Transaction Integrity](#10-business-rules-and-transaction-integrity)
- [11. Collections and Concurrency](#11-collections-and-concurrency)
- [12. Exception Handling](#12-exception-handling)
- [13. Installation and Setup](#13-installation-and-setup)
- [14. Console Application Workflow](#14-console-application-workflow)
- [15. Unit Testing](#15-unit-testing)
- [16. Sprint Summary](#16-sprint-summary)
- [17. Git and Version Control](#17-git-and-version-control)
- [18. Current Scope and Future Enhancements](#18-current-scope-and-future-enhancements)
- [19. Demo and Submission](#19-demo-and-submission)
- [20. Conclusion](#20-conclusion)
- [21. Author](#21-author)

## 2. Objectives

- Implement customer and account management using a reusable domain model.
- Process deposits, withdrawals and transfers with business-rule validation.
- Maintain transaction history and payment card status.
- Identify suspicious transactions for manual review.
- Generate meaningful banking reports.
- Separate business logic, database access and console interaction.
- Demonstrate Python collections, concurrency and unit testing.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Application development |
| Microsoft SQL Server | Relational database |
| pyodbc | Python–SQL Server connectivity |
| ODBC Driver for SQL Server | Database driver |
| abc | Abstract service contracts |
| collections | In-memory data processing |
| threading / concurrent.futures | Concurrent operations |
| unittest / unittest.mock | Automated testing |
| Git and GitHub | Version control |
| VS Code | Development environment |

## 4. Application Functionalities

The console application is organized around four demonstration areas.

### 4.1 Database Management

Manages persistent banking records through SQL Server and the DAO layer. The following operations describe the banking scope:

| Module | Responsibilities |
|---|---|
| Customer management | Register, retrieve, update and delete customers; validate unique email and national ID |
| Account management | Open Savings and Checking accounts, retrieve account details, freeze and close accounts |
| Transaction management | Deposit, withdraw, transfer and retrieve statements |
| Card management | Issue, block, expire and validate payment cards |
| Fraud management | Evaluate suspicious activity, retrieve unreviewed flags and review alerts |
| Reporting | Account statements, monthly transaction volumes, top spending customers and fraud reports |
| Branch management | Maintain branch master information |

### 4.2 OOP Demonstration

Demonstrates banking domain behavior using Python objects without requiring a live database. Savings accounts support deposits, withdrawals and monthly interest; Checking accounts support overdraft validation and repayment. Transaction objects demonstrate execution, reversal and transfers. Customer, Card, Branch and FraudFlag model the remaining banking entities.

### 4.3 Concurrent Report Demonstration

Generates independent banking reports concurrently using `ThreadPoolExecutor`. The four reports are account statements, monthly transaction volume, top spending customers and unreviewed fraud flags. Each database worker uses an independent connection. Sequential and concurrent elapsed times can be compared; actual speedup depends on database workload and is not guaranteed.

### 4.4 Collection Demonstration

Uses in-memory Python collections to store customers, accounts and transactions. Operations include lookup by ID, duplicate national ID detection, filtering active accounts, sorting by balance or transaction amount, grouping transactions by type, calculating totals and FIFO processing of pending transactions using `deque`. These demonstrations do not persist data to SQL Server.

### 4.5 Example demonstration workflows

**Database management:** Register a customer, open a Savings account with 10,000, deposit 2,000, withdraw 3,000 and retrieve the statement. The expected balance is 9,000. For a transfer, verify both account balances and the transaction history. Invalid operations should leave persisted balances unchanged.

**OOP:** Create a SavingsAccount with 10,000 and annual interest rate 0.04. Applying monthly interest yields 33.33 and a balance of 10,033.33. Create a CheckingAccount with 1,000 and overdraft limit 500; withdrawing 1,300 leaves zero cash and 300 overdraft used. A withdrawal beyond available funds must raise InsufficientBalanceError.

**Concurrent reports:** Supply an account ID, date range and top-spender limit. Generate the four reports sequentially and concurrently using the same inputs. Compare results and elapsed times; do not assume concurrency always improves performance. Each report task should release its own connection.

**Collections:** Insert accounts with balances 5,000, 20,000 and 15,000. Sorting descending should return 20,000, 15,000 and 5,000. Filter active accounts, group transactions by type, calculate totals and demonstrate FIFO processing. Duplicate national IDs must be rejected.

These are illustrative demonstration inputs, not recorded execution results.

## 5. Application Architecture

```mermaid
flowchart TD
    A[Console Main Module] --> B[DAO Service Contracts]
    B --> C[Service Implementations]
    C --> D[Entity Classes]
    C --> E[Database Context and Utilities]
    E --> F[(SBankSphereDB)]
    B --> G[Collection-based Services]
    C --> H[Reports and Concurrent Processing]
    C --> I[Custom Exceptions]
```

The console layer accepts input and displays results. Service contracts define operations, implementations enforce business rules and access data, entity classes represent banking objects, and utilities manage configuration and connectivity. Collection-based services support in-memory processing without requiring a live database.

## 6. Project Structure

The following is a layer-level map of the latest project. Exact internal module names should be checked against the repository.

```text
BankSphere/
├── entity/                  # Banking domain classes
├── dao/                     # Service contracts and implementations
│                            # Database context, collections, reports, concurrency
├── exception/               # Custom banking exceptions
├── util/                    # Configuration and database connectivity
├── main/
│   └── main_module.py       # Menu-driven application entry point
├── config/
│   └── db.properties       # Local database configuration
├── sql/
│   └── banksphere_schema.sql # SQL Server schema and database setup
├── tests/
│   ├── __init__.py
│   └── test_banksphere.py   # Consolidated unit test suite
├── db.properties.example    # Example configuration
├── requirements.txt         # Python dependencies
├── .gitignore               # Excluded local files
└── README.md                # Project documentation
```

Python package directories use `__init__.py` where required.

## 7. Database Design

**Database name:** `SBankSphereDB`

| Table | Primary key | Foreign key | Purpose |
|---|---|---|---|
| Customer | CustomerID | — | Customer identity and contact details |
| Account | AccountID | CustomerID | Account ownership, balance and status |
| Transaction | TransactionID | AccountID | Financial transaction history |
| Branch | BranchID | — | Branch master information |
| Card | CardID | AccountID | Payment card information |
| FraudFlag | FlagID | TransactionID | Suspicious transaction review records |

### Entity Relationship Diagram

```mermaid
erDiagram
    CUSTOMER ||--o{ ACCOUNT : owns
    ACCOUNT ||--o{ TRANSACTION : records
    ACCOUNT ||--o{ CARD : has
    TRANSACTION ||--o{ FRAUDFLAG : triggers
    CUSTOMER {
        int CustomerID PK
        string FirstName
        string LastName
        string Email UK
        string NationalID UK
    }
    ACCOUNT {
        int AccountID PK
        int CustomerID FK
        string AccountType
        decimal Balance
        date OpenedDate
        string Status
    }
    TRANSACTION {
        int TransactionID PK
        int AccountID FK
    }
    CARD {
        int CardID PK
        int AccountID FK
    }
    FRAUDFLAG {
        int FlagID PK
        int TransactionID FK
    }
    BRANCH {
        int BranchID PK
    }
```

The ER diagram shows the core relationships and selected columns; the SQL script is authoritative for the complete physical schema. Branch is independent in the baseline design.

### Database Constraints

- Identity-generated primary keys uniquely identify records.
- Foreign keys maintain referential integrity.
- Customer email and national ID must be unique.
- Account type is restricted to Savings or Checking.
- Account balances and transaction amounts follow schema constraints.
- Default values and status checks enforce valid record states.

## 8. Object-Oriented Programming

| Concept | Application in BankSphere |
|---|---|
| Encapsulation | Protect entity state and expose controlled methods |
| Inheritance | SavingsAccount and CheckingAccount specialize Account; TransferTransaction specializes Transaction |
| Polymorphism | Account-specific behavior through a common account abstraction |
| Abstraction | Abstract service contracts using `abc.ABC` |
| Composition | Services collaborate with entities, database utilities and other services |

The specialized account and transaction classes are domain-model classes, not additional database tables.

### Domain model responsibilities

| Class | Responsibility |
|---|---|
| Customer | Identity, contact information and associated accounts |
| Account | Common account state and deposit/withdrawal contract |
| SavingsAccount | Available-balance validation and monthly interest |
| CheckingAccount | Overdraft limit, usage, available funds and repayment |
| Transaction | Positive amount validation, execution and reversal |
| TransferTransaction | Source and destination account coordination |
| Card | Card status, expiry and blocking |
| Branch | Branch master data |
| FraudFlag | Suspicious transaction reason and review state |

## 9. Service Operations

The following names describe the service contract in Python snake_case; consult the implementation for exact signatures.

| Service | Representative operations |
|---|---|
| Customer | `register_customer`, `get_customer_by_id`, `get_customer_by_national_id`, `update_customer`, `delete_customer` |
| Account | Open, retrieve, update, freeze and close accounts |
| Transaction | `deposit`, `withdraw`, `transfer`, `get_statement` |
| Card | Issue, block and authorize cards |
| Fraud | `evaluate`, `get_unreviewed_flags`, `review_flag` |
| Reporting | Monthly volume, account statements, top spenders and pending fraud alerts |

## 10. Business Rules and Transaction Integrity

- Reject invalid customer details and duplicate identities.
- Validate account existence, status and transaction amounts before processing.
- Reject withdrawals or transfers that exceed the permitted balance.
- Prevent blocked or expired cards from authorizing transactions.
- Record suspicious patterns for manual review.
- Treat a transfer as a single logical database transaction: debit, credit and transaction records must succeed together or be rolled back.
- Use parameterized SQL queries and close database resources after use.

**Overdraft design:** The latest test suite expects a nonnegative balance and a separate `overdraft_used` amount. For example, withdrawing 1,300 from a Checking account with a balance of 1,000 and an overdraft limit of 500 leaves a balance of zero, overdraft used of 300 and remaining overdraft of 200. Deposits repay outstanding overdraft before increasing the balance. The service tests also expect account rows to include overdraft limit, overdraft used and interest rate. Verify the actual SQL column definitions against the schema script.

## 11. Collections and Concurrency

Collection-based services provide in-memory alternatives for domain operations and reporting. Lists, dictionaries and other suitable collections support searching, filtering, grouping and sorting banking records.

Concurrent processing demonstrates how independent work can be scheduled using Python threading or executors. Shared mutable state must be synchronized, and concurrent database workers should use independent connections. Database transactions remain necessary for atomic balance updates; a Python lock alone does not protect against other database clients.

## 12. Exception Handling

Custom banking exceptions separate domain failures from unexpected database errors. Typical scenarios include missing customers or accounts, duplicate customer records, invalid amounts, insufficient funds, inactive accounts and invalid card status.

The console layer should handle expected exceptions and display understandable messages. Database write failures must trigger rollback where appropriate, and connections and cursors must be released reliably.

### Exception reference

| Python exception | Expected situation |
|---|---|
| DuplicateCustomerError | Existing national ID or duplicate customer identity |
| AccountNotFoundError | Requested account does not exist |
| InsufficientBalanceError | Withdrawal exceeds available funds |
| InvalidTransactionAmountError | Zero, negative or otherwise invalid amount |
| AccountFrozenError | Transaction attempted on frozen or closed account |
| CardExpiredError | Expired or blocked card authorization in current tests |
| SuspiciousActivityError | Suspicious activity rule or exception handling |
| DatabaseConnectionError | Connection establishment fails |

## 13. Installation and Setup

### Prerequisites

- Python 3.13
- Running SQL Server instance
- Compatible Microsoft ODBC driver (for example, ODBC Driver 18 for SQL Server)
- Git and a terminal or VS Code

### Step 1 – Open the project

Clone your BankSphere GitHub repository using its actual URL, or open the existing local project directory.

### Step 2 – Create a virtual environment

```bash
python -m venv .venv
```

Linux / Fedora:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### Step 3 – Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4 – Set up the database

Open `sql/banksphere_schema.sql` in a SQL Server query editor and execute it against the intended server. The latest script targets `SBankSphereDB`. Review the script before rerunning it on an existing database, since table creation or seed statements may not be repeatable.

```sql
USE SBankSphereDB;
GO
SELECT name FROM sys.tables;
```

### Step 5 – Configure database connectivity

Use `db.properties.example` as the template for `config/db.properties`. Preserve the actual property names expected by the configuration reader. Set the server, database (`SBankSphereDB`), installed ODBC driver and appropriate authentication settings.

Do not commit real database passwords or local secrets to GitHub.

### Step 6 – Run the application

From the project root:

```bash
python -m main.main_module
```

This assumes the main module exposes an executable entry point. Follow the repository entry point if it differs.

## 14. Console Application Workflow

The four main demonstration areas are Database Management, OOP Demonstration, Concurrent Report Demonstration and Collection Demonstration. The exact menu numbering depends on the current main module.

1. Launch the main module.
2. Select the required banking operation from the menu.
3. Enter customer, account, transaction or card information as requested.
4. The corresponding service validates the request and performs the operation.
5. View the result or error message.
6. Continue with another operation or exit the application.

## 15. Unit Testing

The current test suite is consolidated into `tests/test_banksphere.py`, replacing the previous three-file suite. It contains **37 test methods** (verified by inspecting the Python source). The case study requires at least 20 tests in total and coverage of TC01–TC15; it does not require a particular number of files.

### Test distribution

| Test class | Methods |
|---|---:|
| TestSavingsAccount | 6 |
| TestCheckingAccount | 2 |
| TestTransferTransaction | 1 |
| TestCustomerService | 2 |
| TestAccountService | 2 |
| TestTransactionService | 4 |
| TestCardService | 3 |
| TestFraudDetectionService | 6 |
| TestReportGenerator | 3 |
| TestDatabaseContext | 2 |
| TestDBConnection | 2 |
| TestCollectionService | 2 |
| TestConcurrentReportService | 2 |
| **Total** | **37** |

### Case study scenario mapping

| ID | Scenario | Test method(s) |
|---|---|---|
| TC01 | Insufficient Savings balance | `test_insufficient_balance` |
| TC02 | Zero and negative amounts | `test_invalid_amounts` |
| TC03 | Overdraft within and beyond limit | `test_withdrawal_using_overdraft`, `test_overdraft_limit_exceeded` |
| TC04 | Duplicate national ID | `test_duplicate_customer` |
| TC05 | Successful transfer | `test_successful_transfer` |
| TC06 | Same-account transfer | `test_transfer_same_account` |
| TC07 | Frozen and closed accounts | `test_frozen_account`, `test_closed_account` |
| TC08 | Expired and blocked cards | `test_authorize_expired_card`, `test_authorize_blocked_card` |
| TC09 | Missing account | `test_account_not_found` |
| TC10 | Monthly interest and invalid rate | `test_monthly_interest`, `test_invalid_interest_rate` |
| TC11 | Rapid transfers and suspicious activity | `test_four_transfers_not_suspicious`, `test_evaluate_rapid_transfer`, `test_suspicious_activity_exception` |
| TC12 | Fraud flag review | `test_get_unreviewed_flags`, `test_review_flag`, `test_review_already_reviewed_flag` |
| TC13 | Date-range and empty statements | `test_account_statement_report`, `test_empty_account_statement_report` |
| TC14 | Empty monthly volume | `test_empty_monthly_volume_report` |
| TC15 | Database connection failure | `test_context_connection_failure` |

Additional tests cover successful operations, transfer rollback, database connectivity, collection sorting and duplicate detection, concurrent reports and independent database connections.

### Testing techniques

- `unittest.TestCase` for test organization and assertions.
- `MagicMock` and `patch` for database dependencies.
- `subTest()` for six invalid amount combinations (deposit and withdrawal with 0, -1 and -500).
- Exception type assertions and a nonempty exception message check.
- Commit and rollback assertions for transaction integrity.

### Complete test inventory

| # | Class | Test method | Scenario |
|---:|---|---|---|
| 1 | `TestSavingsAccount` | `test_deposit` | Deposit |
| 2 | `TestSavingsAccount` | `test_withdraw` | Withdraw |
| 3 | `TestSavingsAccount` | `test_insufficient_balance` | Insufficient balance |
| 4 | `TestSavingsAccount` | `test_monthly_interest` | Monthly interest |
| 5 | `TestSavingsAccount` | `test_invalid_interest_rate` | Invalid interest rate |
| 6 | `TestSavingsAccount` | `test_invalid_amounts` | Invalid amounts |
| 7 | `TestCheckingAccount` | `test_withdrawal_using_overdraft` | Withdrawal using overdraft |
| 8 | `TestCheckingAccount` | `test_overdraft_limit_exceeded` | Overdraft limit exceeded |
| 9 | `TestTransferTransaction` | `test_transfer_same_account` | Transfer same account |
| 10 | `TestCustomerService` | `test_register_customer` | Register customer |
| 11 | `TestCustomerService` | `test_duplicate_customer` | Duplicate customer |
| 12 | `TestAccountService` | `test_get_savings_account` | Get savings account |
| 13 | `TestAccountService` | `test_account_not_found` | Account not found |
| 14 | `TestTransactionService` | `test_frozen_account` | Frozen account |
| 15 | `TestTransactionService` | `test_successful_transfer` | Successful transfer |
| 16 | `TestTransactionService` | `test_atomic_transfer_rollback` | Atomic transfer rollback |
| 17 | `TestTransactionService` | `test_closed_account` | Closed account |
| 18 | `TestCardService` | `test_authorize_active_card` | Authorize active card |
| 19 | `TestCardService` | `test_authorize_expired_card` | Authorize expired card |
| 20 | `TestCardService` | `test_authorize_blocked_card` | Authorize blocked card |
| 21 | `TestFraudDetectionService` | `test_four_transfers_not_suspicious` | Four transfers not suspicious |
| 22 | `TestFraudDetectionService` | `test_evaluate_rapid_transfer` | Evaluate rapid transfer |
| 23 | `TestFraudDetectionService` | `test_suspicious_activity_exception` | Suspicious activity exception |
| 24 | `TestFraudDetectionService` | `test_get_unreviewed_flags` | Get unreviewed flags |
| 25 | `TestFraudDetectionService` | `test_review_flag` | Review flag |
| 26 | `TestFraudDetectionService` | `test_review_already_reviewed_flag` | Review already reviewed flag |
| 27 | `TestReportGenerator` | `test_account_statement_report` | Account statement report |
| 28 | `TestReportGenerator` | `test_empty_account_statement_report` | Empty account statement report |
| 29 | `TestReportGenerator` | `test_empty_monthly_volume_report` | Empty monthly volume report |
| 30 | `TestDatabaseContext` | `test_context_connection` | Context connection |
| 31 | `TestDatabaseContext` | `test_context_connection_failure` | Context connection failure |
| 32 | `TestDBConnection` | `test_successful_connection` | Successful connection |
| 33 | `TestDBConnection` | `test_database_connection_failure` | Database connection failure |
| 34 | `TestCollectionService` | `test_duplicate_national_id` | Duplicate national id |
| 35 | `TestCollectionService` | `test_sort_accounts_by_balance` | Sort accounts by balance |
| 36 | `TestConcurrentReportService` | `test_concurrent_reports` | Concurrent reports |
| 37 | `TestConcurrentReportService` | `test_independent_database_connections` | Independent database connections |

### Run tests

From the project root:

```bash
python -m unittest discover -s tests -v
```

Expected output if all tests pass:

```text
Ran 37 tests

OK
```

The 37 methods are a source-code count, not a verified passing result. The complete application was not available for execution. The mocked statement tests do not independently establish SQL date filtering. The database context failure test checks both the exception type and the exact message; the invalid-amount test additionally checks that the message is nonempty. Verify all scenario assertions and live database integration before submission.

## 16. Sprint Summary

| Sprint | Focus | Deliverables |
|---|---|---|
| Sprint 1 | Database design | Six entities, ER diagram, SQL schema, sample data and constraints |
| Sprint 2 | OOP | Entity classes, inheritance, abstraction and business rules |
| Sprint 3 | Advanced Python | Service contracts, custom exceptions, collections and reports |
| Sprint 4 | Integration | Database connectivity, service implementations, console menu and tests |

The latest Python implementation also covers concurrency. The table summarizes the project scope, not independently verified completion of every sprint acceptance criterion.

## 17. Git and Version Control

```bash
git status
git add README.md
git commit -m "Update BankSphere project documentation"
git push
```

Keep credentials, virtual environments, Python cache files and local configuration out of version control. Retain the example configuration and SQL schema so other developers can reproduce the setup.

## 18. Current Scope and Future Enhancements

BankSphere is a training-oriented console application, not a production banking system. Future improvements may include authentication and role-based access, audit logging, stronger fraud rules, integration testing against SQL Server, and a web or API interface as a separate extension.

## 19. Demo and Submission

For the trainer demonstration, run the database setup, launch the console, demonstrate each of the four areas and execute the consolidated test suite. Include actual screenshots of the main menu, database operations, OOP demo, report timing comparison, collection demo and test output in the repository before submission. Screenshots and live test results are not included in this README because they were not supplied.

Reference: BankSphere case study, Sections 1–7, particularly Section 5 (Unit Testing) and Sprint 4 (README and integration deliverables).

### Submission verification checklist

- [ ] Execute schema and seed scripts on the intended SQL Server database.
- [ ] Verify all four console demonstration areas.
- [ ] Verify successful and failed transfers against the real database.
- [ ] Run all 37 test methods and record the actual results.
- [ ] Confirm TC01–TC15 coverage, including real date-range filtering.
- [ ] Confirm exact repository paths and configuration keys match this README.
- [ ] Remove credentials and include example configuration.
- [ ] Add actual demonstration screenshots and share the GitHub repository or ZIP.

## 20. Conclusion

BankSphere brings together Python programming, object-oriented design, relational databases, exception handling, collections, concurrent processing and testing in a practical banking case study. Its layered structure supports maintainability, reusable business logic and incremental development.

## 21. Author

**Hari Krishnan S**  
Graduate Engineer Trainee – Hexaware Technologies  
Foundation Training – Python Track

---

**Project:** BankSphere – Digital Banking Platform  
**Database:** SBankSphereDB  
**Documentation updated:** 10 December 2026