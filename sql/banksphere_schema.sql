USE master;
GO

IF DB_ID('SBankSphereDB') IS NULL
BEGIN
    CREATE DATABASE SBankSphereDB;
END;
GO

USE SBankSphereDB;
GO

-- ==========================================
-- 1. CUSTOMER TABLE
-- ==========================================

CREATE TABLE Customer (
    CustomerID INT IDENTITY(1,1) PRIMARY KEY,
    FirstName NVARCHAR(50) NOT NULL,
    LastName NVARCHAR(50) NOT NULL,
    Email NVARCHAR(100) NOT NULL UNIQUE,
    NationalID NVARCHAR(30) NOT NULL UNIQUE
);


-- ==========================================
-- 2. ACCOUNT TABLE
-- ==========================================

CREATE TABLE Account (
    AccountID INT IDENTITY(1,1) PRIMARY KEY,
    CustomerID INT NOT NULL,

    AccountType NVARCHAR(20) NOT NULL
        CHECK (AccountType IN ('Savings', 'Checking')),

    Balance DECIMAL(15,2) NOT NULL DEFAULT 0
        CHECK (Balance >= 0),

    OpenedDate DATE NOT NULL DEFAULT GETDATE(),

    Status NVARCHAR(20) NOT NULL DEFAULT 'Active'
        CHECK (Status IN ('Active', 'Frozen', 'Closed')),

    OverdraftLimit DECIMAL(15,2) NOT NULL DEFAULT 0
        CHECK (OverdraftLimit >= 0),

    OverdraftUsed DECIMAL(15,2) NOT NULL DEFAULT 0
        CHECK (OverdraftUsed >= 0),

    InterestRate DECIMAL(5,4) NOT NULL DEFAULT 0.04
        CHECK (InterestRate BETWEEN 0 AND 1),

    FOREIGN KEY (CustomerID)
        REFERENCES Customer(CustomerID),

    CHECK (OverdraftUsed <= OverdraftLimit),

    CHECK (
        AccountType = 'Checking'
        OR (OverdraftLimit = 0 AND OverdraftUsed = 0)
    )
);


-- ==========================================
-- 3. TRANSACTION TABLE
-- ==========================================

CREATE TABLE [Transaction] (
    TransactionID INT IDENTITY(1,1) PRIMARY KEY,

    AccountID INT NOT NULL,

    TransactionType NVARCHAR(20) NOT NULL
        CHECK (
            TransactionType IN (
                'Deposit',
                'Withdrawal',
                'Transfer',
                'Interest'
            )
        ),

    Amount DECIMAL(15,2) NOT NULL
        CHECK (Amount > 0),

    TransactionDate DATETIME2 NOT NULL DEFAULT GETDATE(),

    RelatedAccountID INT NULL,

    FOREIGN KEY (AccountID)
        REFERENCES Account(AccountID),

    FOREIGN KEY (RelatedAccountID)
        REFERENCES Account(AccountID),

    CHECK (
        RelatedAccountID IS NULL
        OR AccountID <> RelatedAccountID
    ),

    CHECK (
        (TransactionType = 'Transfer'
         AND RelatedAccountID IS NOT NULL)
        OR
        (TransactionType <> 'Transfer'
         AND RelatedAccountID IS NULL)
    )
);


-- ==========================================
-- 4. BRANCH TABLE
-- ==========================================

CREATE TABLE Branch (
    BranchID INT IDENTITY(1,1) PRIMARY KEY,
    BranchName NVARCHAR(100) NOT NULL,
    City NVARCHAR(50) NOT NULL
);


-- ==========================================
-- 5. CARD TABLE
-- ==========================================

CREATE TABLE Card (
    CardID INT IDENTITY(1,1) PRIMARY KEY,

    AccountID INT NOT NULL,

    CardNumberMasked NVARCHAR(20) NOT NULL,

    ExpiryDate DATE NOT NULL,

    Status NVARCHAR(20) NOT NULL DEFAULT 'Active'
        CHECK (Status IN ('Active', 'Blocked', 'Expired')),

    FOREIGN KEY (AccountID)
        REFERENCES Account(AccountID)
);


-- ==========================================
-- 6. FRAUDFLAG TABLE
-- ==========================================

CREATE TABLE FraudFlag (
    FlagID INT IDENTITY(1,1) PRIMARY KEY,

    TransactionID INT NOT NULL,

    Reason NVARCHAR(200) NOT NULL,

    FlaggedOn DATETIME2 NOT NULL DEFAULT GETDATE(),

    Reviewed BIT NOT NULL DEFAULT 0,

    FOREIGN KEY (TransactionID)
        REFERENCES [Transaction](TransactionID),

    UNIQUE (TransactionID, Reason)
);

GO


-- ==========================================
-- INSERT CUSTOMER RECORDS
-- ==========================================

INSERT INTO Customer
(FirstName, LastName, Email, NationalID)
VALUES
('Aarav', 'Sharma', 'aarav.sharma@example.com', 'NID100001'),
('Priya', 'Patel', 'priya.patel@example.com', 'NID100002'),
('Rohan', 'Verma', 'rohan.verma@example.com', 'NID100003'),
('Ananya', 'Reddy', 'ananya.reddy@example.com', 'NID100004'),
('Vikram', 'Nair', 'vikram.nair@example.com', 'NID100005'),
('Meera', 'Iyer', 'meera.iyer@example.com', 'NID100006'),
('Karthik', 'Menon', 'karthik.menon@example.com', 'NID100007'),
('Sneha', 'Gupta', 'sneha.gupta@example.com', 'NID100008'),
('Aditya', 'Joshi', 'aditya.joshi@example.com', 'NID100009'),
('Kavya', 'Rao', 'kavya.rao@example.com', 'NID100010');


-- ==========================================
-- INSERT ACCOUNT RECORDS
-- ==========================================

INSERT INTO Account
(
    CustomerID,
    AccountType,
    Balance,
    OpenedDate,
    Status,
    OverdraftLimit,
    OverdraftUsed,
    InterestRate
)
VALUES
(1, 'Savings', 15000.00, '2023-01-15', 'Active', 0, 0, 0.04),
(2, 'Checking', 8500.50, '2023-02-20', 'Active', 500, 0, 0),
(3, 'Savings', 42000.00, '2023-03-10', 'Active', 0, 0, 0.04),
(4, 'Checking', 3200.75, '2023-04-05', 'Frozen', 500, 0, 0),
(5, 'Savings', 19800.00, '2023-05-12', 'Active', 0, 0, 0.04),
(6, 'Checking', 5400.00, '2023-06-18', 'Active', 500, 0, 0),
(7, 'Savings', 76000.00, '2023-07-22', 'Active', 0, 0, 0.04),
(8, 'Checking', 1200.00, '2023-08-30', 'Active', 500, 0, 0),
(9, 'Savings', 0.00, '2023-09-14', 'Closed', 0, 0, 0.04),
(10, 'Checking', 27500.25, '2023-10-01', 'Active', 500, 0, 0);


-- ==========================================
-- INSERT TRANSACTION RECORDS
-- ==========================================

INSERT INTO [Transaction]
(
    AccountID,
    TransactionType,
    Amount,
    TransactionDate,
    RelatedAccountID
)
VALUES
(1, 'Deposit', 5000.00, '2025-01-05 10:15:00', NULL),
(2, 'Withdrawal', 1200.00, '2025-01-06 14:20:00', NULL),
(3, 'Transfer', 3500.00, '2025-01-07 09:45:00', 1),
(5, 'Deposit', 8000.00, '2025-01-08 16:10:00', NULL),
(6, 'Withdrawal', 950.00, '2025-01-09 11:30:00', NULL),
(7, 'Transfer', 15000.00, '2025-01-10 13:05:00', 2),
(8, 'Deposit', 2500.00, '2025-01-11 17:40:00', NULL),
(10, 'Withdrawal', 4000.00, '2025-01-12 08:50:00', NULL),
(1, 'Transfer', 2000.00, '2025-01-13 12:15:00', 5),
(3, 'Withdrawal', 6000.00, '2025-01-14 15:25:00', NULL);


-- ==========================================
-- INSERT BRANCH RECORDS
-- ==========================================

INSERT INTO Branch (BranchName, City)
VALUES
('BankSphere Central', 'Mumbai'),
('BankSphere Tech Park', 'Bengaluru'),
('BankSphere Marina', 'Chennai'),
('BankSphere Cyberabad', 'Hyderabad'),
('BankSphere Connaught', 'New Delhi'),
('BankSphere Salt Lake', 'Kolkata'),
('BankSphere Koregaon', 'Pune'),
('BankSphere SG Highway', 'Ahmedabad'),
('BankSphere MG Road', 'Kochi'),
('BankSphere Nellore Main', 'Nellore');


-- ==========================================
-- INSERT CARD RECORDS
-- ==========================================

INSERT INTO Card
(AccountID, CardNumberMasked, ExpiryDate, Status)
VALUES
(1, '**** **** **** 4821', '2028-05-31', 'Active'),
(2, '**** **** **** 1934', '2027-08-31', 'Active'),
(3, '**** **** **** 7742', '2029-01-31', 'Active'),
(4, '**** **** **** 6019', '2026-12-31', 'Blocked'),
(5, '**** **** **** 3385', '2028-11-30', 'Active'),
(6, '**** **** **** 9120', '2024-06-30', 'Expired'),
(7, '**** **** **** 5567', '2029-09-30', 'Active'),
(8, '**** **** **** 8403', '2027-03-31', 'Active'),
(9, '**** **** **** 2298', '2025-04-30', 'Expired'),
(10, '**** **** **** 6714', '2028-07-31', 'Active');


-- ==========================================
-- INSERT FRAUD FLAG RECORDS
-- ==========================================

INSERT INTO FraudFlag
(TransactionID, Reason, FlaggedOn, Reviewed)
VALUES
(3, 'High-value cross-account transfer',
 '2025-01-07 09:46:00', 1),

(6, 'Large transfer exceeding daily threshold',
 '2025-01-10 13:06:00', 0),

(10, 'Unusual ATM withdrawal location',
 '2025-01-14 15:26:00', 0),

(2, 'Multiple rapid withdrawal attempts',
 '2025-01-06 14:22:00', 1),

(8, 'Off-hours high-amount withdrawal',
 '2025-01-12 08:52:00', 0),

(9, 'New recipient transfer flagged',
 '2025-01-13 12:16:00', 0),

(4, 'Sudden deposit spike above baseline',
 '2025-01-08 16:12:00', 1),

(5, 'Merchant category anomaly',
 '2025-01-09 11:32:00', 0),

(1, 'Initial large cash deposit verification',
 '2025-01-05 10:17:00', 1),

(7, 'Velocity check triggered on deposit',
 '2025-01-11 17:42:00', 0);

GO


-- ==========================================
-- INDEXES
-- ==========================================

CREATE INDEX IX_Account_CustomerID
ON Account(CustomerID);

CREATE INDEX IX_Transaction_AccountID_Date
ON [Transaction](AccountID, TransactionDate);

CREATE INDEX IX_Card_AccountID
ON Card(AccountID);

CREATE INDEX IX_FraudFlag_Reviewed
ON FraudFlag(Reviewed);

GO


-- ==========================================
-- VERIFY TABLE RECORDS
-- ==========================================

SELECT * FROM Customer;

SELECT * FROM Account;

SELECT * FROM [Transaction];

SELECT * FROM Branch;

SELECT * FROM Card;

SELECT * FROM FraudFlag;


-- ==========================================
-- VERIFY RECORD COUNTS
-- ==========================================

SELECT 'Customer' AS TableName, COUNT(*) AS TotalRecords
FROM Customer

UNION ALL

SELECT 'Account', COUNT(*)
FROM Account

UNION ALL

SELECT 'Transaction', COUNT(*)
FROM [Transaction]

UNION ALL

SELECT 'Branch', COUNT(*)
FROM Branch

UNION ALL

SELECT 'Card', COUNT(*)
FROM Card

UNION ALL

SELECT 'FraudFlag', COUNT(*)
FROM FraudFlag;

