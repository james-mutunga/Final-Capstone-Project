-- Share of international arrivals by purpose of visit, 2023-2025 (%)
-- Source: KNBS Economic Survey 2026, Table 12.2
-- Check: 2025 holiday share = 47.80%, matching the notebook (Section 1.5)

WITH totals AS (
  SELECT
    Year,
    Holiday,
    Business,
    Transit,
    Other,
    Holiday + Business + Transit + Other AS Total_Arrivals
  FROM `organic-depth-515108-s8.kenya_tourism.purpose_of_visit`
)

SELECT
  Year,
  ROUND(Holiday  / Total_Arrivals * 100, 2) AS Holiday_Share_Pct,
  ROUND(Business / Total_Arrivals * 100, 2) AS Business_Share_Pct,
  ROUND(Transit  / Total_Arrivals * 100, 2) AS Transit_Share_Pct,
  ROUND(Other    / Total_Arrivals * 100, 2) AS Other_Share_Pct
FROM totals
WHERE Year >= 2023
ORDER BY Year;