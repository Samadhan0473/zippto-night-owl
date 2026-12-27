--Q1 Delivered orders after cleaning
SELECT COUNT(*) AS orders FROM orders_clean;
--Q2 Net GMV by city since launch
SELECT city, ROUND(SUM(gmv-refund),2) net_gmv FROM orders_clean WHERE post GROUP BY city ORDER BY 2 DESC;
--Q3 Night share of orders since launch (%)
SELECT ROUND(100.0*AVG(night),2) night_share_pct FROM orders_clean WHERE post;
--Q4 AOV night vs day since launch
SELECT CASE night WHEN 1 THEN 'night' ELSE 'day' END period, ROUND(AVG(gmv),2) aov FROM orders_clean WHERE post GROUP BY night;
--Q5 On-time % since launch
SELECT CASE night WHEN 1 THEN 'night' ELSE 'day' END period, ROUND(100.0*AVG(delivered<=promised),2) ontime_pct FROM orders_clean WHERE post GROUP BY night;
--Q6 Contribution margin per order since launch (all night store-nights included)
SELECT CASE night WHEN 1 THEN 'night' ELSE 'day' END period,
 ROUND((SUM(net_rev-rider-packaging) - night*2300.0*56*(SELECT COUNT(*) FROM stores WHERE lower(night_enabled)='true'))/COUNT(*),2) cm_per_order
 FROM orders_clean WHERE post GROUP BY night;
--Q7 Night contribution margin per order by city (most negative first)
SELECT city, ROUND(AVG(cm),2) night_cm_per_order FROM orders_clean WHERE post AND night GROUP BY city ORDER BY 2;
--Q8 Night repeat rate (%)
SELECT ROUND(100.0*AVG(n>=2),2) repeat_pct FROM (SELECT customer_id, COUNT(*) n FROM orders_clean WHERE post AND night GROUP BY customer_id);
--Q9 Refund rate since launch (% of GMV)
SELECT CASE night WHEN 1 THEN 'night' ELSE 'day' END period, ROUND(100.0*SUM(refund)/SUM(gmv),3) refund_pct FROM orders_clean WHERE post GROUP BY night;
--Q10 Duplicate rows removed
SELECT (SELECT COUNT(*) FROM raw_orders)-(SELECT COUNT(*) FROM s1) AS duplicates;
--Q11 Raw rows with UTC timestamps
SELECT COUNT(*) utc_rows FROM raw_orders WHERE created_at LIKE '%Z';
--Q12 Night orders per assigned user since launch
SELECT x.experiment_group, COUNT(DISTINCT x.customer_id) users, COUNT(o.order_id) night_orders,
 ROUND(1.0*COUNT(o.order_id)/COUNT(DISTINCT x.customer_id),4) per_user
 FROM experiment x LEFT JOIN orders_clean o ON o.customer_id=x.customer_id AND o.post AND o.night GROUP BY 1;
