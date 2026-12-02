# 1. What is the problem you are solving?
> Businesses or your audience care about problems. Make the problem clear and relatable.

Kenya's tourism industry comprises several interconnected segments, including *international travel*, *accommodation*, *wildlife tourism*, *cultural attractions* and *conference tourism*.

Headline growth can hide what is happening inside these segments. International arrivals grew by **15.07% in 2024 and 6.22% in 2025**, yet hotel occupancy slipped from **28.9% to 27.8%** in 2025 and conference capacity utilisation stood at only **11.9%**. Demand, capacity, attraction attendance and conference activity do not move together, and stakeholders who look only at total arrivals miss where growth is real, where capacity is going unused and where recovery is incomplete.

**Problem statement:**

Kenya's visitors are back after COVID. But a headline saying "tourism is back" doesn't tell us if every step of a visitor's trip (arriving, staying, visiting, meeting) has recovered too.

**Audience:**

Tourism stakeholders, policymakers, tourism businesses, conference organisers and investors.

**Core question:**

Following the visitor's trip, which parts of Kenya's tourism have truly bounced back? Four questions, one per step:

1. **Arrive:** How many came?
2. **Stay:** How full are the hotels?
3. **Visit:** Where do they go?
4. **Meet:** Are venues being used?

---

# 2. What tools did you use?
> Python? GeoPandas? Google BigQuery?
> Tell your audience how you got the answer. Tools show your capability.
> Dive deep into this in your technical article.

- **Python and Pandas (Jupyter Notebook):** extraction of nine KNBS tables from the Excel workbook, cleaning, reshaping and analysis. The notebook runs from top to bottom after a kernel restart.
- **Data validation:** every extracted table is checked against the totals KNBS reports (for example monthly arrivals against annual totals, and park and museum sums against the TOTAL rows), within rounding tolerance, so errors stop the notebook instead of passing silently.
- **Tableau Public:** interactive charts and dashboards built from thirteen cleaned CSV files exported to `data/processed`.
- **Google BigQuery (SQL):** nine cleaned tables loaded into a `kenya_tourism` dataset; seven queries in `sql/` reproduce a key finding for each segment (purpose shares, JKIA share, accommodation growth using `LAG`, wildlife vs cultural visits, conference delegate recovery) and use a `JOIN` on `Year` to compare all four segments side by side. Each result matches the pandas analysis.
- **Data source:** Kenya National Bureau of Statistics (KNBS), Economic Survey 2026, Chapter 12: Tourism Sector (Tables 12.1, 12.2, 12.4, 12.7, 12.8, 12.11, 12.12, 12.12 (2) and 12.13).
- **Streamlit (deployment):** a slide-style web app, one slide per step of the trip, that queries BigQuery live and shows the Tableau and notebook charts with their findings: [View the app](https://kenya-tourism-2025.streamlit.app/)

---

# 3. What insights did you discover?
> Don’t just say “dashboard done.”
> Share the “aha!” moments. They matter more than the visuals.

**The main finding:** Kenya's tourism volumes have recovered and are growing, but growth is slowing and capacity is not being fully used. Activity is also concentrated in a few places.

1. **Tourism demand: growth continues, but is slowing**

Arrivals rose to 2.55 million (2025), but growth halved from 15.07% in 2024 to 6.22% in 2025.

JKIA handled 67.43% of arrivals, but MIA grew fastest (+49.87% since 2023).

Holiday travel drives demand (47.80%), while transit fell by 18.49%.

2. **Accommodation: capacity grew faster than demand**

Occupied bed-nights nearly doubled between 2015 and 2025, from 5.88 million to 11.56 million.

However, available bed-nights grew 17.11% while occupied grew only 12.61%. As a result, occupancy fell to 27.8% (below the 2019 peak of 33.8%).

Coastal Beach accounts for 42.74% of all occupied bed-nights.

3. **Attractions: wildlife is pulling ahead of cultural sites**

Parks and reserves recorded 3.95 million visits versus 1.11 million at museums and historical sites. This is a 3.6x gap.

Wildlife visits are 33% above 2019 levels, while cultural sites are only 12% above 2019 and fell 3.66% in 2025.

4. **Conference tourism: massive growth, but international lag remains**

Local conferences surged to 12,671, and international conferences more than quadrupled from 218 (2019) to 998 (2025).

However, international delegates are still 46.25% below 2019 levels, and overall capacity utilisation sits at only 11.9%.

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
