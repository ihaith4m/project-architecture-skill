CREATE TABLE customers (id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(100), email VARCHAR(150), api_key CHAR(40));
CREATE TABLE products (id INT AUTO_INCREMENT PRIMARY KEY, name VARCHAR(100), price_cents INT, stock INT NOT NULL);
CREATE TABLE orders (id INT AUTO_INCREMENT PRIMARY KEY, customer_id INT NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'new', -- new, paid, shipped
  created_at DATETIME NOT NULL, refund_cents INT NULL) ENGINE=InnoDB;
CREATE TABLE order_items (id INT AUTO_INCREMENT PRIMARY KEY, order_id INT, product_id INT, qty INT, price_cents INT);
