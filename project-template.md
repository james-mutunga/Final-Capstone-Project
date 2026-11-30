# 1. What is the problem you are solving?
> Businesses or your audience care about problems. Make the problem clear and relatable.

Kenya's tourism industry comprises several interconnected segments, including *international travel*, *accommodation*, *wildlife tourism*, *cultural attractions* and *conference tourism*.

Headline growth can hide what is happening inside these segments. International arrivals grew by **15.07% in 2024 and 6.22% in 2025**, yet hotel occupancy slipped from **28.9% to 27.8%** in 2025 and conference capacity utilisation stood at only **11.9%**. Demand, capacity, attraction attendance and conference activity do not move together, and stakeholders who look only at total arrivals miss where growth is real, where capacity is going unused and where recovery is incomplete.

**Problem statement:**

There is a need to examine the performance of these segments individually and collectively, compare their trends, and identify areas of growth, opportunity and underperformance that may require further attention.

**Audience:**

Tourism stakeholders, policymakers, tourism businesses, conference organisers and investors.

**Core question:**

How are different segments of Kenya's tourism industry performing, and what do recent tourism trends reveal about their growth, opportunities and areas requiring attention?

---

# 2. What tools did you use?
> Python? GeoPandas? Google BigQuery?
> Tell your audience how you got the answer. Tools show your capability.
> Dive deep into this in your technical article.

- **Python and Pandas (Jupyter Notebook):** extraction of nine KNBS tables from the Excel workbook, cleaning, reshaping and analysis. The notebook runs from top to bottom after a kernel restart.
- **Data validation:** every extracted table is checked against the totals KNBS reports (for example monthly arrivals against annual totals, and park and museum sums against the TOTAL rows), within rounding tolerance, so errors stop the notebook instead of passing silently.
- **Tableau Public:** interactive charts and dashboards built from thirteen cleaned CSV files exported to `data/processed`.
- **Data source:** Kenya National Bureau of Statistics (KNBS), Economic Survey 2026, Chapter 12: Tourism Sector (Tables 12.1, 12.2, 12.4, 12.7, 12.8, 12.11, 12.12, 12.12 (2) and 12.13).

---

# 3. What insights did you discover?
> Don’t just say “dashboard done.”
> Share the “aha!” moments. They matter more than the visuals.

**The main finding:** Kenya's tourism volumes have recovered and are growing, but growth is slowing and capacity is not being fully used. Activity is also concentrated in a few places and a few entry points.

### 1. Tourism demand: growth continues, but is slowing

- Arrivals rose from **2.09 million (2023) to 2.55 million (2025)**, with growth slowing from 15.07% to 6.22%.
- August is the peak month; March and April are the recurring low season. March 2025 was the only month with negative year-on-year growth (-6.93%).
- **JKIA handled 67.43% of arrivals** in 2025, but its share fell by 3.42 percentage points as MIA grew 49.87% between 2023 and 2025.
- Holiday travel is the largest purpose (**47.80%** of arrivals). Business arrivals grew fastest (+30.23%) while transit fell 18.49%.
- Africa (36.95%) and Europe (29.97%) account for the largest regional shares of departing visitors; the USA is the largest single country (222,500).

### 2. Accommodation: capacity grew faster than demand

- Occupied bed-nights nearly doubled from **5.88 million (2015) to 11.56 million (2025)**.
- In 2025, occupied bed-nights grew **12.61%** but available bed-nights grew **17.11%**, so occupancy fell to 27.8%, still below the 2019 peak of **33.8%**.
- **Coastal Beach accounts for 42.74%** of occupied bed-nights; Nairobi High Class (17.07%) and Central (10.11%) follow. Coastal Hinterland grew fastest (+612.92% since 2015); six of ten zones are above 2019 levels.

### 3. Attractions: wildlife is pulling ahead of cultural sites

- In 2025, parks and reserves recorded about **3.95 million visits against 1.11 million** at museums and historical sites, **33% and 12% above 2019** respectively.
- Museum visits are concentrated: the top six sites hold 91.18% of visits, and 11 of 23 comparable sites are above 2019 levels. Narok grew most (+1,640% since 2015) while Hyrax Hill is 94.12% below 2019.
- Kenyan citizens make up **64.77%** of park visitors. Non-resident foreigners recovered strongest (+43.85% against 2019) while resident foreigners are still 10.07% below 2019.

### 4. Conference tourism: more events, lower international participation

- Local conferences rose from 3,199 to **12,671** (2015 to 2025) and international from 218 to 998.
- International delegates are still **46.25% below 2019**, even though conference numbers have passed 2019 levels.
- Local occupancy rose to 10.8%, but international occupancy fell from 2.0% to 1.1%. **Capacity utilisation is 11.9%**, below the 2019 peak of 12.6%.

---

# 4. How would a business or a community benefit from your work?
> Be specific. Think money saved, processes improved, better decisions made.
> That’s your **real value**.

- **Hotels and investors:** capacity grew 17.11% while demand grew 12.61%. New supply is outpacing demand, so expansion decisions should weigh occupancy (27.8%) and not only visitor growth. Coastal Beach has by far the most activity, while zones such as Coastal Hinterland are growing fast from a small base.
- **Attraction managers and tour operators:** wildlife visits are about 3.6 times cultural visits, and museum visits are concentrated in six sites. Under-visited and declining sites (such as Hyrax Hill) are candidates for marketing support, and growing ones (such as Narok and Malindi) show where promotion is paying off.
- **Conference venues and organisers:** with utilisation at about 12%, there is large unused capacity. Local events carry the market; international delegates, who stay longer (4.19 delegate-days against 2.01 for locals in 2025) and are still 46% below 2019, are the clearest growth opportunity.
- **Planners and policymakers:** slowing arrivals growth, reliance on JKIA and concentration in a few zones and attractions point to where diversification and marketing effort are most needed.

---

# 5. Data notes and limitations

- 2025 figures are provisional (KNBS).
- Attraction figures are **visits, not unique tourists**; a visitor may be counted at several sites.
- Table 12.1 (arrivals) and Table 12.2 (purpose of visit) differ by **9,231 visitors in 2023**, and the Table 12.4 regional subtotals differ from the reported total by about 43 visitors (source rounding).
- Missing figures in the source (for example some student figures for 2019 and 2020, and five museum sites with no 2015 figure) are left blank, not set to zero.
- The "All Other Countries" group in Table 12.4 jumps in 2022 and 2024 compared with other years, which may reflect reclassification in the source.
- Capacity utilisation is reported once per year, not separately for local and international conferences.
