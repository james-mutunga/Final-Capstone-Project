-- All four tourism segments side by side, 2015-2025 (JOIN on Year)
-- Sources: KNBS Economic Survey 2026, Tables 12.2, 12.7, 12.11, 12.12, 12.13
-- Conferences are summed to one row per year first, so the join doesn't duplicate years
-- Units: arrivals and conferences/delegates are actual counts; bed-nights and visits are in thousands
WITH conferences AS (
  SELECT
    Year,
    SUM(Conferences) AS Total_Conferences,
    SUM(Delegates)   AS Total_Delegates
  FROM `organic-depth-515108-s8.kenya_tourism.conference_tourism`
  GROUP BY Year
)

SELECT
  p.Year,
  p.Holiday + p.Business + p.Transit + p.Other AS Total_Arrivals,
  a.Occupied_Bed_Nights,
  a.Occupancy_Rate,
  c.`Wildlife Attractions`                AS Wildlife_Visits,
  c.`Cultural and Historical Attractions` AS Cultural_Visits,
  conf.Total_Conferences,
  conf.Total_Delegates
FROM `organic-depth-515108-s8.kenya_tourism.purpose_of_visit` AS p
JOIN `organic-depth-515108-s8.kenya_tourism.accommodation_performance` AS a
  ON p.Year = a.Year
JOIN `organic-depth-515108-s8.kenya_tourism.attraction_comparison` AS c
  ON p.Year = c.Year
JOIN conferences AS conf
  ON p.Year = conf.Year
ORDER BY p.Year;