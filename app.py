import streamlit as st
from google.cloud import bigquery
from google.oauth2 import service_account

st.set_page_config(page_title="Kenya Tourism 2015–2025", layout="wide")

# --- Connect to BigQuery using the key in .streamlit/secrets.toml ---
credentials = service_account.Credentials.from_service_account_info(
    st.secrets["gcp_service_account"]
)
client = bigquery.Client(credentials=credentials, project=credentials.project_id)

DATASET = "organic-depth-515108-s8.kenya_tourism"


@st.cache_data(ttl=3600)
def run_query(sql):
    """Run a SQL query on BigQuery and return a pandas DataFrame (cached for 1 hour)."""
    return client.query(sql).to_dataframe()


# --- Header ---
st.title("Kenya Tourism 2015–2025: Growing, but Unevenly")
st.caption("Source: KNBS Economic Survey 2026, Chapter 12. 2025 figures are provisional.")

# --- KPI data ---
arrivals = run_query(f"""
    SELECT SUM(Total_2024) AS total_2024, SUM(Total_2025) AS total_2025
    FROM `{DATASET}.tourism_demand`
""")
total_2024 = arrivals.loc[0, "total_2024"]
total_2025 = arrivals.loc[0, "total_2025"]
arrivals_growth = (total_2025 - total_2024) / total_2024 * 100

occupancy = run_query(f"""
    SELECT Year, Occupancy_Rate
    FROM `{DATASET}.accommodation_performance`
    WHERE Year IN (2024, 2025)
""").set_index("Year")["Occupancy_Rate"]
occupancy_2024 = occupancy[2024]
occupancy_2025 = occupancy[2025]

attractions = run_query(f"""
    SELECT `Wildlife Attractions` AS wildlife,
           `Cultural and Historical Attractions` AS cultural
    FROM `{DATASET}.attraction_comparison`
    WHERE Year = 2025
""")
visit_ratio = attractions.loc[0, "wildlife"] / attractions.loc[0, "cultural"]

capacity_2025 = run_query(f"""
    SELECT SUM(Capacity_Utilization) AS capacity
    FROM `{DATASET}.conference_tourism`
    WHERE Year = 2025
""").loc[0, "capacity"]

# --- KPI tiles ---
col1, col2, col3, col4 = st.columns(4)

col1.metric("International arrivals 2025", f"{total_2025 / 1_000_000:.2f}M",
            f"{arrivals_growth:+.1f}% vs 2024")
col2.metric("Hotel occupancy 2025", f"{occupancy_2025:.1f}%",
            f"{occupancy_2025 - occupancy_2024:+.1f} pp vs 2024")
col3.metric("Wildlife vs cultural visits 2025", f"{visit_ratio:.1f}×")
col3.caption("more visits to parks than museums")

col4.metric("Conference capacity used 2025", f"{capacity_2025:.1f}%")
col4.caption("most conference capacity goes unused")

st.divider()

# --- Row 1 of charts: two side by side ---
left, right = st.columns(2)

# Chart 1: Demand
with left:
    st.subheader("Arrivals are growing, but the pace has halved")

    arrivals_by_year = run_query(f"""
        SELECT '2023' AS Year, SUM(Total_2023) AS Arrivals FROM `{DATASET}.tourism_demand`
        UNION ALL
        SELECT '2024', SUM(Total_2024) FROM `{DATASET}.tourism_demand`
        UNION ALL
        SELECT '2025', SUM(Total_2025) FROM `{DATASET}.tourism_demand`
    """)

    st.bar_chart(arrivals_by_year, x="Year", y="Arrivals")
    st.caption("Source: KNBS Economic Survey 2026, Table 12.1.")

# Chart 2: Accommodation
with right:
    st.subheader("Accommodation supply is outpacing visitor demand")

    accommodation = run_query(f"""
        SELECT
          CAST(Year AS STRING) AS Year,
          Occupied_Bed_Nights * 1000 AS Occupied,
          (Available_Bed_Nights - Occupied_Bed_Nights) * 1000 AS Unoccupied,
          Occupancy_Rate
        FROM `{DATASET}.accommodation_performance`
        ORDER BY Year
    """)

    st.bar_chart(
        accommodation, x="Year", y=["Unoccupied", "Occupied"],
        color=["#bab0ac", "#4e79a7"], y_label="Bed-nights"
    )
    st.line_chart(
        accommodation, x="Year", y="Occupancy_Rate",
        color="#e15759", y_label="Occupancy (%)", height=280
    )
    st.caption("Source: KNBS Economic Survey 2026, Table 12.7.")

    st.divider()

# --- Row 2 of charts ---
left2, right2 = st.columns(2)

# Chart 3: Attractions
with left2:
    st.subheader("Wildlife visits are pulling away from cultural sites")

    attraction_trend = run_query(f"""
        SELECT
          CAST(Year AS STRING) AS Year,
          `Wildlife Attractions` * 1000                AS Wildlife,
          `Cultural and Historical Attractions` * 1000 AS Cultural
        FROM `{DATASET}.attraction_comparison`
        ORDER BY Year
    """)

    st.line_chart(
        attraction_trend, x="Year", y=["Wildlife", "Cultural"],
        color=["#59a14f", "#bab0ac"], y_label="Visits"
    )
    st.caption("Source: KNBS Economic Survey 2026, Tables 12.11 and 12.13.")

# Chart 4: Conferences
with right2:
    st.subheader("Conferences show massive post-pandemic growth")

    conferences = run_query(f"""
        SELECT
          CAST(Year AS STRING) AS Year,
          Category,
          Conferences
        FROM `{DATASET}.conference_tourism`
        ORDER BY Year, Category
    """)

    st.bar_chart(
        conferences, x="Year", y="Conferences", color="Category",
        stack=False, y_label="Number of conferences"
    )
    st.caption("Source: KNBS Economic Survey 2026, Table 12.12.")