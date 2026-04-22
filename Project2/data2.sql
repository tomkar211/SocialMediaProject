-- Εισαγωγή CUSTOMERS
COPY CUSTOMERS 
FROM 'C:\Data\testset1\Project2-TestSet01\CUSTOMER-data.csv' 
WITH (FORMAT csv, HEADER true, DELIMITER',', QUOTE '''', ENCODING 'UTF8');

-- Μερικά manual inserts για να επιστρέφουν όλα τα queries δεδομένα.  
INSERT INTO CUSTOMERS (cust_no, cust_name, street, "number", town, postcode, cr_limit, curr_balance)
VALUES 
(1001, 'Αλεξίου Ο.Ε', 'Πανδοσίας', 55, 'Νέα Σμύρνη', 17121, 1000.00, 800.00 ),
(1002, 'Χατζής Α.Β.Ε.Ε', 'Δημοκρατίας', 23, 'Ξάνθη', 67100, 2500.00, 300.00 ),
(1003, 'Κωνσταντίνου Ο.Ε', 'Μακεδονομάχων', 12, 'Φλώρινα', 53078, 500.00, 700.00 ),
(1004, 'AΦΟΙ Πετρόπουλου', 'Βεΐκου', 133, 'Γαλάτσι', 11125, 15000.00, 1800.00 ),
(1005, 'Μάξιμος Αγγελόπουλος', 'Εγνατία', 76, 'Θεσσαλονίκη', 54622, 2550.00, 0.00 ),
(1006, 'Διαμαντής-Τυμβίου Ο.Ε.', 'Μαγούλας', 226, 'Θεσσαλονίκη', 28552, 8939.75, 3026.11),
(1007, 'Μαυρομμάτης Α.Β.Ε.Ε.', 'Πλ. Παγκρατίου', 201, 'Αλεξανδρούπολη', 72748, 16330.44, 15034.12),
(1008, 'Ξενάκη Α.Β.Ε.Ε.', 'Ακραιφνίου', 142, 'Μυτιλήνη', 76587, 6543.56, 3362.49),
(1009, 'Καπετάνιος-Παπαδάκης Ο.Ε.', 'Πάροδος Γαλατάδων', 204, 'Ηγουμενίτσα', 20950, 3638.33, 3164.1),
(1010, 'Μοσχοβάκη Ξένου και Τσώτσης', 'Αγίου Νικολάου', 269, 'Κόρινθος', 33931, 11292.17, 12805.16),
(1011, 'Δημήτριος Τζέλος', 'Προφήτη Ηλία', 21, 'Θεσσαλονίκη', 54622, 250.00, 0.00 );

-- Εισαγωγή PRODUCTS
COPY PRODUCTS 
FROM 'C:\Data\testset1\Project2-TestSet01\PRODUCT-data.csv' 
WITH (FORMAT csv, HEADER true, DELIMITER ',', QUOTE '''',ENCODING 'UTF8');

INSERT INTO PRODUCTS (prod_code, description, prod_origin, list_price, qty_on_hand, reorder_level, reorder_qty)
VALUES
(1101, 'OrangeChoco', 'SA', 17.00, 107.00, 15.00, 40.00),
(1102, 'CocoaPowder', 'CA', 13.00, 171.00, 20.00, 55.00),
(1103, 'CaramelChoco', 'AS', 19.00, 7.00, 10.00, 70.00),
(1104, 'VanillaCocoa', 'EA', 13.00, 54.00, 20.00, 250.00),
(1105, 'Praline Chocolate Block', 'SA',34.7,190,197,330),
(1106, 'Truffle Chocolate with Hazelnut', 'WA',38.15,394,108,327),
(1107, 'Praline Chocolate Block', 'CA',36.36,799,159,418),
(1108, 'White Chocolate Organic', 'WA',30.87,84,83,486),
(1109, 'Milk Chocolate Powder', 'SA',36.91,768,113,310),
(1110, 'Milk Chocolate with Hazelnut', 'CA', 41.34,648,195,132),
(1111,'Almond-Choco','WA',15.0,50,100,200),
(1112, 'Dark Chocolate Organic', 'WA', 40.55, 637, 113,171);

-- Εισαγωγή ORDERS

SET Datestyle = 'DMY';
COPY ORDERS 
FROM 'C:\Data\testset1\Project2-TestSet01\ORDERS-data.csv' 
WITH (FORMAT csv, HEADER true, DELIMITER ',', QUOTE '''',  ENCODING 'UTF8');

INSERT INTO ORDERS(order_no, order_date, cust_no)
VALUES
(5001, '05-04-2025', 998),
(5002, '20-04-2024', 1002),
(5003, '10-02-2025', 1003),
(5004, '05-04-2025', 1004),
(5005, '12-05-2025', 1006),
(5006, '18-05-2025', 1006),
(5007, '25-06-2025', 1007),
(5008, '25-06-2025', 1008),
(5009, '12-08-2025', 1009),	
(5010, '12-08-2025', 1001),
(5011, '24-01-2024', 1005),
(5012, '07-06-2024', 1006),
(5013, '02-12-2023', 1003),
(5014, '09-05-2024', 1001),
(5015, '29-03-2023', 1002);


-- Εισαγωγή ORDER_DETAILS
COPY ORDER_DETAILS 
FROM 'C:\Data\testset1\Project2-TestSet01\ORDER_DEATILS-data.csv' 
WITH (FORMAT csv, HEADER true, DELIMITER ',', QUOTE '''', ENCODING 'UTF8');

INSERT INTO ORDER_DETAILS(order_no, prod_code, order_qty, order_price)
VALUES
(5001, 1111, 25.00, 13.00),
(5002, 1008, 15.00, 17.00),
(5003, 1009, 40.00, 38.15),
(5004, 1007, 12.00, 35.00),
(5005, 1010, 500.00, 36.36),
(5006, 1008, 450.00, 41.34),
(5007, 1008, 14, 13.56),
(5008, 1007, 197, 10.0),
(5009, 1006, 176, 34.31),
(5010, 1009, 45, 41.78),
(5011, 1003, 81, 12.0),
(5012, 1002, 176, 10.19),
(5013, 1101, 94, 11.31),
(5014, 1004, 184, 10.06),
(5015, 1005, 59, 23.56);


SELECT * 
FROM CUSTOMERS;

SELECT * 
FROM PRODUCTS;


SELECT * 
FROM ORDERS;

SELECT * 
FROM ORDER_DETAILS;
