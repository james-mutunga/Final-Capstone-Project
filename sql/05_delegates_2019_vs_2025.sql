-- Conference delegates by category: 2019 (pre-pandemic) vs 2025
-- Source: KNBS Economic Survey 2026, Table 12.12
-- IF() inside SUM() picks out one year's value for each category
-- Check: international delegates 72,011 -> 38,705 (-46.25%), matching the notebook (Section 4.2)

SELECT
  Category,
  SUM(IF(Year = 2019, Delegates, 0)) AS Delegates_2019,
  SUM(IF(Year = 2025, Delegates, 0)) AS Delegates_2025,
  ROUND(
    (SUM(IF(Year = 2025, Delegates, 0)) - SUM(IF(Year = 2019, Delegates, 0)))
    / SUM(IF(Year = 2019, Delegates, 0)) * 100, 2
  ) AS Change_Pct
FROM `organic-depth-515108-s8.kenya_tourism.conference_tourism`
GROUP BY Category
ORDER BY Category;