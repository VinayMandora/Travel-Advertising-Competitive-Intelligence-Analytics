-- Illustrative stakeholder queries. Run against outputs/warehouse.sqlite.
-- 1. Channel performance (ratios of sums, not averages of daily ratios).
SELECT channel, SUM(impressions) AS impressions, SUM(clicks) AS clicks,
       SUM(bookings) AS bookings, ROUND(100.0*SUM(clicks)/NULLIF(SUM(impressions),0),2) AS ctr_pct,
       ROUND(100.0*SUM(bookings)/NULLIF(SUM(clicks),0),2) AS cvr_pct,
       ROUND(SUM(spend_gbp)/NULLIF(SUM(bookings),0),2) AS cpa_gbp,
       ROUND(SUM(platform_revenue_gbp)/NULLIF(SUM(spend_gbp),0),2) AS platform_roas
FROM ad_enriched GROUP BY channel ORDER BY platform_roas DESC;
-- 2. Market price competitiveness (each hotel-day equally weighted).
SELECT market, COUNT(*) AS hotel_days, COUNT(price_index) AS covered_days,
       ROUND(AVG(price_index),2) AS mean_price_index,
       ROUND(100.0*SUM(CASE WHEN price_band='Above market' THEN 1 ELSE 0 END)/NULLIF(COUNT(price_index),0),2) AS above_market_pct
FROM competitive_daily GROUP BY market ORDER BY mean_price_index DESC;
-- 3. Ranking experiment, intention to treat, per assigned session.
SELECT variant, COUNT(*) AS sessions, SUM(clicked) AS clicks, SUM(booked) AS bookings,
       ROUND(100.0*AVG(booked),2) AS booking_rate_pct,
       ROUND(AVG(gross_booking_value_gbp),2) AS gbv_per_session_gbp
FROM search_enriched GROUP BY variant;
