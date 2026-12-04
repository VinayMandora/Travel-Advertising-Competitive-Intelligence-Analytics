-- The competitive benchmark is aggregated BEFORE joining advertising or search facts.
-- Every quote has the same room, rate plan, nights and currency by source contract.
CREATE VIEW quote_summary AS
SELECT date, hotel_id, COUNT(*) AS quote_count, AVG(price_gbp) AS competitor_avg_gbp,
       MIN(price_gbp) AS competitor_min_gbp, MAX(price_gbp) AS competitor_max_gbp
FROM competitor_quotes GROUP BY date, hotel_id;

CREATE VIEW competitive_daily AS
SELECT o.date, o.hotel_id, h.market, h.stars, h.guest_rating, o.our_price_gbp,
       COALESCE(q.quote_count,0) AS quote_count,
       CASE WHEN q.quote_count >= 2 THEN q.competitor_avg_gbp END AS competitor_avg_gbp,
       CASE WHEN q.quote_count >= 2 THEN q.competitor_min_gbp END AS competitor_min_gbp,
       CASE WHEN q.quote_count >= 2 THEN 100.0*o.our_price_gbp/q.competitor_avg_gbp END AS price_index,
       CASE WHEN q.quote_count < 2 OR q.quote_count IS NULL THEN 'Unknown'
            WHEN o.our_price_gbp/q.competitor_avg_gbp > 1.05 THEN 'Above market'
            WHEN o.our_price_gbp/q.competitor_avg_gbp < 0.95 THEN 'Below market'
            ELSE 'Near parity' END AS price_band
FROM offers o JOIN hotels h USING(hotel_id)
LEFT JOIN quote_summary q USING(date,hotel_id);

CREATE VIEW ad_enriched AS
SELECT a.*, c.market, c.stars, c.guest_rating, c.quote_count, c.price_index, c.price_band,
       c.our_price_gbp, date(a.date, '-' || ((CAST(strftime('%w',a.date) AS INTEGER)+6)%7) || ' days') AS week
FROM advertising a JOIN competitive_daily c USING(date,hotel_id);

CREATE VIEW search_enriched AS
SELECT s.*, c.market, c.price_index, c.price_band,
       date(s.date, '-' || ((CAST(strftime('%w',s.date) AS INTEGER)+6)%7) || ' days') AS week
FROM search_sessions s JOIN competitive_daily c USING(date,hotel_id);
