# Kenya Tourism 2015–2025: Growing, But Unevenly

An analysis of Kenya's tourism sector using the **Kenya National Bureau of Statistics (KNBS) Economic Survey 2026, Chapter 12**.

- **Live app (presentation):** https://kenya-tourism-2025.streamlit.app
- **Tableau dashboard and story:** https://public.tableau.com:9443/views/kenya_tourism_analysis/KenyaTourismStory?:language=en-US&publish=yes&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link

---

## The Problem

Kenya welcomed **2.55 million** international visitors in 2025. But tourism is more than one number. It is made up of **international travel, hotels, wildlife and cultural attractions, and conferences**, and these segments are growing at different speeds.

Looking only at total arrivals hides where growth is real and where it's falling short. This project looks at each segment on its own, and side by side.

**Core question:** How are the different segments of Kenya's tourism industry performing, and what do recent trends reveal about their growth, opportunities and areas needing attention?

## Objectives

1. **Track** how international arrivals have changed from 2015 to 2025.
2. **Check** whether hotels are keeping up with visitors, or getting ahead of them.
3. **Compare** how wildlife and cultural attractions are doing.
4. **Measure** how conference tourism has recovered since the pandemic.
5. **Build** an interactive dashboard and app that turn the findings into clear takeaways for decision-makers.

## Who This Is For

- **Policymakers and planners:** where to focus marketing and investment
- **Hotels and investors:** whether new capacity is justified
- **Attraction managers and tour operators:** which sites are thriving and which are being skipped
- **Conference organisers and venues:** where the biggest growth opportunity is

---

## Key Findings

1. **Demand is growing, but slowing.** Arrivals reached 2.55 million in 2025, but growth halved from 15% (2024) to 6% (2025).
2. **Hotels are building ahead of demand.** In 2025, available bed-nights grew 17% while occupied bed-nights grew 13%, so occupancy fell to 27.8%, below the 2019 peak of 33.8%.
3. **Wildlife is pulling ahead of culture.** Parks and reserves recorded about 3.6 times more visits than museums and historical sites, and the gap has widened since 2019.
4. **Conferences are recovering unevenly.** There were nearly three times as many conferences as in 2019, but international delegates are still 46% below 2019, and venues used only 11.9% of their capacity.

**Main finding:** Kenya's tourism volumes have recovered and are growing, but growth is slowing, capacity is not being fully used, and activity is concentrated in a few places.

---

## Tools

| Tool | What I used it for |
|---|---|
| **Python and pandas** (Jupyter) | Extracting nine tables from the KNBS Excel file, cleaning, validating against KNBS totals, and analysis |
| **Google BigQuery (SQL)** | Storing the cleaned tables and confirming key findings with seven queries, including `LAG` and a `JOIN` |
| **Tableau Public** | Overview dashboard with KPIs, and a story walking through each finding |
| **Streamlit** | A slide-style web app that reads live from BigQuery |

## Process

1. **Extract:** pulled nine tables out of the KNBS Excel workbook with pandas.
2. **Check:** validated every table against the totals KNBS reports. The notebook stops with an error if anything doesn't add up.
3. **Analyse:** calculated growth, shares and recovery against 2019.
4. **Query:** loaded the cleaned tables into BigQuery and reproduced the key findings in SQL.
5. **Visualise:** built the Tableau dashboard and story, and the Streamlit app.

---

## Repository Structure

```
Final-Capstone-Project/
├── kenya_tourism_analysis.ipynb   # Main analysis notebook (extraction, cleaning, validation, analysis)
├── kenya_tourism_analysis.twbx    # Tableau workbook (dashboard and story)
├── app.py                         # Streamlit presentation app (reads from BigQuery)
├── requirements.txt               # Python packages for the app
├── project-template.md            # Project write-up
├── sql/                           # Seven BigQuery SQL queries
├── *.png                          # Chart images exported from the notebook
└── data/                          # Not in the repo (see below)
    ├── raw/                       # KNBS Chapter 12 Excel file
    └── processed/                 # 13 cleaned CSVs exported by the notebook
```

## Data

- **Source:** Kenya National Bureau of Statistics (KNBS), *Economic Survey 2026*, Chapter 12: Tourism Sector. Tables 12.1, 12.2, 12.4, 12.7, 12.8, 12.11, 12.12, 12.12 (2) and 12.13.
- The `data/` folder is not included in this repository. The cleaned tables are stored in Google BigQuery (dataset `kenya_tourism`), and the notebook recreates the CSVs from the KNBS Excel file.

## Running It Yourself

**The notebook**
1. Download the KNBS Chapter 12 Excel file and save it as `data/raw/Chapter-12-Tourism-Sector.xlsx`.
2. Install `pandas`, `openpyxl` and `matplotlib`.
3. Open `kenya_tourism_analysis.ipynb` and run all cells. The cleaned CSVs are written to `data/processed/`.

**The Streamlit app**
1. Install the requirements: `pip install -r requirements.txt`
2. Add a Google Cloud service account key to `.streamlit/secrets.toml` under `[gcp_service_account]`. This file is listed in `.gitignore` and must never be committed.
3. Run: `streamlit run app.py`

## Limitations

- 2025 figures are **provisional** and may be revised by KNBS.
- Attraction figures are **visits, not unique visitors**; one person can be counted at several sites.
- Tables 12.1 and 12.2 differ by **9,231 visitors** in 2023 because of rounding in the source.
- Missing source figures were **left blank, not set to zero**.
- The data shows **what** changed, not **why**.

---

**Author:** James Mutunga, Zindua School Data Science Bootcamp, 2026
