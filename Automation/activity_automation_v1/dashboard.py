import streamlit as st
import pandas as pd
from sqlalchemy import create_engine

# ---------- PAGE CONFIG ----------
st.set_page_config(page_title="Smart Activity Dashboard", layout="wide")

st.title("📊 Smart Activity Analytics Dashboard")

# ---------- DATABASE CONNECTION ----------
engine = create_engine(
    "postgresql+psycopg2://postgres:45510@localhost/activity_db"
)

query = "SELECT date, activity, duration FROM activities;"
data = pd.read_sql(query, engine)

# Standardize columns
data.columns = data.columns.str.capitalize()

# ---------- DATE FILTER ----------

st.sidebar.header("Filter Options")

min_date = data["Date"].min()
max_date = data["Date"].max()

# Convert Date column properly
data["Date"] = pd.to_datetime(data["Date"])

# Sidebar filters
start_date = pd.to_datetime(st.sidebar.date_input("Start Date", min_date))
end_date = pd.to_datetime(st.sidebar.date_input("End Date", max_date))

filtered_data = data[
    (data["Date"] >= start_date) &
    (data["Date"] <= end_date)
]

# ---------- METRICS ----------
total_hours = filtered_data["Duration"].sum()

activity_summary = filtered_data.groupby("Activity")["Duration"].sum().reset_index()

top_activity = (
    activity_summary.loc[activity_summary["Duration"].idxmax()]["Activity"]
    if not activity_summary.empty else "N/A"
)

col1, col2 = st.columns(2)
col1.metric("Total Hours", round(total_hours, 2))
col2.metric("Top Activity", top_activity)

# ---------- BAR CHART ----------
st.subheader("Activity Distribution")
st.bar_chart(activity_summary.set_index("Activity"))

# ---------- DAILY TABLE ----------
st.subheader("Daily Summary")
daily_summary = filtered_data.groupby("Date")["Duration"].sum().reset_index()
st.dataframe(daily_summary)
