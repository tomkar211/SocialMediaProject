

DROP TABLE IF EXISTS ORDER_DETAILS;
DROP TABLE IF EXISTS ORDERS;
DROP TABLE IF EXISTS PRODUCTS;
DROP TABLE IF EXISTS CUSTOMERS;

CREATE TABLE CUSTOMERS (
	cust_no INTEGER,
	cust_name VARCHAR(100),
	street VARCHAR(100),
	"number" INTEGER,
	town VARCHAR(100),
	postcode INTEGER CHECK (postcode >= 0 AND postcode <= 99999),
	cr_limit DECIMAL(10,2) CHECK (cr_limit >= 0),
	curr_balance DECIMAL(10,2) CHECK (curr_balance >= 0),
	PRIMARY KEY(cust_no)
	);

CREATE TABLE PRODUCTS (
	prod_code INTEGER,
	description TEXT,
	prod_origin CHAR(2),
	list_price DECIMAL(10,2),
	qty_on_hand DECIMAL(10,2) CHECK (qty_on_hand >= 0),
	reorder_level DECIMAL(10,2),
	reorder_qty DECIMAL(10,2),
	PRIMARY KEY(prod_code)
	);

CREATE TABLE ORDERS (
	order_no INTEGER,
	order_date DATE NOT NULL,
	cust_no INTEGER,
	PRIMARY KEY (order_no),
	FOREIGN KEY (cust_no) REFERENCES CUSTOMERS(cust_no)
	);

CREATE TABLE ORDER_DETAILS (
	order_no INTEGER,
	prod_code INTEGER,
	order_qty DECIMAL(10,2) CHECK (order_qty >= 10),
	order_price DECIMAL(10,2),
	PRIMARY KEY (order_no, prod_code),
	FOREIGN KEY (order_no) REFERENCES ORDERS(order_no),
	FOREIGN KEY (prod_code) REFERENCES PRODUCTS(prod_code)
	);