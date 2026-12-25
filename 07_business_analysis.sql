
-- Q1. Total delivered orders after cleaning
SELECT COUNT(*) AS total_delivered_orders
FROM read_csv_auto('output/cleaned_delivered_orders.csv');


-- Q2. Net GMV by city since launch
WITH delivered AS (
    SELECT *
    FROM read_csv_auto('output/cleaned_delivered_orders.csv')
    WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
),
refunds AS (
    SELECT
        REPLACE(order_id, '-R', '') AS original_order_id,
        SUM(-gmv) AS refund_gmv
    FROM read_csv_auto('output/cleaned_refunds.csv')
    GROUP BY 1
)
SELECT
    d.city,
    SUM(d.gmv) AS total_gmv,
    SUM(COALESCE(r.refund_gmv, 0)) AS refunds,
    SUM(d.gmv) - SUM(COALESCE(r.refund_gmv, 0)) AS net_gmv,
    RANK() OVER (
        ORDER BY SUM(d.gmv) - SUM(COALESCE(r.refund_gmv, 0)) DESC
    ) AS city_rank
FROM delivered d
LEFT JOIN refunds r
    ON d.order_id = r.original_order_id
GROUP BY d.city
ORDER BY city_rank;


-- Q3. Night order share since launch
SELECT
    COUNT(*) AS total_orders,
    COUNT(*) FILTER (
        WHERE EXTRACT(HOUR FROM created_at_ist) BETWEEN 0 AND 3
    ) AS night_orders,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE EXTRACT(HOUR FROM created_at_ist) BETWEEN 0 AND 3
        ) / COUNT(*), 2
    ) AS night_order_share_percentage
FROM read_csv_auto('output/cleaned_delivered_orders.csv')
WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00';



-- Q4. AOV: Night vs Day since launch
SELECT
    CASE
        WHEN EXTRACT(HOUR FROM created_at_ist) BETWEEN 0 AND 3
        THEN 'Night'
        ELSE 'Day'
    END AS hour_band,
    COUNT(*) AS orders,
    SUM(gmv) AS total_gmv,
    ROUND(SUM(gmv) / COUNT(*), 2) AS aov
FROM read_csv_auto('output/cleaned_delivered_orders.csv')
WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
GROUP BY
    CASE
        WHEN EXTRACT(HOUR FROM created_at_ist) BETWEEN 0 AND 3
        THEN 'Night'
        ELSE 'Day'
    END
ORDER BY hour_band;


-- Q5. On-time delivery percentage: Night vs Day
SELECT
    CASE
        WHEN EXTRACT(HOUR FROM created_at_ist) BETWEEN 0 AND 3
        THEN 'Night'
        ELSE 'Day'
    END AS hour_band,
    COUNT(*) AS total_orders,
    COUNT(*) FILTER (
        WHERE delivered_minutes IS NOT NULL
    ) AS orders_with_delivery_time,
    COUNT(*) FILTER (
        WHERE delivered_minutes <= promised_minutes
    ) AS on_time_orders,
    ROUND(
        100.0 * COUNT(*) FILTER (
            WHERE delivered_minutes <= promised_minutes
        ) / COUNT(*), 2
    ) AS on_time_percentage
FROM read_csv_auto('output/cleaned_delivered_orders.csv')
WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
GROUP BY
    CASE
        WHEN EXTRACT(HOUR FROM created_at_ist) BETWEEN 0 AND 3
        THEN 'Night'
        ELSE 'Day'
    END
ORDER BY hour_band;



-- Q6. Contribution margin per order: Night vs Day

WITH night_cost AS (
    SELECT
        COUNT(*) * 2300 *
        (
            SELECT
                DATE_DIFF(
                    'day',
                    DATE '2026-09-28',
                    MAX(CAST(created_at_ist AS DATE))
                ) + 1
            FROM read_csv_auto('output/cleaned_delivered_orders.csv')
            WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
        ) AS fixed_cost
    FROM read_csv_auto('data/stores.csv')
    WHERE night_enabled = TRUE
),

grouped AS (
    SELECT
        hour_band,
        COUNT(*) AS total_orders,
        SUM(net_revenue) AS net_revenue,
        SUM(variable_cost) AS variable_cost
    FROM read_csv_auto('output/orders_with_economics.csv')
    GROUP BY hour_band
)

SELECT
    g.hour_band,
    g.total_orders,
    ROUND(g.net_revenue, 2) AS net_revenue,
    ROUND(g.variable_cost, 2) AS rider_and_packaging_cost,

    ROUND(
        g.net_revenue
        - g.variable_cost
        - CASE
            WHEN g.hour_band = 'Night' THEN n.fixed_cost
            ELSE 0
          END,
        2
    ) AS total_contribution,

    ROUND(
        (
            g.net_revenue
            - g.variable_cost
            - CASE
                WHEN g.hour_band = 'Night' THEN n.fixed_cost
                ELSE 0
              END
        ) / g.total_orders,
        2
    ) AS contribution_per_order

FROM grouped g
CROSS JOIN night_cost n
ORDER BY g.hour_band;


-- Q7. City with worst night contribution margin per order
SELECT
    city,
    orders AS night_orders,
    ROUND(contribution, 2) AS total_contribution,
    ROUND(cm_per_order, 2) AS contribution_per_order
FROM read_csv_auto('output/city_night_margin.csv')
ORDER BY cm_per_order ASC;



-- Q8. Night repeat rate
WITH customer_night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM read_csv_auto('output/cleaned_delivered_orders.csv')
    WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
      AND EXTRACT(HOUR FROM created_at_ist) BETWEEN 0 AND 3
    GROUP BY customer_id
)
SELECT
    COUNT(*) AS customers_with_night_orders,
    COUNT(*) FILTER (WHERE night_orders >= 2)
        AS repeat_night_customers,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE night_orders >= 2)
        / COUNT(*), 2
    ) AS night_repeat_rate
FROM customer_night_orders;


-- Q9. Refund rate: Night vs Day since launch
WITH delivered AS (
    SELECT
        order_id,
        gmv,
        CASE
            WHEN EXTRACT(HOUR FROM created_at_ist) BETWEEN 0 AND 3
            THEN 'Night'
            ELSE 'Day'
        END AS hour_band
    FROM read_csv_auto('output/cleaned_delivered_orders.csv')
    WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
),
refunds AS (
    SELECT
        REPLACE(order_id, '-R', '') AS original_order_id,
        SUM(-gmv) AS refunded_gmv
    FROM read_csv_auto('output/cleaned_refunds.csv')
    GROUP BY 1
)
SELECT
    d.hour_band,
    ROUND(SUM(d.gmv), 2) AS total_gmv,
    ROUND(SUM(COALESCE(r.refunded_gmv, 0)), 2) AS refunded_gmv,
    ROUND(
        100.0 * SUM(COALESCE(r.refunded_gmv, 0))
        / SUM(d.gmv), 2
    ) AS refund_rate_percentage
FROM delivered d
LEFT JOIN refunds r
    ON d.order_id = r.original_order_id
GROUP BY d.hour_band
ORDER BY d.hour_band;


-- Q10. Duplicate order rows removed
SELECT
    COUNT(*) - COUNT(DISTINCT order_id)
        AS duplicate_order_rows_removed
FROM read_csv_auto('data/orders.csv');


-- Q11. Raw rows with UTC timestamps
SELECT
    COUNT(*) AS raw_utc_timestamp_rows
FROM read_csv_auto('data/orders.csv')
WHERE source_system = 'legacy_pos';



-- Q12. Free-delivery experiment: night orders per assigned user and lift
WITH night_orders AS (
    SELECT
        customer_id,
        COUNT(*) AS night_orders
    FROM read_csv_auto('output/cleaned_delivered_orders.csv')
    WHERE created_at_ist >= TIMESTAMP '2026-09-28 00:00:00'
      AND EXTRACT(HOUR FROM created_at_ist) BETWEEN 0 AND 3
    GROUP BY customer_id
),
user_orders AS (
    SELECT
        a.experiment_group,
        a.customer_id,
        COALESCE(n.night_orders, 0) AS night_orders
    FROM read_csv_auto('data/experiment_assignment.csv') a
    LEFT JOIN night_orders n
        ON a.customer_id = n.customer_id
),
group_summary AS (
    SELECT
        experiment_group,
        COUNT(*) AS assigned_users,
        SUM(night_orders) AS total_night_orders,
        AVG(night_orders) AS night_orders_per_user
    FROM user_orders
    GROUP BY experiment_group
)
SELECT
    experiment_group,
    assigned_users,
    total_night_orders,
    ROUND(night_orders_per_user, 4)
        AS night_orders_per_user,
    ROUND(
        100.0 * (
            MAX(CASE WHEN experiment_group = 'free_delivery'
                THEN night_orders_per_user END) OVER ()
            -
            MAX(CASE WHEN experiment_group = 'control'
                THEN night_orders_per_user END) OVER ()
        )
        /
        NULLIF(
            MAX(CASE WHEN experiment_group = 'control'
                THEN night_orders_per_user END) OVER (), 0
        ), 2
    ) AS lift_percentage
FROM group_summary
ORDER BY experiment_group;
