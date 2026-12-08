-- ============================================================
-- Product Warranty & Maintenance Tracker - Database Schema
-- ============================================================

CREATE DATABASE IF NOT EXISTS product_warranty_db;
USE product_warranty_db;

-- 1. Categories Table
CREATE TABLE IF NOT EXISTS categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 2. Products Table
CREATE TABLE IF NOT EXISTS products (
    product_id INT AUTO_INCREMENT PRIMARY KEY,
    product_name VARCHAR(150) NOT NULL,
    brand VARCHAR(100) NOT NULL,
    category_id INT NOT NULL,
    purchase_date DATE NOT NULL,
    purchase_price DECIMAL(10, 2) NOT NULL,
    warranty_months INT NOT NULL,
    warranty_expiry_date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_products_category
        FOREIGN KEY (category_id)
        REFERENCES categories(category_id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
);

-- 3. Maintenance Table
CREATE TABLE IF NOT EXISTS maintenance (
    maintenance_id INT AUTO_INCREMENT PRIMARY KEY,
    product_id INT NOT NULL,
    service_date DATE NOT NULL,
    repair_description TEXT NOT NULL,
    repair_cost DECIMAL(10, 2) NOT NULL DEFAULT 0.00,
    next_maintenance_date DATE NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_maintenance_product
        FOREIGN KEY (product_id)
        REFERENCES products(product_id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- Insert default starter categories
INSERT IGNORE INTO categories (category_name) VALUES
    ('Electronics'),
    ('Home Appliances'),
    ('Furniture'),
    ('Vehicles'),
    ('Office Equipment'),
    ('Tools & Machinery');