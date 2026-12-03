import os

import altair as alt
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from google.cloud import bigquery
from google.oauth2 import service_account

st.set_page_config(page_title="Kenya Tourism 2015–2025", layout="wide")

# Paste your Tableau Public link between the quotes to embed it on the LIVE DASHBOARD tab
TABLEAU_URL = "https://public.tableau.com/app/profile/james.mutunga/viz/kenya_tourism_analysis/KenyaTourismStory"
# The address Tableau allows to be shown inside another page (the "views" link, not the profile page)
TABLEAU_EMBED_URL = "https://public.tableau.com/views/kenya_tourism_analysis/KenyaTourismStory?:showVizHome=no&:embed=true"

DATASET = "organic-depth-515108-s8.kenya_tourism"

# All chart images (Tableau screenshots and notebook charts) live in this folder
CHARTS = "charts"

# Colours (the same ones used in the Tableau dashboard)
BLUE, GREY, GREEN, RED, TEAL = "#4e79a7", "#bab0ac", "#59a14f", "#e15759", "#76b7b2"
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


# =====================================================================
# CONNECTION: log in to BigQuery with the key in .streamlit/secrets.toml
# =====================================================================
credentials = service_account.Credentials.from_service_account_info(
    st.secrets["gcp_service_account"]
)
client = bigquery.Client(credentials=credentials, project=credentials.project_id)


@st.cache_data(ttl=3600)
def run_query(sql):
    """Run a SQL query on BigQuery and return a pandas DataFrame (cached for 1 hour)."""
    return client.query(sql).to_dataframe()


# =====================================================================
# HELPERS: small functions reused on several slides
# =====================================================================
def card(column, title, text):
    """A bordered box with a bold title and a short explanation."""
    with column:
        with st.container(border=True):
            st.markdown(f"**{title}**")
            st.markdown(text)


def ranked_bar(df, label_column, value_column, value_title, colour):
    """Horizontal bar chart, sorted from largest to smallest."""
    chart = alt.Chart(df).mark_bar(color=colour).encode(
        x=alt.X(f"{value_column}:Q", title=value_title),
        y=alt.Y(f"{label_column}:N", sort="-x", title=None),
        tooltip=[label_column, alt.Tooltip(value_column, format=",")],
    )
    st.altair_chart(chart, use_container_width=True)


# =====================================================================
# DATA: every chart and KPI comes from these BigQuery queries
# =====================================================================

# --- Demand ---
arrivals_by_year = run_query(f"""
    SELECT '2023' AS Year, SUM(Total_2023) AS Arrivals FROM `{DATASET}.tourism_demand`
    UNION ALL
    SELECT '2024', SUM(Total_2024) FROM `{DATASET}.tourism_demand`
    UNION ALL
    SELECT '2025', SUM(Total_2025) FROM `{DATASET}.tourism_demand`
""").sort_values("Year")

monthly = run_query(f"""
    SELECT Month, Total_2024 AS `2024`, Total_2025 AS `2025`
    FROM `{DATASET}.tourism_demand`
""")
# Reshape from wide (one column per year) to long (one row per month and year) for the chart
monthly_long = monthly.melt(id_vars="Month", var_name="Year", value_name="Arrivals")

entry_points = run_query(f"""
    SELECT
      CAST(ROUND(SUM(JKIA_2025)          / SUM(Total_2025) * 100) AS INT64) AS JKIA,
      CAST(ROUND(SUM(MIA_2025)           / SUM(Total_2025) * 100) AS INT64) AS MIA,
      CAST(ROUND(SUM(Other_Borders_2025) / SUM(Total_2025) * 100) AS INT64) AS Other_Borders
    FROM `{DATASET}.tourism_demand`
""")

purpose = run_query(f"""
    SELECT CAST(Year AS STRING) AS Year, Holiday, Business, Transit, Other
    FROM `{DATASET}.purpose_of_visit`
    ORDER BY Year
""")

# --- Accommodation ---
accommodation = run_query(f"""
    SELECT
      CAST(Year AS STRING) AS Year,
      Occupied_Bed_Nights * 1000 AS Occupied,
      (Available_Bed_Nights - Occupied_Bed_Nights) * 1000 AS Unoccupied,
      Occupancy_Rate
    FROM `{DATASET}.accommodation_performance`
    ORDER BY Year
""")

zones = run_query(f"""
    SELECT Tourism_Zone, Occupied_Bed_Nights
    FROM `{DATASET}.zone_demand`
""")

# --- Attractions ---
attraction_trend = run_query(f"""
    SELECT
      CAST(Year AS STRING) AS Year,
      `Wildlife Attractions` * 1000                AS Wildlife,
      `Cultural and Historical Attractions` * 1000 AS Cultural
    FROM `{DATASET}.attraction_comparison`
    ORDER BY Year
""")

top_parks = run_query(f"""
    SELECT Park_Reserve, Year_2025 * 1000 AS Visits_2025
    FROM `{DATASET}.parks_and_reserves`
    WHERE Park_Reserve != 'Others'
    ORDER BY Visits_2025 DESC
    LIMIT 8
""")

top_museums = run_query(f"""
    SELECT Museum_Site, Year_2025 * 1000 AS Visits_2025
    FROM `{DATASET}.museum_visitors`
    WHERE Year_2025 IS NOT NULL
    ORDER BY Visits_2025 DESC
    LIMIT 6
""")

# --- Conferences ---
conferences = run_query(f"""
    SELECT CAST(Year AS STRING) AS Year, Category, Conferences
    FROM `{DATASET}.conference_tourism`
    ORDER BY Year, Category
""")

international_delegates = run_query(f"""
    SELECT CAST(Year AS STRING) AS Year, Delegates
    FROM `{DATASET}.conference_tourism`
    WHERE Category = 'International'
    ORDER BY Year
""")

capacity_trend = run_query(f"""
    SELECT CAST(Year AS STRING) AS Year, SUM(Capacity_Utilization) AS Capacity_Used
    FROM `{DATASET}.conference_tourism`
    GROUP BY Year
    HAVING SUM(Capacity_Utilization) IS NOT NULL
    ORDER BY Year
""")

# --- All four segments together (JOIN on Year, the same as sql/07) ---
segments_by_year = run_query(f"""
    WITH conference_totals AS (
      SELECT Year, SUM(Conferences) AS Conferences, SUM(Delegates) AS Delegates
      FROM `{DATASET}.conference_tourism`
      GROUP BY Year
    )
    SELECT
      CAST(p.Year AS STRING) AS Year,
      p.Holiday + p.Business + p.Transit + p.Other AS Arrivals,
      a.Occupancy_Rate                             AS Occupancy_Pct,
      c.`Wildlife Attractions`                     AS Wildlife_Visits_000,
      c.`Cultural and Historical Attractions`      AS Cultural_Visits_000,
      conf.Conferences,
      conf.Delegates
    FROM `{DATASET}.purpose_of_visit` AS p
    JOIN `{DATASET}.accommodation_performance` AS a ON p.Year = a.Year
    JOIN `{DATASET}.attraction_comparison`     AS c ON p.Year = c.Year
    JOIN conference_totals                     AS conf ON p.Year = conf.Year
    ORDER BY p.Year
""")

# --- KPI values (worked out from the data above) ---
arrivals_lookup = arrivals_by_year.set_index("Year")["Arrivals"]
total_2025 = arrivals_lookup["2025"]
arrivals_growth = (arrivals_lookup["2025"] - arrivals_lookup["2024"]) / arrivals_lookup["2024"] * 100

occupancy = accommodation.set_index("Year")["Occupancy_Rate"]
occupancy_change = occupancy["2025"] - occupancy["2024"]

attractions_2025 = attraction_trend.set_index("Year").loc["2025"]
visit_ratio = attractions_2025["Wildlife"] / attractions_2025["Cultural"]

capacity_2025 = run_query(f"""
    SELECT SUM(Capacity_Utilization) AS capacity
    FROM `{DATASET}.conference_tourism`
    WHERE Year = 2025
""").loc[0, "capacity"]


# =====================================================================
# HEADER: stays at the top of every slide
# =====================================================================
st.title("From Arrival to Safari: How Kenya's Tourism Really Recovered")
st.markdown("Following the visitor's trip to see which parts of Kenya's tourism have truly bounced back.")

# =====================================================================
# NAVIGATION: click a slide to open it; the current one lights up
# =====================================================================
SLIDES = ["INTRODUCTION", "PROCESS & DATA", "1. ARRIVE", "2. STAY", "3. VISIT", "4. MEET", "LIVE DASHBOARD"]
QUESTIONS = {
    "1. ARRIVE": "How many came?",
    "2. STAY": "How full are the hotels?",
    "3. VISIT": "Where do they go?",
    "4. MEET": "Are venues being used?",
}

# Remember which slide is open (starts on the Introduction)
if "slide" not in st.session_state:
    st.session_state.slide = SLIDES[0]


def go_to(name):
    """Open the slide with this name."""
    st.session_state.slide = name


def go_next():
    """Open the next slide in the story."""
    position = SLIDES.index(st.session_state.slide)
    st.session_state.slide = SLIDES[min(position + 1, len(SLIDES) - 1)]


nav_columns = st.columns([1, 1, 1.2, 1.2, 1.2, 1.2, 1])
for column, name in zip(nav_columns, SLIDES):
    with column:
        is_open = st.session_state.slide == name
        st.button(name, key=f"nav_{name}", on_click=go_to, args=(name,),
                  type="primary" if is_open else "secondary", use_container_width=True)
        if name in QUESTIONS:
            st.caption(QUESTIONS[name])

current = st.session_state.slide
st.divider()


# =====================================================================
# SLIDES: only the open slide is shown
# =====================================================================



# ---------------------------------------------------------------------
# 1. INTRODUCTION
# ---------------------------------------------------------------------
if current == "INTRODUCTION":
    st.info(
        "**Problem statement:** Kenya's visitors are back after COVID. But a headline saying "
        "*'tourism is back'* doesn't tell us if every step of their trip "
        "(arriving, staying, visiting, meeting) has recovered too."
    )
    st.markdown(
        "**Tourism** is one of Kenya's biggest industries. People come for **the beaches, the safaris** "
        "**and the museums**, and more and more of them come for **conferences**."
    )
    st.markdown(
        "According to the **Kenya National Bureau of Statistics (KNBS)**, Kenya welcomed "
        "**2.55 million** international visitors in 2025. On paper, that's great news. "
        "But does it hold for every step of the trip? The four questions at the top of this "
        "page are what I set out to answer."
    )

    st.subheader("My Goal")
    st.markdown(
        "Answer the four questions at the top of this page (how many came, how full the hotels are, "
        "where visitors go, and whether venues are being used) with KNBS data, and turn the answers "
        "into a dashboard and app that decision-makers can use."
    )

    st.subheader("Who is this for?")
    st.markdown("""
- **The Ministry of Tourism and the Kenya Tourism Board** can see whether visitor growth is holding up, so they can look beyond the record total and market Kenya beyond Nairobi and the coast.
- **Hotel owners and developers** can see whether there are enough guests to fill new rooms, so they can check occupancy, not just visitor numbers, before building more.
- **The Kenya Wildlife Service and the National Museums of Kenya** can see which sites draw visitors and which are skipped, so they can use the parks' pull to bring visitors to museums too.
- **Conference venues like KICC, and event organisers,** can see whether international delegates are coming back, so they can focus on winning international conferences, whose delegates stay about twice as long.
""")


# ---------------------------------------------------------------------
# 2. PROCESS & DATA
# ---------------------------------------------------------------------
if current == "PROCESS & DATA":
    st.header("How I Built This Project")
    st.markdown(
        "All the data comes from the **Kenya National Bureau of Statistics (KNBS), "
        "Economic Survey 2026**. It covers 2015 to 2025."
    )
    st.markdown("To answer the four questions, I followed **four steps**:")

    s1, s2, s3, s4 = st.columns(4)
    card(s1, "01 · Extract", "I pulled **nine tables** out of the KNBS Excel file using Python.")
    card(s2, "02 · Check", "I checked every table against KNBS's own totals, so the numbers are right.")
    card(s3, "03 · Query", "I loaded the clean tables into **BigQuery** and confirmed my findings with SQL.")
    card(s4, "04 · Visualise", "I built a **Tableau** dashboard and story, and this **Streamlit** app.")

    st.subheader("The Data")
    st.markdown("**The tables I used**")
    data_sources = pd.DataFrame({
        "Step": ["Arrive (tourism demand)", "Stay (accommodation)", "Visit (attractions)", "Meet (conferences)"],
        "KNBS tables": ["12.1, 12.2, 12.4", "12.7, 12.8", "12.11, 12.12 (2), 12.13", "12.12"],
        "What it covers": [
            "Arrivals, reasons for visiting, home countries",
            "Hotel bed-nights and occupancy",
            "Visits to parks, reserves and museums",
            "Conferences and delegates",
        ],
    })
    st.dataframe(data_sources, hide_index=True, use_container_width=True)

    st.subheader("All Four Steps in One Table (joined in SQL)")
    st.markdown(
        "I loaded the cleaned tables into **Google BigQuery**. Each table covers only one step, "
        "so I **joined** them on **Year** in SQL to see all four side by side. "
        "This table loads live from BigQuery."
    )
    # Highlight the COVID years: 2019 and 2021 in orange, the crash year 2020 in red
    def highlight_covid_years(row):
        if row["Year"] == "2020":
            colour = "background-color: #e1575933"
        elif row["Year"] in ("2019", "2021"):
            colour = "background-color: #f28e2b33"
        else:
            colour = ""
        return [colour] * len(row)

    st.dataframe(segments_by_year.style.apply(highlight_covid_years, axis=1),
                 hide_index=True, use_container_width=True)

    st.subheader("Findings From the Joined Data")
    st.markdown("In **2020**, all four steps crashed at the same time because of COVID:")
    st.markdown("""
- **Arrive:** visitors fell from about **2 million** (2019) to under **600,000**.
- **Stay:** hotel occupancy nearly halved, from **34%** to **18%**.
- **Visit:** park visits fell from about **3 million** to about **1 million**.
- **Meet:** conferences fell from about **5,000** to about **1,200**.
""")
    st.markdown("Every step after this is measured by how far it has come back since then.")

    st.caption(
        "Limitations: 2025 figures are provisional. Attraction figures count visits, not unique "
        "visitors. The data shows what changed, not why."
    )


# ---------------------------------------------------------------------
# 3. TOURISM DEMAND
# ---------------------------------------------------------------------
if current == "1. ARRIVE":
    st.header("International Arrivals")
    st.caption("All figures: KNBS Economic Survey 2026, Tables 12.1 and 12.2. 2025 figures are provisional.")

    # Each finding first, then the chart it comes from, one below the other.
    # The charts sit in the middle column so they aren't too big.
    _, middle, _ = st.columns([1, 3, 1])

    with middle:
        # 1. How many came
        card(middle, "1. 📈 Arrivals keep rising",
             "**2.55 million** visitors in 2025, up from **2.1 million** (2023) and **2.4 million** (2024).")
        st.image(f"{CHARTS}/arrive_demand_trend.png", use_container_width=True)
        st.divider()

        # 2. How fast it's growing
        card(middle, "2. 🐢 But growth has halved",
             "Arrivals grew **15%** in 2024, but only **6%** in 2025.")
        st.image(f"{CHARTS}/tourism_demand_growth.png", use_container_width=True)
        st.divider()

        # 3. Why they come
        card(middle, "3. 🏖️ Most people come on holiday",
             "Holiday travel makes up **48%** of arrivals. Business travel grew fastest "
             "since 2023 (**+30%**), while transit **fell 18%**.")
        if os.path.exists(f"{CHARTS}/arrive_purpose.png"):
            st.image(f"{CHARTS}/arrive_purpose.png", use_container_width=True)
        else:
            # Until the Tableau screenshot is saved, show the same data from BigQuery
            st.line_chart(purpose, x="Year", y=["Holiday", "Business", "Transit", "Other"],
                          color=[RED, BLUE, GREEN, TEAL], y_label="Visitors", height=260)


# ---------------------------------------------------------------------
# 4. ACCOMMODATION
# ---------------------------------------------------------------------
if current == "2. STAY":
    st.header("Hotels and Accommodation")
    st.caption("All figures: KNBS Economic Survey 2026, Tables 12.7 and 12.8. 2025 figures are provisional.")

    # Each finding first, then the chart it comes from, one below the other.
    _, middle, _ = st.columns([1, 3, 1])

    with middle:
        # 1. Hotels are busier, but not fuller
        card(middle, "1. 🛏️ Busier hotels, but not fuller ones",
             "Occupied bed-nights nearly **doubled**, from almost **6 million** (2015) to about **11.5 million** (2025). "
             "But occupancy was only **28%** in 2025, still below the 2019 peak of **34%**.")
        st.image(f"{CHARTS}/stay_supply.png", use_container_width=True)
        st.divider()

        # 2. Why: rooms are growing faster than guests
        card(middle, "2. 📉 Rooms are growing faster than guests",
             "In 2025, available bed-nights grew **17%**, but occupied bed-nights grew only **13%**. "
             "So occupancy slipped from **28.9%** to **27.8%**.")
        st.image(f"{CHARTS}/accommodation_capacity_vs_demand.png", use_container_width=True)
        st.divider()

        # 3. Where guests stay
        card(middle, "3. 🏝️ The coast does the heavy lifting",
             "**Coastal Beach** alone accounts for **43%** of occupied bed-nights, "
             "followed by **Nairobi High Class** hotels.")
        st.image(f"{CHARTS}/stay_zones.png", use_container_width=True)


# ---------------------------------------------------------------------
# 5. ATTRACTIONS
# ---------------------------------------------------------------------
if current == "3. VISIT":
    st.header("Parks and Museums")
    st.caption("All figures: KNBS Economic Survey 2026, Tables 12.11 and 12.13. "
               "Figures count visits, not unique visitors. 2025 figures are provisional.")

    # Each finding first, then the chart it comes from, one below the other.
    _, middle, _ = st.columns([1, 3, 1])

    with middle:
        # 1. Parks have recovered further than museums
        card(middle, "1. 🦁 Parks have bounced back further than museums",
             "Park visits are **33% higher** than in 2019 (about 3 million → almost 4 million). Museum visits "
             "are only **12% higher** (about 1 million → 1.1 million), and they dipped **4%** in 2025.")
        st.image(f"{CHARTS}/visit_wildlife_culture.png", use_container_width=True)
        st.divider()

        # 2. The size of the gap
        card(middle, "2. 📏 Parks get 3.6 times more visits",
             "In 2025, parks and reserves recorded almost **4 million** visits, compared with "
             "about **1.1 million** at museums and historical sites.")
        st.image(f"{CHARTS}/wildlife_vs_cultural_attractions.png", use_container_width=True)
        st.divider()

        # 3. Which parks
        card(middle, "3. 📍 Nairobi leads the parks",
             "**Nairobi National Park** and the **Nairobi Mini Orphanage** were the most visited "
             "wildlife attractions in 2025.")
        st.image(f"{CHARTS}/visit_parks.png", use_container_width=True)
        st.divider()

        # 4. Which museums
        card(middle, "4. 🏛️ One museum leads the cultural sites",
             "The **Nairobi National Museum** is the most visited cultural site, far ahead of the rest.")
        st.image(f"{CHARTS}/visit_museums.png", use_container_width=True)


# ---------------------------------------------------------------------
# 6. CONFERENCE TOURISM
# ---------------------------------------------------------------------
if current == "4. MEET":
    st.header("Conferences and Events")
    st.caption("All figures: KNBS Economic Survey 2026, Table 12.12. 2025 figures are provisional.")

    # Each finding first, then the chart it comes from, one below the other.
    _, middle, _ = st.columns([1, 3, 1])

    with middle:
        # 1. More events than ever
        card(middle, "1. 🏢 More conferences than ever",
             "Kenya hosted almost **14,000** conferences in 2025, nearly **three times** as many as in 2019. "
             "Local conferences rose from about **4,700** to about **12,700**, and international ones from about **200** to about **1,000**.")
        st.image(f"{CHARTS}/meet_events.png", use_container_width=True)
        st.divider()

        # 2. But fewer international delegates
        card(middle, "2. 🌍 But international delegates are missing",
             "The bars show conferences again, but the **red line at the top** tells the real story: "
             "about **39,000** international delegates in 2025, down from about **72,000** in 2019. "
             "That's still **46% below** pre-COVID levels.")
        st.image(f"{CHARTS}/conference_tourism_recovery.png", use_container_width=True)
        st.divider()

        # 3. Venues sit mostly empty
        card(middle, "3. 🪑 Most conference space sits empty",
             "Venues used only **12%** of their capacity in 2025. Even at its best, in 2019, it was **13%**.")
        st.image(f"{CHARTS}/meet_capacity.png", use_container_width=True)


# ---------------------------------------------------------------------
# 7. LIVE DASHBOARD
# ---------------------------------------------------------------------
if current == "LIVE DASHBOARD":
    # 1. How to use the dashboard
    st.header("The Interactive Dashboard")
    st.subheader("How to Use It")
    st.markdown("""
1. **Follow the story:** use the arrows at the top to walk through each finding.
2. **Hover over any chart:** you'll see the exact figure for each year.
3. **Explore the sites:** on the parks and museums pages, use the slider to show more or fewer sites, and switch **Ranking Order** between **Top** and **Bottom**.
""")

    # 2. The dashboard itself
    components.iframe(TABLEAU_EMBED_URL, height=850, scrolling=True)
    st.link_button("Open in Tableau Public", TABLEAU_URL)

    # 3. Conclusion: what does this tell us?
    st.divider()
    st.header("So, What Does This Tell Us?")
    st.markdown("### Kenya's visitors are back. But not every step of their trip has recovered the same way.")

    c1, c2 = st.columns(2)
    card(c1, "1. ARRIVE: More visitors are coming, but the increase is getting smaller",
         "**2.55 million** visitors in 2025, but growth fell from **15%** to **6%**.")
    card(c2, "2. STAY: Hotels are adding rooms faster than guests are filling them",
         "Rooms grew faster than guests, so occupancy slipped to **28%**, below 2019's **34%**.")
    c3, c4 = st.columns(2)
    card(c3, "3. VISIT: Most visitors go to the parks, not the museums",
         "Parks get **3.6 times** more visits than museums, and the gap is growing.")
    card(c4, "4. MEET: There are more conferences, but fewer international delegates",
         "Conferences nearly **tripled**, but international delegates are still **46%** down, "
         "and venues use only **12%** of their space.")

    st.caption("Source: KNBS Economic Survey 2026, Chapter 12. 2025 figures are provisional.")


# =====================================================================
# NEXT: move on to the next slide in the story
# =====================================================================
st.divider()
if current != SLIDES[-1]:
    st.button("Next →", on_click=go_next, type="primary")
