-- Wildlife vs cultural/historical attraction visits: 2019 vs 2025 (thousands)
-- Source: KNBS Economic Survey 2026, Tables 12.11 and 12.13 (TOTAL rows)
-- Column names contain spaces, so they are wrapped in backticks
-- Check: 2025 ratio = 3.56 (the "3.6x" in the findings); 2019 ratio = 3.01, so the gap has widened

SELECT
  Year,
  `Wildlife Attractions` AS Wildlife_Visits,
  `Cultural and Historical Attractions` AS Cultural_Visits,
  ROUND(`Wildlife Attractions` / `Cultural and Historical Attractions`, 2) AS Wildlife_to_Cultural_Ratio
FROM `organic-depth-515108-s8.kenya_tourism.attraction_comparison`
WHERE Year IN (2019, 2025)
ORDER BY Year;