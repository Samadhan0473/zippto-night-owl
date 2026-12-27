# Answer table

## Q1 Delivered orders after cleaning

| orders |
|---|
| 316981 |

```sql
SELECT COUNT(*) AS orders FROM orders_clean;
```

## Q2 Net GMV by city since launch

| city | net_gmv |
|---|---|
| Bengaluru | 32123771.74 |
| Mumbai | 29164027.49 |
| Gurugram | 17017372.66 |
| Hyderabad | 16815852.52 |

```sql
SELECT city, ROUND(SUM(gmv-refund),2) net_gmv FROM orders_clean WHERE post GROUP BY city ORDER BY 2 DESC;
```

## Q3 Night share of orders since launch (%)

| night_share_pct |
|---|
| 16.89 |

```sql
SELECT ROUND(100.0*AVG(night),2) night_share_pct FROM orders_clean WHERE post;
```

## Q4 AOV night vs day since launch

| period | aov |
|---|---|
| day | 575.3 |
| night | 475.08 |

```sql
SELECT CASE night WHEN 1 THEN 'night' ELSE 'day' END period, ROUND(AVG(gmv),2) aov FROM orders_clean WHERE post GROUP BY night;
```

## Q5 On-time % since launch

| period | ontime_pct |
|---|---|
| day | 66.58 |
| night | 80.31 |

```sql
SELECT CASE night WHEN 1 THEN 'night' ELSE 'day' END period, ROUND(100.0*AVG(delivered<=promised),2) ontime_pct FROM orders_clean WHERE post GROUP BY night;
```

## Q6 Contribution margin per order since launch (all night store-nights included)

| period | cm_per_order |
|---|---|
| day | 97.17 |
| night | -21.52 |

```sql
SELECT CASE night WHEN 1 THEN 'night' ELSE 'day' END period,
 ROUND((SUM(net_rev-rider-packaging) - night*2300.0*56*(SELECT COUNT(*) FROM stores WHERE lower(night_enabled)='true'))/COUNT(*),2) cm_per_order
 FROM orders_clean WHERE post GROUP BY night;
```

## Q7 Night contribution margin per order by city (most negative first)

| city | night_cm_per_order |
|---|---|
| Hyderabad | -52.14 |
| Gurugram | -50.65 |
| Mumbai | -9.41 |
| Bengaluru | -1.77 |

```sql
SELECT city, ROUND(AVG(cm),2) night_cm_per_order FROM orders_clean WHERE post AND night GROUP BY city ORDER BY 2;
```

## Q8 Night repeat rate (%)

| repeat_pct |
|---|
| 85.72 |

```sql
SELECT ROUND(100.0*AVG(n>=2),2) repeat_pct FROM (SELECT customer_id, COUNT(*) n FROM orders_clean WHERE post AND night GROUP BY customer_id);
```

## Q9 Refund rate since launch (% of GMV)

| period | refund_pct |
|---|---|
| day | 1.81 |
| night | 2.719 |

```sql
SELECT CASE night WHEN 1 THEN 'night' ELSE 'day' END period, ROUND(100.0*SUM(refund)/SUM(gmv),3) refund_pct FROM orders_clean WHERE post GROUP BY night;
```

## Q10 Duplicate rows removed

| duplicates |
|---|
| 3702 |

```sql
SELECT (SELECT COUNT(*) FROM raw_orders)-(SELECT COUNT(*) FROM s1) AS duplicates;
```

## Q11 Raw rows with UTC timestamps

| utc_rows |
|---|
| 102224 |

```sql
SELECT COUNT(*) utc_rows FROM raw_orders WHERE created_at LIKE '%Z';
```

## Q12 Night orders per assigned user since launch

| experiment_group | users | night_orders | per_user |
|---|---|---|---|
| control | 20902 | 13589 | 0.6501 |
| free_delivery | 21098 | 15754 | 0.7467 |

```sql
SELECT x.experiment_group, COUNT(DISTINCT x.customer_id) users, COUNT(o.order_id) night_orders,
 ROUND(1.0*COUNT(o.order_id)/COUNT(DISTINCT x.customer_id),4) per_user
 FROM experiment x LEFT JOIN orders_clean o ON o.customer_id=x.customer_id AND o.post AND o.night GROUP BY 1;
```