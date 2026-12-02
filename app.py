import altair as alt
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components
from google.cloud import bigquery
from google.oauth2 import service_account

st.set_page_config(page_title="Kenya Tourism 2015–2025", layout="wide")

# Paste your Tableau Public link between the quotes to embed it on the LIVE DASHBOARD tab
TABLEAU_URL = "https://public.tableau.com:9443/views/kenya_tourism_analysis/KenyaTourismStory?:language=en-US&publish=yes&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link"

DATASET = "organic-depth-515108-s8.kenya_tourism"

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
st.title("KENYA TOURISM: GROWING, BUT UNEVENLY")
st.markdown("What ten years of government data says about where Kenya's tourism is really growing, and where it isn't.")

kpi1, kpi2, kpi3, kpi4 = st.columns(4)
kpi1.metric("International Arrivals 2025", f"{total_2025 / 1_000_000:.2f}M",
            f"{arrivals_growth:+.1f}% vs 2024")
kpi2.metric("Hotel Occupancy 2025", f"{occupancy['2025']:.1f}%",
            f"{occupancy_change:+.1f} pp vs 2024")
kpi3.metric("Wildlife vs Cultural Visits", f"{visit_ratio:.1f}×")
kpi4.metric("Conference Capacity Used", f"{capacity_2025:.1f}%")


# =====================================================================
# SLIDES: one tab per slide
# =====================================================================
slides = st.tabs([
    "INTRODUCTION",
    "PROCESS & DATA",
    "TOURISM DEMAND",
    "ACCOMMODATION",
    "ATTRACTIONS",
    "CONFERENCE TOURISM",
    "LIVE DASHBOARD",
])


# ---------------------------------------------------------------------
# 1. INTRODUCTION
# ---------------------------------------------------------------------
with slides[0]:
    st.header("What 2.55 Million Visitors Doesn't Tell You")
    st.info(
        "**Problem statement:** Kenya's tourism segments are growing at different speeds. "
        "Looking only at total arrivals hides where growth is real and where it's falling short. "
        "This project looks at each segment on its own, and side by side."
    )
    st.markdown(
        "**Tourism** is one of Kenya's biggest industries. People come for **the beaches, the safaris** "
        "**and the museums**, and more and more of them come for **conferences**."
    )
    st.markdown(
        "In 2025, Kenya welcomed **2.55 million** international visitors. On paper, that's great "
        "news. But look a little closer and the picture changes: **hotels are filling up more slowly**, "
        "**cultural sites are falling behind**, and **most conference space sits empty**."
    )

    st.subheader("My Objectives")
    st.markdown("""
1. **Track** how international arrivals have changed from 2015 to 2025.
2. **Check** whether hotels are keeping up with visitors, or getting ahead of them.
3. **Compare** how wildlife and cultural attractions are doing.
4. **Measure** how conference tourism has recovered since the pandemic.
5. **Build** an interactive dashboard and app that turn the findings into clear takeaways for decision-makers.
""")

    st.subheader("The Problem With Headline Numbers")
    st.markdown("When you hear *\"tourism is up\"*, what does that actually tell you?")

    hides, shows = st.columns(2)
    with hides:
        st.markdown("**What a headline number hides**")
        st.markdown("""
❌ Whether growth is speeding up or slowing down.

❌ Whether hotels are actually filling their rooms.

❌ Which attractions visitors really go to.

❌ Whether conferences have truly recovered.
""")
    with shows:
        st.markdown("**What this analysis shows**")
        st.markdown("""
✅ **Growth over time:** arrivals are up, but growth halved in 2025.

✅ **Supply vs demand:** rooms are being added faster than they're filled.

✅ **Where visitors go:** parks vs museums, site by site.

✅ **The full recovery:** more events, but fewer international delegates.
""")

    st.subheader("Who is this for?")
    st.markdown("""
- **For policymakers:** See which segments need support, and where to spread marketing beyond Nairobi and the coast.
- **For hotels and investors:** Check whether new rooms are really needed before you build.
- **For attraction managers and tour operators:** Find out which sites are thriving and which ones visitors are skipping.
- **For conference organisers:** See where the biggest opportunity is: bringing international delegates back.
""")


# ---------------------------------------------------------------------
# 2. PROCESS & DATA
# ---------------------------------------------------------------------
with slides[1]:
    st.header("How I Built This Project")
    st.markdown(
        "All the data comes from the **Kenya National Bureau of Statistics (KNBS), "
        "Economic Survey 2026**. It covers 2015 to 2025."
    )

    s1, s2, s3, s4 = st.columns(4)
    card(s1, "01 · Extract", "I pulled **nine tables** out of the KNBS Excel file using Python.")
    card(s2, "02 · Check", "I checked every table against KNBS's own totals, so the numbers are right.")
    card(s3, "03 · Query", "I loaded the clean tables into **BigQuery** and confirmed my findings with SQL.")
    card(s4, "04 · Visualise", "I built a **Tableau** dashboard and story, and this **Streamlit** app.")

    st.subheader("The Data")
    left, right = st.columns(2)
    with left:
        st.markdown("**Where the numbers come from**")
        data_sources = pd.DataFrame({
            "Segment": ["Tourism demand", "Accommodation", "Attractions", "Conferences"],
            "KNBS tables": ["12.1, 12.2, 12.4", "12.7, 12.8", "12.11, 12.12 (2), 12.13", "12.12"],
            "What it covers": [
                "Arrivals, reasons for visiting, home countries",
                "Hotel bed-nights and occupancy",
                "Visits to parks, reserves and museums",
                "Conferences and delegates",
            ],
        })
        st.dataframe(data_sources, hide_index=True, use_container_width=True)
    with right:
        st.markdown("**All four segments in one table (live from BigQuery)**")
        st.markdown(
            "Each KNBS table covers only one segment. To compare them, I **joined** them on "
            "**Year** in SQL. Now each row shows how every segment did in the same year. "
            "For example, you can see 2020 hit all four at once, and how each one recovered."
        )
        st.dataframe(segments_by_year, hide_index=True, use_container_width=True)

    st.caption(
        "Limitations: 2025 figures are provisional. Attraction figures count visits, not unique "
        "visitors. The data shows what changed, not why."
    )


# ---------------------------------------------------------------------
# 3. TOURISM DEMAND
# ---------------------------------------------------------------------
with slides[2]:
    st.header("Growing, But Slowing Down")
    st.markdown(
        "Kenya's international arrivals have bounced back strongly since the pandemic. "
        "In 2025, **2.55 million** visitors arrived, the highest in the period."
    )
    st.markdown(
        "But growth is losing speed. In 2024, arrivals jumped by **15%**. In 2025, "
        "they rose by just **6%**, less than half the pace. Here's what you need to know:"
    )

    c1, c2, c3 = st.columns(3)
    card(c1, "✈️ JKIA is the main gateway",
         f"**{entry_points.loc[0, 'JKIA']}%** of visitors land at JKIA in Nairobi. But Moi "
         "International Airport in Mombasa is growing fastest, up **50%** since 2023.")
    card(c2, "🏖️ Most people come on holiday",
         "Holiday travel makes up **48%** of arrivals. Business travel grew fastest "
         "since 2023 (**+30%**), while transit **fell 18%**.")
    card(c3, "📅 August is the busiest month",
         "August had the most arrivals in both 2024 and 2025. March 2025 was the only "
         "month with fewer visitors than the year before.")

    st.subheader("The Numbers")
    left, right = st.columns(2)
    with left:
        st.markdown("**Total arrivals, 2023–2025**")
        st.bar_chart(arrivals_by_year, x="Year", y="Arrivals", color=BLUE, height=320)
    with right:
        st.markdown("**Arrivals by month, 2024 vs 2025**")
        monthly_chart = alt.Chart(monthly_long).mark_line(point=True).encode(
            x=alt.X("Month:N", sort=MONTHS, title=None),
            y=alt.Y("Arrivals:Q", title="Arrivals"),
            color=alt.Color("Year:N", scale=alt.Scale(range=[GREY, BLUE])),
            tooltip=["Month", "Year", alt.Tooltip("Arrivals", format=",")],
        ).properties(height=320)
        st.altair_chart(monthly_chart, use_container_width=True)

    st.markdown("**Why people come, 2015–2025**")
    st.line_chart(purpose, x="Year", y=["Holiday", "Business", "Transit", "Other"],
                  color=[RED, BLUE, GREEN, TEAL], y_label="Visitors", height=320)
    st.caption("Source: KNBS Economic Survey 2026, Tables 12.1 and 12.2. 2025 figures are provisional.")


# ---------------------------------------------------------------------
# 4. ACCOMMODATION
# ---------------------------------------------------------------------
with slides[3]:
    st.header("More Rooms Than Guests")
    st.markdown(
        "Hotels are busier than ever. Occupied bed-nights nearly **doubled** in ten years, "
        "from **5.88 million** in 2015 to **11.56 million** in 2025."
    )
    st.markdown(
        "So why did occupancy go *down*? Because new rooms are being added even faster than "
        "guests are arriving. Here's what you need to know:"
    )

    c1, c2, c3 = st.columns(3)
    card(c1, "🛏️ Supply is outpacing demand",
         "In 2025, available bed-nights grew by **17%**, but occupied bed-nights grew by "
         "only **13%**. More rooms, but not enough guests to fill them.")
    card(c2, "📉 Occupancy hasn't fully recovered",
         "Occupancy dropped from **29%** in 2024 to **28%** in 2025. That's still well below "
         "the 2019 peak of **34%**.")
    card(c3, "🏝️ The coast does the heavy lifting",
         "**Coastal Beach** alone accounts for **43%** of occupied bed-nights. Coastal "
         "Hinterland is growing fastest, but from a very small base.")

    st.subheader("The Numbers")
    left, right = st.columns(2)
    with left:
        st.markdown("**Bed-nights filled vs left empty, 2015–2025**")
        st.bar_chart(accommodation, x="Year", y=["Unoccupied", "Occupied"],
                     color=[GREY, BLUE], y_label="Bed-nights", height=260)
        st.markdown("**Occupancy rate (%)**")
        st.line_chart(accommodation, x="Year", y="Occupancy_Rate",
                      color=RED, y_label="Occupancy (%)", height=200)
    with right:
        st.markdown("**Where hotel guests stay: occupied bed-nights by zone, 2025**")
        ranked_bar(zones, "Tourism_Zone", "Occupied_Bed_Nights", "Occupied bed-nights", BLUE)
        st.markdown(
            "Six of the ten zones are now busier than in 2019. Four, including Western and "
            "Northern, are still behind."
        )
    st.caption("Source: KNBS Economic Survey 2026, Tables 12.7 and 12.8. 2025 figures are provisional.")


# ---------------------------------------------------------------------
# 5. ATTRACTIONS
# ---------------------------------------------------------------------
with slides[4]:
    st.header("Wildlife Is Pulling Ahead")
    st.markdown(
        "Kenya is famous for its wildlife, and the numbers show it. In 2025, parks and reserves "
        "recorded **3.95 million visits**, compared with **1.11 million** at museums and historical sites."
    )
    st.markdown(
        "That's about **3.6 times** more, and the gap is getting wider. Here's what you need to know:"
    )

    c1, c2, c3 = st.columns(3)
    card(c1, "🦁 Wildlife is well past its 2019 level",
         "Park visits are **33% higher** than in 2019. Museum visits are only **12% higher**, "
         "and they dipped **4%** in 2025.")
    card(c2, "📍 Nairobi leads, the Mara slips",
         "Nairobi National Park and the Nairobi Mini Orphanage were the most visited in 2025. "
         "Masai Mara visits have **roughly halved** since 2023.")
    card(c3, "🏛️ Culture depends on a few sites",
         "Just **six museum sites** take **91%** of all cultural visits. Some smaller sites are "
         "fading: Hyrax Hill has lost over **90%** of its 2019 visitors.")

    st.subheader("The Numbers")
    st.markdown("**Wildlife vs cultural visits, 2015–2025**")
    st.line_chart(attraction_trend, x="Year", y=["Wildlife", "Cultural"],
                  color=[GREEN, GREY], y_label="Visits", height=300)

    left, right = st.columns(2)
    with left:
        st.markdown("**Most-visited parks and reserves, 2025**")
        ranked_bar(top_parks, "Park_Reserve", "Visits_2025", "Visits", GREEN)
    with right:
        st.markdown("**Most-visited museums and historical sites, 2025**")
        ranked_bar(top_museums, "Museum_Site", "Visits_2025", "Visits", GREY)
    st.caption("Source: KNBS Economic Survey 2026, Tables 12.11 and 12.13. "
               "Figures count visits, not unique visitors.")


# ---------------------------------------------------------------------
# 6. CONFERENCE TOURISM
# ---------------------------------------------------------------------
with slides[5]:
    st.header("More Events, Smaller Crowds")
    st.markdown(
        "Conference tourism has boomed since the pandemic. Kenya hosted **13,669** conferences "
        "in 2025, almost **three times** as many as in 2019."
    )
    st.markdown(
        "But the total number of delegates rose by only **4%** over the same period. "
        "So there are far more events, but each one is much smaller. Here's what you need to know:"
    )

    c1, c2, c3 = st.columns(3)
    card(c1, "🏢 Local events drive the boom",
         "Local conferences grew from **4,743** in 2019 to **12,671** in 2025. International "
         "conferences rose from **218** to **998**.")
    card(c2, "🌍 International delegates are missing",
         "There were **38,705** international delegates in 2025, still **46% below** "
         "2019. They also stay about twice as long as local delegates.")
    card(c3, "🪑 Most capacity sits empty",
         "Venues used **under 12%** of their capacity in 2025. Even at its best, in 2019, it was only **13%**.")

    st.subheader("The Numbers")
    left, right = st.columns(2)
    with left:
        st.markdown("**Local vs international conferences, 2015–2025**")
        st.bar_chart(conferences, x="Year", y="Conferences", color="Category",
                     stack=False, y_label="Conferences", height=340)
    with right:
        st.markdown("**International delegates, 2015–2025**")
        st.line_chart(international_delegates, x="Year", y="Delegates",
                      color=BLUE, y_label="Delegates", height=340)

    st.markdown("**Share of conference capacity used, 2017–2025 (%)**")
    st.bar_chart(capacity_trend, x="Year", y="Capacity_Used", color=GREY,
                 y_label="Capacity used (%)", height=260)
    st.markdown("Even in the best year, nearly **9 out of 10** conference spaces went unused.")
    st.caption("Source: KNBS Economic Survey 2026, Table 12.12. 2025 figures are provisional.")


# ---------------------------------------------------------------------
# 7. LIVE DASHBOARD
# ---------------------------------------------------------------------
with slides[6]:
    st.header("How to Use This Dashboard")
    st.markdown("The interactive dashboard and story are built in Tableau Public. Here's how to get around:")
    st.markdown("""
1. **Start with the KPIs:** the top row gives you the headline for each segment.
2. **Hover over any chart:** you'll see the exact figure for each year.
3. **Follow the story:** use the arrows at the top of the story to walk through each finding.
4. **Explore the sites:** on the parks and museums pages, use the slider to show more or fewer sites, and switch **Ranking Order** between **Top** and **Bottom** to see the most- or least-visited ones.
""")

    st.subheader("The Interactive Dashboard")
    if TABLEAU_URL:
        joiner = "&" if "?" in TABLEAU_URL else "?"
        components.iframe(f"{TABLEAU_URL}{joiner}:showVizHome=no&:embed=true",
                          height=900, scrolling=True)
        st.link_button("Open in Tableau Public", TABLEAU_URL)
    else:
        st.warning("Add your Tableau Public link to TABLEAU_URL at the top of app.py to show the dashboard here.")

    st.subheader("Key Insights Discovered")
    st.markdown("""
**1. Growth is real, but slowing**

Arrivals hit 2.55 million in 2025, but growth halved, from 15% to 6%. The boom after the pandemic is levelling off.

**2. Hotels are building ahead of demand**

Rooms grew faster than guests (17% vs 13%), so occupancy slipped to 28%. Investors should look at occupancy, not just visitor numbers.

**3. Wildlife wins, culture is left behind**

Parks get 3.6 times more visits than museums, and the gap is widening. A few big sites carry most of the traffic.

**4. Conferences need international delegates back**

There are nearly three times as many events as in 2019, but international delegates are still 46% down. They stay longer, so they're the biggest opportunity.
""")
    st.success(
        "**The big picture:** Kenya's tourism has recovered and is still growing. But growth is slowing, "
        "a lot of capacity sits unused, and activity is concentrated in a few places."
    )
    st.caption("Source: KNBS Economic Survey 2026, Chapter 12. 2025 figures are provisional.")
