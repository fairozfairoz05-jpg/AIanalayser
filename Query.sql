-- Create a database (optional)
CREATE DATABASE GeoBranchPerformance;
GO

USE GeoBranchPerformance;
GO

-- Create branch master table
CREATE TABLE branch_master (
    branch_code VARCHAR(15) PRIMARY KEY,
    branch_name VARCHAR(100),
    pincode VARCHAR(10),
    district VARCHAR(50),
    state VARCHAR(50),
    latitude DECIMAL(10,6),
    longitude DECIMAL(10,6)
);
GO
	
-- Create loan accounts table
CREATE TABLE loan_accounts (
    account_id BIGINT PRIMARY KEY,
    branch_code VARCHAR(15),
    customer_id BIGINT,
    disbursed_amount DECIMAL(18,2),
    overdue_amount DECIMAL(18,2),
    repayment_status VARCHAR(20),
    disbursement_date DATE,
    last_payment_date DATE,
    FOREIGN KEY (branch_code) REFERENCES branch_master(branch_code)
);
GO


-- Insert sample branches
INSERT INTO branch_master (branch_code, branch_name, pincode, district, state, latitude, longitude)
VALUES
('BR001', 'Mumbai Central', '400001', 'Mumbai', 'Maharashtra', 18.953375, 72.825796),
('BR002', 'Bangalore Koramangala', '560034', 'Bengaluru', 'Karnataka', 12.935192, 77.624480),
('BR003', 'Delhi Connaught', '110001', 'New Delhi', 'Delhi', 28.631451, 77.216667),
('BR004', 'Chennai Anna Nagar', '600040', 'Chennai', 'Tamil Nadu', 13.080348, 80.263600);
GO

-- Insert loan entries
INSERT INTO loan_accounts (account_id, branch_code, customer_id, disbursed_amount, overdue_amount, repayment_status, disbursement_date, last_payment_date)
VALUES
(1001, 'BR001', 1, 500000, 20000, 'Overdue', '2024-01-01', '2024-09-15'),
(1002, 'BR001', 2, 300000, 0, 'Active', '2024-03-10', '2024-10-01'),
(1003, 'BR002', 3, 700000, 50000, 'Overdue', '2024-02-15', '2024-09-21'),
(1004, 'BR003', 4, 200000, 20000, 'Overdue', '2024-05-20', '2024-08-25'),
(1005, 'BR004', 5, 450000, 0, 'Active', '2024-04-10', '2024-10-05');
GO



CREATE VIEW branch_performance AS
SELECT 
    b.branch_code,
    b.branch_name,
    b.state,
    b.latitude,
    b.longitude,
    SUM(l.disbursed_amount) AS total_disbursal,
    SUM(l.overdue_amount) AS total_overdue,
    CASE 
        WHEN SUM(l.disbursed_amount) = 0 THEN 0
        ELSE ROUND((SUM(l.overdue_amount) * 1.0 / SUM(l.disbursed_amount)) * 100, 2)
    END AS overdue_percentage
FROM branch_master b
LEFT JOIN loan_accounts l ON b.branch_code = l.branch_code
GROUP BY b.branch_code, b.branch_name, b.state, b.latitude, b.longitude;
GO
;


SELECT * FROM branch_performance ORDER BY overdue_percentage DESC;


SELECT state, AVG(overdue_percentage) AS state_overdue_avg
FROM branch_performance
GROUP BY state
ORDER BY state_overdue_avg DESC;

streamlit run app.py