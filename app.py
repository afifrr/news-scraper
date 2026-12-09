import streamlit as st
import feedparser
import pandas as pd

from datetime import datetime, timedelta, timezone
from dateutil import parser

# =====================================================
# PAGE CONFIG
# =====================================================
st.set_page_config(
    page_title="News Scraper",
    page_icon="📰",
    layout="wide",
)

# =====================================================
# FUNCTIONS
# =====================================================
def build_google_news_rss(keyword, language):

    keyword = keyword.strip().replace(" ", "+")

    lang_config = {
        "Indonesia": {
            "hl": "id",
            "gl": "ID",
            "ceid": "ID:id",
        },
        "English": {
            "hl": "en",
            "gl": "US",
            "ceid": "US:en",
        },
    }

    cfg = lang_config[language]

    url = (
        "https://news.google.com/rss/search?"
        f"q={keyword}"
        f"&hl={cfg['hl']}"
        f"&gl={cfg['gl']}"
        f"&ceid={cfg['ceid']}"
    )

    return url


def get_source_name(entry):

    try:
        return entry.source.title
    except:
        pass

    try:
        title = entry.get("title", "")
        if " - " in title:
            return title.split(" - ")[-1]
    except:
        pass

    return "Unknown"


@st.cache_data(ttl=600)
def fetch_news(rss_url):

    feed = feedparser.parse(rss_url)

    records = []

    for entry in feed.entries:

        title = entry.get("title", "")

        link = entry.get("link", "")

        source = get_source_name(entry)

        published = entry.get("published", "")

        try:
            published_dt = parser.parse(published)
            published_dt = published_dt.astimezone(timezone.utc)
        except:
            published_dt = None

        records.append(
            {
                "Title": title,
                "Source": source,
                "Published": published_dt,
                "Link": link,
            }
        )

    return pd.DataFrame(records)


def filter_news(df, days):

    if df.empty:
        return df

    cutoff_date = datetime.now(timezone.utc) - timedelta(days=days)

    df = df[df["Published"].notna()]

    df = df[df["Published"] >= cutoff_date]

    return df


def prepare_display(df):

    temp_df = df.copy()

    temp_df["Published"] = temp_df["Published"].dt.strftime(
        "%Y-%m-%d %H:%M"
    )

    return temp_df


# =====================================================
# HEADER
# =====================================================
st.title("📰 Google News RSS Scraper")
st.caption(
    "Search news from Google News RSS and export results to CSV"
)

# =====================================================
# SIDEBAR
# =====================================================
with st.sidebar:

    st.header("⚙️ Search Settings")

    keyword = st.text_input(
        "Keyword",
        value="geothermal",
        help="Enter search keyword"
    )

    language = st.selectbox(
        "Language",
        ["Indonesia", "English"]
    )

    days = st.selectbox(
        "Time Range",
        [
            1,
            7,
            30,
            90,
        ],
        index=1,
    )

    max_results = st.slider(
        "Maximum Results",
        min_value=10,
        max_value=100,
        value=50,
        step=10,
    )

    search_button = st.button(
        "🔎 Search News",
        use_container_width=True,
        type="primary"
    )

# =====================================================
# MAIN
# =====================================================
if search_button:

    if not keyword.strip():
        st.warning("Please enter a keyword.")
        st.stop()

    rss_url = build_google_news_rss(
        keyword,
        language
    )

    with st.spinner("Fetching news from Google News..."):

        df = fetch_news(rss_url)

        if df.empty:
            st.error("No news found.")
            st.stop()

        df = filter_news(df, days)

        if df.empty:
            st.warning(
                f"No articles found within the last {days} day(s)."
            )
            st.stop()

        df = df.drop_duplicates(
            subset="Title"
        )

        df = df.sort_values(
            by="Published",
            ascending=False
        )

        df = df.head(max_results)

    # =================================================
    # KPI SUMMARY
    # =================================================
    latest_news = (
        df["Published"].max()
        .strftime("%Y-%m-%d %H:%M")
    )

    total_news = len(df)

    total_sources = df["Source"].nunique()

    st.subheader("📊 Summary")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Total News",
            total_news
        )

    with col2:
        st.metric(
            "News Sources",
            total_sources
        )

    with col3:
        st.metric(
            "Latest Article",
            latest_news
        )

    with col4:
        st.metric(
            "Filter",
            f"Last {days} Day(s)"
        )

    st.divider()

    # =================================================
    # TABLE
    # =================================================
    st.subheader("📋 Results")

    display_df = prepare_display(df)

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        height=500,
    )

    # =================================================
    # DOWNLOAD
    # =================================================
    csv_data = display_df.to_csv(
        index=False
    ).encode("utf-8")

    st.download_button(
        label="📥 Download CSV",
        data=csv_data,
        file_name=f"news_{keyword}.csv",
        mime="text/csv",
    )

    # =================================================
    # RSS URL
    # =================================================
    with st.expander("RSS URL"):

        st.code(rss_url)

    # =================================================
    # NEWS CARDS
    # =================================================
    st.divider()

    st.subheader("📰 News Cards")

    for _, row in display_df.iterrows():

        with st.container():

            st.markdown(
                f"### {row['Title']}"
            )

            col_a, col_b = st.columns([1, 4])

            with col_a:
                st.markdown("**Source**")

            with col_b:
                st.write(row["Source"])

            col_a, col_b = st.columns([1, 4])

            with col_a:
                st.markdown("**Published**")

            with col_b:
                st.write(row["Published"])

            st.markdown(
                f"{row['Link']}"
            )

            st.divider()

else:

    st.info(
        "👈 Enter a keyword in the sidebar and click Search News."
    )

    st.markdown(
        """
### Features

✅ Keyword Search  
✅ Google News RSS  
✅ Indonesian & English News  
✅ Time Range Filter  
✅ Interactive Table  
✅ CSV Download  
✅ News Cards View  

### Example Keywords

- PLN
- geothermal
- artificial intelligence
- telkom
- renewable energy
- data center
"""
    )