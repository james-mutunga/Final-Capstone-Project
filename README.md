# From Arrival to Safari: How Kenya's Tourism Really Recovered

An analysis of Kenya's tourism sector using the **Kenya National Bureau of Statistics (KNBS) Economic Survey 2026, Chapter 12**.

- **Live app (presentation):** https://kenya-tourism-2025.streamlit.app
- **Tableau dashboard and story:** https://public.tableau.com/app/profile/james.mutunga/viz/kenya_tourism_analysis/KenyaTourismStory

---

## The Problem

Kenya's visitors are back after COVID: KNBS reports **2.55 million** international visitors in 2025. But a headline saying "tourism is back" doesn't tell us if every step of a visitor's trip has recovered too.

This project follows the visitor's trip in four steps, each with one question:

| Step | Question | KNBS data |
|---|---|---|
| **1. Arrive** | How many came? | International arrivals |
| **2. Stay** | How full are the hotels? | Hotel bed-nights and occupancy |
| **3. Visit** | Where do they go? | Parks, reserves and museums |
| **4. Meet** | Are venues being used? | Conferences and delegates |

## Goal

Answer each of the four questions with KNBS data, and turn the answers into a dashboard and app that decision-makers can use.

## Who This Is For

- **Ministry of Tourism and Kenya Tourism Board:** whether visitor growth is holding up, and where marketing should go
- **Hotel owners and developers:** whether there are enough guests to fill new rooms before building more
- **Kenya Wildlife Service and National Museums of Kenya:** which sites draw visitors, and which are being skipped
- **Conference venues (like KICC) and event organisers:** whether international delegates are coming back

---

## Key Findings

1. **Arrive: more visitors, but growth is slowing.** Arrivals reached 2.55 million in 2025, but growth halved from 15% (2024) to 6% (2025).
2. **Stay: hotels are adding rooms faster than guests fill them.** In 2025, available bed-nights grew 17% while occupied bed-nights grew 13%, so occupancy fell to 27.8%, below the 2019 peak of 33.8%.
3. **Visit: most visitors go to parks, not museums.** Parks and reserves recorded about 3.6 times more visits than museums and historical sites, and the gap has widened since 2019.
4. **Meet: more conferences, but fewer international delegates.** There were nearly three times as many conferences as in 2019, but international delegates are still 46% below 2019, and venues used only 11.9% of their capacity.

**Main finding:** Kenya's visitors are back, but not every step of their trip has recovered the same way. Growth is slowing, hotels and conference venues have more space than they can fill, and visitors are concentrated in a few places.

---

## Tools

| Tool | What I used it for |
|---|---|
| **Python and pandas** (Jupyter) | Extracting nine tables from the KNBS Excel file, cleaning, validating against KNBS totals, and analysis |
| **Google BigQuery (SQL)** | Storing the cleaned tables and confirming key findings with seven queries, including `LAG` and a `JOIN` |
| **Tableau Public** | Overview dashboard with KPIs, and a story walking through each finding |
| **Streamlit** | A slide-style web app (one slide per step of the trip) that reads live from BigQuery and shows the Tableau and notebook charts |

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
├── charts/                        # Chart images used in the app (Tableau screenshots and notebook charts)
├── .streamlit/config.toml         # App theme (dark, green highlight)
├── requirements.txt               # Python packages for the app
├── project-template.md            # Project write-up
├── sql/                           # Seven BigQuery SQL queries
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
