# Data dictionary & source contracts

All five files are seeded synthetic CSVs; no PII. Default generation uses 84 consecutive observation dates starting Monday 2025-01-06. Currency is GBP. IDs are fictional. `--reuse-data` accepts the exact schemas below, with the same semantics; it is not an automatic real-world data adapter.

| Table / file | Grain | Key | Purpose |
|---|---|---|---|
| hotels | One fictional property | hotel_id | Hotel master |
| offers | One owned rate per hotel/day | date, hotel_id | Our comparable rate |
| competitor_quotes | One competitor rate per hotel/day/competitor | date, hotel_id, competitor | Benchmark; absent quote = unknown |
| advertising | One daily hotel/channel/device aggregate | campaign_id; date, hotel_id, channel, device also unique | Paid-media performance |
| search_sessions | One assigned session and its selected top result | session_id | Separate randomized ranking simulation |

## Fields

| Column | Type / unit | Meaning |
|---|---|---|
| hotel_id | string | Fictional H001–H048 |
| market | category | London, Paris, Barcelona, Rome, Amsterdam, Lisbon |
| stars | integer 1–5 | Hotel star category |
| guest_rating | float 1–5 | Simulated guest rating |
| date | ISO YYYY-MM-DD | Observation / attribution day in UTC-like calendar, no time-of-day modelling |
| our_price_gbp | positive decimal | Own one-night room-only refundable rate |
| currency | GBP | Same currency for all quotes |
| rate_plan | standard_refundable_room_only | Same rate conditions |
| nights | integer 1 | Comparable duration |
| competitor | OTA A/B/C | Anonymous fictional competitors |
| price_gbp | positive decimal | Competitor quote |
| campaign_id | string | Unique aggregate identifier, not a persistent actual campaign |
| channel | category | Sponsored search, Display, Metasearch |
| device | category | Mobile, Desktop |
| impressions | nonnegative integer | Paid ad exposures |
| clicks | nonnegative integer | Paid ad clicks, ≤ impressions |
| bookings | nonnegative integer | Paid attributed bookings, ≤ clicks |
| spend_gbp | decimal | Simulated click-billed cost |
| gross_booking_value_gbp | decimal | Traveler booking value, zero for no bookings |
| platform_revenue_gbp | decimal | 14% of attributed gross booking value (rounded), hypothetical commission |
| session_id | string | Unique assigned search session |
| variant | category | Click-focused or Booking-focused |
| clicked | binary | Selected top result was clicked |
| booked | binary | Selected top result booked; implies clicked |

## SQL-derived fields

`quote_count`: observed competitor count. `competitor_avg_gbp`: average rate only when ≥2 quotes. `price_index`: 100 × own / competitor mean. `price_band`: Unknown when coverage inadequate, Above market when >105, Below market when <95, otherwise Near parity. `week`: Monday of each observation week. The price index is equal-weighted by covered hotel-day, not volume-weighted. Missing data is not imputed.

The facts share a hotel/date dimension but model distinct populations; never sum bookings across them. In a live environment the rate contract must additionally verify taxes, fees, occupancy, room availability and snapshot time; the simulation fixes room/rate/currency/night conditions and omits those fields.
