# =====================================================
# IMPORT LIBRARY
# =====================================================

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from pathlib import Path

# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="Sports Performance Dashboard",
    page_icon="🏃",
    layout="wide"
)

# =====================================================
# DATA LOADING
# =====================================================

@st.cache_data
def load_data():

    file_path = Path("Activities.csv")

    df = pd.read_csv(file_path)

    return df


# =====================================================
# DATA CLEANING
# =====================================================

def clean_data(df):

    # Date
    df["Date"] = pd.to_datetime(df["Date"])

    # Distance
    df["Distance"] = pd.to_numeric(
        df["Distance"],
        errors="coerce"
    )

    # Average Heart Rate
    df["Average Heart Rate"] = pd.to_numeric(
        df["Average Heart Rate"],
        errors="coerce"
    )

    # Total Ascent
    df["Total Ascent"] = pd.to_numeric(
        df["Total Ascent"],
        errors="coerce"
    )

    return df


# =====================================================
# KPI CALCULATION
# =====================================================

def calculate_kpis(df):

    total_activities = len(df)

    total_distance = df["Distance"].sum()

    total_ascent = df["Total Ascent"].sum()

    avg_hr = df["Average Heart Rate"].mean()

    results = {
        "total_activities": total_activities,
        "total_distance": total_distance,
        "total_ascent": total_ascent,
        "avg_hr": avg_hr
    }

    return results


# =====================================================
# SIDEBAR FILTER
# =====================================================

def create_filters(df):

    st.sidebar.header("Filter")

    activity_list = sorted(
        df["Activity"].dropna().unique()
    )

    selected_activity = st.sidebar.multiselect(
        "Activity Type",
        options=activity_list,
        default=activity_list
    )

    min_date = df["Date"].min()
    max_date = df["Date"].max()

    selected_date = st.sidebar.date_input(
        "Date Range",
        value=(min_date, max_date)
    )

    return selected_activity, selected_date


# =====================================================
# APPLY FILTER
# =====================================================

def filter_data(
    df,
    selected_activity,
    selected_date
):

    filtered_df = df.copy()

    filtered_df = filtered_df[
        filtered_df["Activity"].isin(
            selected_activity
        )
    ]

    if len(selected_date) == 2:

        start_date, end_date = selected_date

        filtered_df = filtered_df[
            (
                filtered_df["Date"]
                >= pd.to_datetime(start_date)
            )
            &
            (
                filtered_df["Date"]
                <= pd.to_datetime(end_date)
            )
        ]

    return filtered_df


# =====================================================
# KPI DISPLAY
# =====================================================

def display_kpis(kpi):

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Activities",
        f"{kpi['total_activities']:,}"
    )

    c2.metric(
        "Distance (km)",
        f"{kpi['total_distance']:,.2f}"
    )

    c3.metric(
        "Elevation Gain (m)",
        f"{kpi['total_ascent']:,.0f}"
    )

    c4.metric(
        "Average HR",
        f"{kpi['avg_hr']:.0f} bpm"
    )


# =====================================================
# CHART 1
# DISTANCE TREND
# =====================================================

def chart_distance_trend(df):

    daily = (
        df.groupby("Date", as_index=False)
          ["Distance"]
          .sum()
    )

    fig = px.line(
        daily,
        x="Date",
        y="Distance",
        title="Distance Trend"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =====================================================
# CHART 2
# DISTANCE BY ACTIVITY
# =====================================================

def chart_by_activity(df):

    summary = (
        df.groupby("Activity", as_index=False)
          ["Distance"]
          .sum()
          .sort_values(
              by="Distance",
              ascending=False
          )
    )

    fig = px.bar(
        summary,
        x="Activity",
        y="Distance",
        title="Distance by Activity"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =====================================================
# CHART 3
# HEART RATE TREND
# =====================================================

def chart_hr_trend(df):

    daily = (
        df.groupby("Date", as_index=False)
          ["Average Heart Rate"]
          .mean()
    )

    fig = px.line(
        daily,
        x="Date",
        y="Average Heart Rate",
        title="Heart Rate Trend"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =====================================================
# CHART 4
# MONTHLY DISTANCE
# =====================================================

def chart_monthly_distance(df):

    df["Month"] = (
        df["Date"]
        .dt.to_period("M")
        .astype(str)
    )

    monthly = (
        df.groupby("Month", as_index=False)
          ["Distance"]
          .sum()
    )

    fig = px.bar(
        monthly,
        x="Month",
        y="Distance",
        title="Monthly Distance"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =====================================================
# ACTIVITY TABLE
# =====================================================

def display_table(df):

    cols = [
        "Date",
        "Activity",
        "Distance",
        "Time",
        "Average Pace",
        "Total Ascent",
        "Average Heart Rate"
    ]

    st.dataframe(
        df[cols],
        use_container_width=True
    )


# =====================================================
# MAIN APP
# =====================================================

def main():

    st.title(
        "🏃 Sports Performance Dashboard"
    )

    df = load_data()

    df = clean_data(df)

    activities, dates = create_filters(df)

    filtered_df = filter_data(
        df,
        activities,
        dates
    )

    kpis = calculate_kpis(
        filtered_df
    )

    display_kpis(kpis)

    st.divider()

    col1, col2 = st.columns(2)

    with col1:
        chart_distance_trend(
            filtered_df
        )

    with col2:
        chart_by_activity(
            filtered_df
        )

    col3, col4 = st.columns(2)

    with col3:
        chart_hr_trend(
            filtered_df
        )

    with col4:
        chart_monthly_distance(
            filtered_df
        )

    st.divider()

    st.subheader(
        "Activity Detail"
    )

    display_table(
        filtered_df
    )


# =====================================================
# RUN APP
# =====================================================

if __name__ == "__main__":
    main()