-- Total international arrivals by purpose of visit, 2015-2025
-- Source: KNBS Economic Survey 2026, Table 12.2

SELECT
  Year,
  Holiday,
  Business,
  Transit,
  Other,
  Holiday + Business + Transit + Other AS Total_Arrivals
FROM `organic-depth-515108-s8.kenya_tourism.purpose_of_visit`
ORDER BY Year;