-- MySQL version of the demo schema.
-- The demo itself uses SQLite for zero setup; to run on MySQL:
--   1. CREATE DATABASE pipeline_demo; USE pipeline_demo;
--   2. Run this file.
--   3. Load outputs/cleaned_orders.csv with LOAD DATA INFILE or a
--      Python connector (mysql-connector-python / SQLAlchemy), reading
--      credentials from environment variables — never hard-code them.

CREATE TABLE IF NOT EXISTS orders (
    order_id         VARCHAR(20) PRIMARY KEY,
    order_date       DATE NOT NULL,
    order_month      CHAR(7) NOT NULL,
    region           VARCHAR(50) NOT NULL,
    channel          VARCHAR(30) NOT NULL,
    product          VARCHAR(100) NOT NULL,
    category         VARCHAR(50) NOT NULL,
    customer_segment VARCHAR(30),
    quantity         INT NOT NULL,
    unit_price       DECIMAL(10, 2) NOT NULL,
    discount_pct     DECIMAL(5, 2) NOT NULL,
    gross_amount     DECIMAL(12, 2) NOT NULL,
    discount_amount  DECIMAL(12, 2) NOT NULL,
    net_amount       DECIMAL(12, 2) NOT NULL,
    INDEX idx_orders_month (order_month),
    INDEX idx_orders_region (region)
);
