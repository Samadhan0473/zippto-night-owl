-- 1) IST time: rows ending in Z are UTC (+5:30). Fix city spellings.
CREATE TABLE s1 AS SELECT DISTINCT order_id, customer_id, store_id, rider_id,
 CASE lower(trim(city)) WHEN 'mumbai' THEN 'Mumbai' WHEN 'bombay' THEN 'Mumbai'
  WHEN 'bengaluru' THEN 'Bengaluru' WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru'
  WHEN 'gurugram' THEN 'Gurugram' WHEN 'gurgaon' THEN 'Gurugram'
  WHEN 'hyderabad' THEN 'Hyderabad' WHEN 'hyd' THEN 'Hyderabad' END AS city,
 CASE WHEN created_at LIKE '%Z' THEN datetime(replace(replace(created_at,'T',' '),'Z',''),'+330 minutes')
      ELSE datetime(created_at) END AS ist,
 status, CAST(gmv AS REAL) gmv, CAST(discount AS REAL) discount, CAST(delivery_fee AS REAL) fee,
 CAST(promised_minutes AS REAL) promised, CAST(NULLIF(delivered_minutes,'') AS REAL) delivered, is_test
FROM raw_orders;           -- DISTINCT removes duplicates AFTER time and city are standardised
-- 2) remove test orders
CREATE TABLE s2 AS SELECT * FROM s1 WHERE lower(is_test) <> 'true';
-- 3) one row per delivered order, with its refund attached
CREATE TABLE refunds AS SELECT substr(order_id,1,length(order_id)-2) AS order_id, -SUM(gmv) AS refund
 FROM s2 WHERE status='REFUNDED' GROUP BY 1;
CREATE TABLE base AS SELECT o.*, COALESCE(r.refund,0) refund,
 CAST(strftime('%H',ist) AS INT) hr, ist>='2026-09-28' AS post,
 date(ist,'-'||((CAST(strftime('%w',ist) AS INT)+6)%7)||' days') AS week
 FROM s2 o LEFT JOIN refunds r USING(order_id) WHERE status='DELIVERED';
-- 4) night store cost per city-week (7 nights x night stores x 2300), spread over that city-week's night orders
CREATE TABLE storecost AS SELECT b.city, b.week, 7*2300.0*n.stores/COUNT(*) AS per_order
 FROM base b JOIN (SELECT city, COUNT(*) stores FROM stores WHERE lower(night_enabled)='true' GROUP BY city) n USING(city)
 WHERE b.post AND b.hr<4 GROUP BY b.city, b.week;
CREATE TABLE orders_clean AS SELECT b.*, b.hr<4 AS night, x.experiment_group AS grp,
 0.22*(gmv-discount)+fee AS net_rev, CAST(c.rider_cost_per_order AS REAL) rider, 7.0 AS packaging,
 CASE WHEN b.post AND b.hr<4 THEN s.per_order ELSE 0 END AS store_cost
 FROM base b JOIN rider_cost c ON CAST(c.hour AS INT)=b.hr
 LEFT JOIN experiment x USING(customer_id)
 LEFT JOIN storecost s ON s.city=b.city AND s.week=b.week;
ALTER TABLE orders_clean ADD COLUMN cm REAL;
UPDATE orders_clean SET cm = net_rev - rider - packaging - store_cost;
