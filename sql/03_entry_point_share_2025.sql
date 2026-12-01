-- International arrivals by entry point, 2025: totals and share (%)
-- Source: KNBS Economic Survey 2026, Table 12.1
-- Check: total = 2,550,641 and JKIA share = 67.43%, matching the notebook (Section 1.4)

SELECT
  SUM(JKIA_2025)          AS JKIA,
  SUM(MIA_2025)           AS MIA,
  SUM(Other_Borders_2025) AS Other_Borders,
  SUM(Total_2025)         AS Total_Arrivals,
  ROUND(SUM(JKIA_2025)          / SUM(Total_2025) * 100, 2) AS JKIA_Share_Pct,
  ROUND(SUM(MIA_2025)           / SUM(Total_2025) * 100, 2) AS MIA_Share_Pct,
  ROUND(SUM(Other_Borders_2025) / SUM(Total_2025) * 100, 2) AS Other_Borders_Share_Pct
FROM `organic-depth-515108-s8.kenya_tourism.tourism_demand`;