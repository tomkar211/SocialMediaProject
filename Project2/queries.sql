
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
	AND o.order_date >= '01-04-2025' AND o.order_date <= '30-04-2025';


--Ερώτηση 4
SELECT p.prod_code, o.order_no, o.order_date
FROM ORDERS o, PRODUCTS p, ORDER_DETAILS od
WHERE p.prod_code = od.prod_code
	AND o.order_no = od.order_no
	AND od.order_qty > p.reorder_qty;


--Ερώτηση 5
SELECT od.order_no, (od.order_qty * od.order_price) AS order_value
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


--Ερώτηση 8
SELECT o.order_date
FROM ORDERS o, ORDER_DETAILS od
WHERE (od.order_no = o.order_no) AND (o.order_date >= '01-06-2025' AND o.order_date <= '30-06-2025')
GROUP BY o.order_date
HAVING SUM(od.order_price * od.order_qty) > 35000;


--Ερώτηση 9
SET datestyle = 'DMY';
SELECT p.prod_code, p.prod_origin, COUNT(DISTINCT o.cust_no) AS num_of_cust
FROM ORDER_DETAILS od, ORDERS o, PRODUCTS p
WHERE (od.order_no = o.order_no) 
	AND (od.prod_code = p.prod_code) 
	AND (o.order_date >= '01-01-2024' AND o.order_date <= '31-01-2024')
GROUP BY p.prod_code, p.prod_origin;


--Ερώτηση 10
SELECT prod_code, description
FROM PRODUCTS
WHERE list_price = (SELECT MAX(list_price)
					FROM PRODUCTS);


--Ερώτηση 11
SELECT o.order_date
FROM ORDERS o, ORDER_DETAILS od
WHERE (o.order_no = od.order_no)
GROUP BY o.order_no, o.order_date
ORDER BY SUM(od.order_price * od.order_qty) DESC
LIMIT 1;

--Ερώτηση 12
SELECT cust_name
FROM CUSTOMERS
EXCEPT
SELECT c.cust_name
FROM CUSTOMERS c, ORDERS o
WHERE (o.cust_no = c.cust_no) AND (o.order_date >= '01-02-2025' AND o.order_date <= '28-02-2025');


--Ερώτηση 13
SELECT DISTINCT c.cust_name
FROM CUSTOMERS c, ORDERS o
WHERE (o.cust_no = c.cust_no) AND (o.order_date = '12-08-2025');

--Ερώτηση 14
SELECT prod_origin
FROM PRODUCTS 
GROUP BY prod_origin
HAVING SUM(list_price * qty_on_hand) = (SELECT MAX(total)
										  FROM (SELECT SUM(list_price * qty_on_hand) AS total
												FROM PRODUCTS
												GROUP BY prod_origin) AS TEMP0
												);



--Ερώτηση 15
SELECT DISTINCT p.prod_code, p.description
FROM PRODUCTS p, ORDER_DETAILS od
WHERE p.prod_code = od.prod_code
	AND order_price < list_price; 


--Ερώτηση 16 
SELECT *
FROM ORDERS
WHERE cust_no NOT IN (SELECT cust_no
					  FROM CUSTOMERS);


--Ερώτηση 17 
SELECT *
FROM CUSTOMERS
WHERE cust_no NOT IN (SELECT cust_no
					  FROM ORDERS 
					  WHERE cust_no IS NOT NULL );


--Ερώτηση 18
SET Datestyle = 'DMY';
SELECT DISTINCT p.prod_code, p.description
FROM PRODUCTS p, ORDERS o, ORDER_DETAILS od
WHERE ((p.prod_code = od.prod_code AND od.order_no = o.order_no) 
		AND (o.order_date >= '01-04-2024' AND o.order_date <= '30-04-2024'))
UNION
SELECT p.prod_code, p.description
FROM PRODUCTS p, ORDERS o, ORDER_DETAILS od
WHERE ((p.prod_code = od.prod_code AND od.order_no = o.order_no) 
		AND (o.order_date >= '01-05-2025' AND o.order_date <= '31-05-2025'))
GROUP BY p.prod_code, p.description
HAVING (COUNT(p.prod_code) >= 2);

--Ερώτηση 19
SELECT p.description, c.cust_name
FROM PRODUCTS p, CUSTOMERS c, ORDERS o, ORDER_DETAILS od
WHERE (o.cust_no = c.cust_no AND o.order_no = od.order_no AND od.prod_code = p.prod_code) AND c.town = 'Ξάνθη';

--Ερώτηση 20
SELECT MAX(curr_balance - cr_limit)
FROM CUSTOMERS
WHERE curr_balance > cr_limit;

