SELECT date_trunc('week', created_at) as week, count(*) as sessions FROM events GROUP BY 1 ORDER BY 1
