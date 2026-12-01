-- Hotel bed-nights and occupancy: year-on-year growth, 2015-2025
-- Source: KNBS Economic Survey 2026, Table 12.7 (bed-nights in thousands)
-- Uses LAG() to compare each year with the previous one; 2015 has no previous year, so it is NULL
-- Check (2025): occupied +12.61%, available +17.11%, occupancy -1.1 pp, matching the notebook (Section 2.2)

SELECT
  Year,
  Occupied_Bed_Nights,
  Available_Bed_Nights,
  Occupancy_Rate,

  ROUND(
    (Occupied_Bed_Nights - LAG(Occupied_Bed_Nights) OVER (ORDER BY Year))
    / LAG(Occupied_Bed_Nights) OVER (ORDER BY Year) * 100, 2
  ) AS Occupied_Growth_Pct,

  ROUND(
    (Available_Bed_Nights - LAG(Available_Bed_Nights) OVER (ORDER BY Year))
    / LAG(Available_Bed_Nights) OVER (ORDER BY Year) * 100, 2
  ) AS Available_Growth_Pct,

  ROUND(Occupancy_Rate - LAG(Occupancy_Rate) OVER (ORDER BY Year), 1) AS Occupancy_Change_pp

FROM `organic-depth-515108-s8.kenya_tourism.accommodation_performance`
ORDER BY Year;