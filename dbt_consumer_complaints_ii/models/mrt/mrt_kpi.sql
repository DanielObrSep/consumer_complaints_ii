WITH base AS (
  SELECT
    date_received,
    time_to_responde,
    timely_response
  FROM {{ ref('mrt_clean_consumer_complaints') }}
)

SELECT
  DATE_TRUNC('month', date_received) AS month_date,
  COUNT(*) AS complaint_id,
  AVG(time_to_responde) AS avg_time_to_responde,
  AVG(CASE WHEN timely_response THEN 1 ELSE 0 END) AS rate_timely_response
FROM base
GROUP BY 1
ORDER BY 1
