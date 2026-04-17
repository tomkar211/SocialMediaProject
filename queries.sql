
-- Ερώτηση 1
SELECT cust_name
FROM CUSTOMERS
ORDER BY curr_balance DESC;

--Ερώτηση 2
SELECT prod_code
FROM PRODUCTS
WHERE qty_on_hand < reorder_level;

--Ερώτηση 3
SET datestyle = 'DMY';
SELECT c.cust_name
FROM CUSTOMERS c, ORDERS o, PRODUCTS p, ORDER_DETAILS od
WHERE c.cust_no = o.cust_no 
	AND o.order_no = od.order_no
	AND od.prod_code = p.prod_code
	AND p.description = 'Almond-Choco'
	AND o.order_date BETWEEN '01-04-2025' AND '30-04-2025';


--Ερώτηση 4
SELECT p.prod_code, o.order_no, o.order_date
FROM ORDERS o, PRODUCTS p, ORDER_DETAILS od
WHERE p.prod_code = od.prod_code
	AND o.order_no = od.order_no
	AND od.order_qty > p.reorder_qty;


--Ερώτηση 5
SELECT od.order_no, od.order_price
FROM PRODUCTS p, ORDER_DETAILS od, ORDERS o
WHERE o.order_no = od.order_no
	AND p.prod_code = od.prod_code
	AND p.description = 'OrangeChoco'
	AND od.order_qty = (
	SELECT MAX(od1.order_qty)
	FROM ORDER_DETAILS od1, PRODUCTS p1
	WHERE od1.prod_code = p1.prod_code
	AND p1.description = 'OrangeChoco'
	);


--Ερώτηση 6
SELECT town
FROM CUSTOMERS
GROUP BY town
HAVING AVG(cr_limit) > 9000;


--Ερώτηση 7
SELECT p.prod_code,
	(SELECT MIN(od1.order_qty * od1.order_price) 
	 FROM ORDER_DETAILS od1 
	 WHERE od1.prod_code = p.prod_code) as min_value,
	(SELECT MAX(od2.order_qty * od2.order_price) 
	 FROM ORDER_DETAILS od2 
	 WHERE od2.prod_code = p.prod_code) as max_value
FROM PRODUCTS p;