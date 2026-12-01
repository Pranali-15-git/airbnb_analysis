import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from io import BytesIO

# ---------------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------------
st.set_page_config(
    page_title="Airbnb Data Analytics Dashboard",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------------------------------------------------------
# COLORFUL THEME - NO SIDEBAR
# ---------------------------------------------------------
st.markdown("""
<style>
[data-testid="stSidebar"] {display: none;}
.stApp {
    background: linear-gradient(135deg, #FDF2F8 0%, #EEF2FF 50%, #E0F7FA 100%);
    color: #263238;
}
[data-testid="stHeader"] {background: transparent;}
.block-container {padding-top: 1.4rem; padding-bottom: 2rem;}
h1 {color: #6D28D9 !important; font-weight: 800 !important;}
h2, h3 {color: #4338CA !important;}
div[data-testid="stMetric"] {
    background: linear-gradient(135deg, #FFFFFF, #F3E8FF);
    border: 1px solid #C4B5FD; padding: 18px; border-radius: 17px;
    box-shadow: 0 4px 12px rgba(124,58,237,.10);
}
div[data-testid="stMetricLabel"] {color: #6D28D9 !important;}
div[data-testid="stMetricValue"] {color: #DB2777 !important; font-weight: 800;}
div[data-testid="stFileUploader"] {
    background: linear-gradient(135deg, #EDE9FE, #FCE7F3);
    border: 2px dashed #A855F7; border-radius: 15px; padding: 12px;
}
.stButton button, .stDownloadButton button {
    background: linear-gradient(90deg, #8B5CF6, #EC4899);
    color: white !important; border: 0; border-radius: 10px; font-weight: 700;
}
.stTabs [data-baseweb="tab-list"] {gap: 8px;}
.stTabs [data-baseweb="tab"] {
    background: #EDE9FE; border-radius: 10px; color: #6D28D9; padding: 8px 16px;
}
.stTabs [aria-selected="true"] {
    background: linear-gradient(90deg, #8B5CF6, #EC4899) !important;
    color: white !important;
}
div[data-testid="stExpander"] {background: #FFFFFF; border: 1px solid #C4B5FD; border-radius: 12px;}
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# HEADER + UPLOAD
# ---------------------------------------------------------
st.title("🏡 Airbnb Data Analytics Dashboard")
st.markdown("**Upload dataset • Filter listings • Explore insights**")

uploaded_file = st.file_uploader("📂 Upload your Airbnb CSV file", type=["csv"])

if uploaded_file is None:
    st.info("Upload your Airbnb CSV file above to load the dashboard.")
    st.markdown("""
    ### Dashboard includes
    - KPI cards: listings, average price, availability, hosts and reviews
    - Location, price, room-type and availability charts
    - Host, review and rating analysis
    - Interactive chart explorer
    - Filtered CSV download
    """)
    st.stop()

# ---------------------------------------------------------
# EXTRA ANALYSIS TABS
# ---------------------------------------------------------

st.divider()

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📍 Location & Price",
    "🗓️ Availability",
    "👤 Host Analysis",
    "⭐ Reviews & Ratings",
    "🎛️ Explore Parameters"
])

# ---------------------------------------------------------
# LOAD + CLEAN DATA
# ---------------------------------------------------------
@st.cache_data(show_spinner="Loading and preparing Airbnb data...")
def load_data(file_bytes):
    data = pd.read_csv(BytesIO(file_bytes), low_memory=False)
    data.columns = data.columns.str.strip()

    rename_map = {
        "host id": "host_id",
        "host name": "host_name",
        "neighbourhood group": "neighbourhood_group",
        "room type": "room_type",
        "Construction year": "Construction_year",
        "service fee": "service_fee",
        "minimum nights": "minimum_nights",
        "number of reviews": "number_of_reviews",
        "last review": "last_review",
        "reviews per month": "reviews_per_month",
        "review rate number": "review_rate_number",
        "calculated host listings count": "calculated_host_listings_count",
        "availability 365": "availability_365"
    }
    data = data.rename(columns=rename_map)

    drop_cols = [c for c in ["id", "lat", "long", "country code", "house_rules"] if c in data.columns]
    data = data.drop(columns=drop_cols)

    text_cols = [
        "NAME", "host_name", "host_identity_verified", "neighbourhood_group",
        "neighbourhood", "country", "instant_bookable", "cancellation_policy",
        "room_type", "license"
    ]
    for col in text_cols:
        if col in data.columns:
            data[col] = data[col].fillna("Unknown").astype(str).str.strip()

    if "neighbourhood_group" in data.columns:
        data["neighbourhood_group"] = data["neighbourhood_group"].replace({
            "brookln": "Brooklyn", "manhatan": "Manhattan"
        })

    numeric_cols = [
        "price", "service_fee", "Construction_year", "minimum_nights",
        "number_of_reviews", "reviews_per_month", "review_rate_number",
        "calculated_host_listings_count", "availability_365", "host_id"
    ]
for col in numeric_cols:
        if col in data.columns:
            cleaned = data[col].astype(str).str.replace(r"[$,]", "", regex=True)
            data[col] = pd.to_numeric(cleaned, errors="coerce")
            med = data[col].median()
            data[col] = data[col].fillna(med if pd.notna(med) else 0)

    if "last_review" in data.columns:
        data["last_review"] = pd.to_datetime(data["last_review"], errors="coerce")
        data["Year"] = data["last_review"].dt.year
        data["Month"] = data["last_review"].dt.month_name()
        data["Month_Number"] = data["last_review"].dt.month

    return data

try:
    df = load_data(uploaded_file.getvalue())
except Exception as e:
    st.error(f"Could not read CSV. Details: {e}")
    st.stop()

if df.empty:
    st.warning("The uploaded CSV contains no rows.")
    st.stop()

# ---------------------------------------------------------
# MAIN-PAGE FILTERS
# ---------------------------------------------------------
st.subheader("🔎 Dashboard Filters")
filtered = df.copy()
f1, f2, f3 = st.columns(3)

if "neighbourhood_group" in filtered.columns:
    groups = sorted(filtered["neighbourhood_group"].dropna().unique().tolist())
    selected_groups = f1.multiselect("Neighbourhood Group", groups, default=groups)
    if selected_groups:
        filtered = filtered[filtered["neighbourhood_group"].isin(selected_groups)]

if "room_type" in filtered.columns:
    rooms = sorted(filtered["room_type"].dropna().unique().tolist())
    selected_rooms = f2.multiselect("Room Type", rooms, default=rooms)
    if selected_rooms:
        filtered = filtered[filtered["room_type"].isin(selected_rooms)]

if "host_identity_verified" in filtered.columns:
    verified = sorted(filtered["host_identity_verified"].dropna().unique().tolist())
    selected_verified = f3.multiselect("Host Verification", verified, default=verified)
    if selected_verified:
        filtered = filtered[filtered["host_identity_verified"].isin(selected_verified)]

if filtered.empty:
    st.warning("No records match these filters.")
    st.stop()

# ---------------------------------------------------------
# KPI CARDS
# ---------------------------------------------------------
def mean_col(col):
    return filtered[col].mean() if col in filtered.columns else np.nan

total_listings = len(filtered)
avg_price = mean_col("price")
avg_availability = mean_col("availability_365")
total_hosts = filtered["host_id"].nunique() if "host_id" in filtered.columns else (
    filtered["host_name"].nunique() if "host_name" in filtered.columns else 0
)
total_reviews = filtered["number_of_reviews"].sum() if "number_of_reviews" in filtered.columns else 0

st.subheader("📌 Key Performance Indicators")
k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("🏠 Total Listings", f"{total_listings:,.0f}")
k2.metric("💰 Average Price", f"${avg_price:,.2f}" if pd.notna(avg_price) else "N/A")
k3.metric("📅 Avg. Availability", f"{avg_availability:,.1f} days" if pd.notna(avg_availability) else "N/A")
k4.metric("👥 Total Hosts", f"{total_hosts:,.0f}")
k5.metric("⭐ Total Reviews", f"{total_reviews:,.0f}")

# ---------------------------------------------------------
# PLOT STYLE HELPERS
# ---------------------------------------------------------
palette = ["#8B5CF6", "#EC4899", "#06B6D4", "#10B981", "#F59E0B", "#3B82F6", "#F97316", "#14B8A6"]
def style_fig(fig, height=420):
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(255,255,255,0.0)",
        plot_bgcolor="rgba(255,255,255,0.65)",
        font=dict(color="#312E81", size=12),
        title_font=dict(color="#6D28D9", size=17),
        height=height,
        margin=dict(l=25, r=25, t=60, b=45),
        legend_title_text=""
    )
    fig.update_xaxes(showgrid=False, automargin=True)
    fig.update_yaxes(gridcolor="#E9D5FF", zerolinecolor="#DDD6FE", automargin=True)
    return fig

def show_chart(fig, height=420):
    st.plotly_chart(style_fig(fig, height), use_container_width=True, theme=None)

# ---------------------------------------------------------
# OVERVIEW VISUALS
# ---------------------------------------------------------
st.divider()
st.subheader("📊 Airbnb Overview")
c1, c2 = st.columns(2)

if "neighbourhood" in filtered.columns:
    listing_area = filtered["neighbourhood"].value_counts().head(10).reset_index()
    listing_area.columns = ["Neighbourhood", "Listings"]
    fig = px.bar(listing_area, x="Listings", y="Neighbourhood", orientation="h",
                 color="Listings", color_continuous_scale="Purples",
                 title="Top 10 Neighbourhoods by Listings", text="Listings")
    fig.update_traces(textposition="outside")
    with c1: show_chart(fig)

if {"neighbourhood", "price"}.issubset(filtered.columns):
    price_area = filtered.groupby("neighbourhood", as_index=False)["price"].mean().nlargest(10, "price")
    fig = px.bar(price_area, x="price", y="neighbourhood", orientation="h",
                 color="price", color_continuous_scale="Sunset",
                 title="Top 10 Neighbourhoods by Average Price")
    with c2: show_chart(fig)

    c3, c4 = st.columns(2)
if "price" in filtered.columns:
    price_limit = filtered["price"].quantile(0.99)
    price_data = filtered[filtered["price"].between(0, price_limit)]
    fig = px.histogram(price_data, x="price", nbins=45, marginal="box",
                       color_discrete_sequence=["#8B5CF6"], title="Price Distribution (99th percentile)")
    with c3: show_chart(fig)

if "room_type" in filtered.columns:
    room_data = filtered["room_type"].value_counts().reset_index()
    room_data.columns = ["Room Type", "Listings"]
    fig = px.pie(room_data, names="Room Type", values="Listings", hole=0.5,
                 title="Room Type Distribution", color_discrete_sequence=palette)
    fig.update_traces(textposition="inside", textinfo="percent+label")
    with c4: show_chart(fig)

c5, c6 = st.columns(2)
if "availability_365" in filtered.columns:
    fig = px.histogram(filtered, x="availability_365", nbins=35,
                       color_discrete_sequence=["#06B6D4"], title="Availability Distribution (Days per Year)")
    with c5: show_chart(fig)

if {"neighbourhood_group", "room_type"}.issubset(filtered.columns):
    room_group = filtered.groupby(["neighbourhood_group", "room_type"]).size().reset_index(name="Listings")
    fig = px.bar(room_group, x="neighbourhood_group", y="Listings", color="room_type",
                 barmode="group", title="Room Types by Neighbourhood Group",
                 color_discrete_sequence=palette)
    with c6: show_chart(fig)
        # ---------------------------------------------------------
# ANALYSIS TABS
# ---------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📍 Location & Price", "📅 Availability", "👤 Host Analysis",
    "⭐ Reviews & Ratings", "🎛️ Chart Explorer"
])

with tab1:
    left, right = st.columns(2)
    if {"neighbourhood_group", "price"}.issubset(filtered.columns):
        gp = filtered.groupby("neighbourhood_group", as_index=False)["price"].mean().sort_values("price", ascending=False)
        fig = px.bar(gp, x="neighbourhood_group", y="price", color="price",
                     color_continuous_scale="Viridis", title="Average Price by Neighbourhood Group")
        with left: show_chart(fig)
    if {"room_type", "price"}.issubset(filtered.columns):
        rp = filtered.groupby("room_type", as_index=False)["price"].mean().sort_values("price", ascending=False)
        fig = px.bar(rp, x="room_type", y="price", color="room_type",
                     title="Average Price by Room Type", color_discrete_sequence=palette)
        with right: show_chart(fig)
    if {"neighbourhood", "availability_365"}.issubset(filtered.columns):
        av = filtered.groupby("neighbourhood", as_index=False)["availability_365"].mean().nlargest(10, "availability_365")
        fig = px.bar(av, x="availability_365", y="neighbourhood", orientation="h",
                     color="availability_365", color_continuous_scale="Teal",
                     title="Top 10 Neighbourhoods by Average Availability")
        show_chart(fig)

with tab2:
    if {"Year", "availability_365"}.issubset(filtered.columns) and filtered["Year"].notna().any():
        yearly = filtered.dropna(subset=["Year"]).groupby("Year", as_index=False)["availability_365"].mean()
        fig = px.line(yearly, x="Year", y="availability_365", markers=True,
                      title="Average Availability by Last Review Year",
                      color_discrete_sequence=["#8B5CF6"])
        show_chart(fig)
    else:
        st.info("Valid last-review dates are required for yearly availability.")
    if {"Month_Number", "availability_365"}.issubset(filtered.columns) and filtered["Month_Number"].notna().any():
        monthly = filtered.dropna(subset=["Month_Number"]).groupby("Month_Number", as_index=False)["availability_365"].mean()
        month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        monthly["Month"] = monthly["Month_Number"].map(lambda x: month_names[int(x)-1] if 1 <= int(x) <= 12 else str(x))
        fig = px.line(monthly, x="Month", y="availability_365", markers=True,
                      title="Average Availability by Review Month",
                      color_discrete_sequence=["#06B6D4"])
        show_chart(fig)

with tab3:
    left, right = st.columns(2)
    if "host_name" in filtered.columns:
        top_hosts = filtered["host_name"].value_counts().head(10).reset_index()
        top_hosts.columns = ["Host", "Listings"]
        fig = px.bar(top_hosts, x="Listings", y="Host", orientation="h",
                     color="Listings", color_continuous_scale="Plasma",
                     title="Top 10 Hosts by Listing Count")
        with left: show_chart(fig)
    if {"host_identity_verified", "review_rate_number"}.issubset(filtered.columns):
        verify_rating = filtered.groupby("host_identity_verified", as_index=False)["review_rate_number"].mean()
        fig = px.bar(verify_rating, x="host_identity_verified", y="review_rate_number",
                     color="host_identity_verified", title="Average Rating by Host Verification",
                     color_discrete_sequence=palette)
        with right: show_chart(fig)
    if {"host_name", "number_of_reviews"}.issubset(filtered.columns):
        host_reviews = filtered.groupby("host_name", as_index=False)["number_of_reviews"].sum().nlargest(10, "number_of_reviews")
        fig = px.bar(host_reviews, x="number_of_reviews", y="host_name", orientation="h",
                     color="number_of_reviews", color_continuous_scale="Sunset",
                     title="Top 10 Hosts by Total Reviews")
        show_chart(fig)

with tab4:
    left, right = st.columns(2)
    if {"room_type", "number_of_reviews"}.issubset(filtered.columns):
        room_reviews = filtered.groupby("room_type", as_index=False)["number_of_reviews"].mean()
        fig = px.bar(room_reviews, x="room_type", y="number_of_reviews", color="room_type",
                     title="Average Reviews by Room Type", color_discrete_sequence=palette)
        with left: show_chart(fig)
    if {"neighbourhood", "number_of_reviews"}.issubset(filtered.columns):
        n_reviews = filtered.groupby("neighbourhood", as_index=False)["number_of_reviews"].sum().nlargest(10, "number_of_reviews")
        fig = px.bar(n_reviews, x="number_of_reviews", y="neighbourhood", orientation="h",
                     color="number_of_reviews", color_continuous_scale="Teal",
                     title="Top 10 Neighbourhoods by Total Reviews")
        with right: show_chart(fig)
    if {"price", "number_of_reviews"}.issubset(filtered.columns):
        sample = filtered[["price", "number_of_reviews"]].dropna()
        if len(sample) > 12000: sample = sample.sample(12000, random_state=42)
        fig = px.scatter(sample, x="price", y="number_of_reviews", opacity=0.45,
                         title="Price vs Number of Reviews", trendline="ols",
                         color_discrete_sequence=["#EC4899"])
        show_chart(fig)
    corr_cols = [c for c in ["price", "service_fee", "minimum_nights", "number_of_reviews",
                              "reviews_per_month", "review_rate_number",
                              "calculated_host_listings_count", "availability_365"]
                 if c in filtered.columns]
    if len(corr_cols) >= 2:
        corr = filtered[corr_cols].corr(numeric_only=True)
        fig = px.imshow(corr, text_auto=".2f", aspect="auto", color_continuous_scale="RdBu_r",
                        zmin=-1, zmax=1, title="Correlation Heatmap")
        show_chart(fig)
        with tab5:
    st.write("Choose columns and chart type to create your own visualization.")
    numeric_cols = filtered.select_dtypes(include=np.number).columns.tolist()
    categorical_cols = filtered.select_dtypes(include=["object", "category"]).columns.tolist()
    all_cols = filtered.columns.tolist()
    a, b, c = st.columns(3)
    x_col = a.selectbox("X-axis", categorical_cols + numeric_cols)
    y_options = [col for col in numeric_cols if col != x_col] or all_cols
    y_col = b.selectbox("Y-axis", y_options)
    chart_type = c.selectbox("Chart type", ["Bar", "Line", "Scatter", "Histogram", "Box", "Violin", "Area", "Pie"])

    chart_df = filtered[[x_col, y_col]].dropna()
    if len(chart_df) > 15000: chart_df = chart_df.sample(15000, random_state=42)

    try:
        if chart_type == "Bar":
            agg = chart_df.groupby(x_col, as_index=False)[y_col].mean().nlargest(25, y_col)
            fig = px.bar(agg, x=x_col, y=y_col, color=y_col, title=f"{y_col} by {x_col}", color_continuous_scale="Plasma")
        elif chart_type == "Line":
            agg = chart_df.groupby(x_col, as_index=False)[y_col].mean().sort_values(x_col)
            fig = px.line(agg, x=x_col, y=y_col, markers=True, title=f"{y_col} by {x_col}", color_discrete_sequence=["#8B5CF6"])
        elif chart_type == "Scatter":
            fig = px.scatter(chart_df, x=x_col, y=y_col, opacity=.55, title=f"{y_col} vs {x_col}", color_discrete_sequence=["#EC4899"])
        elif chart_type == "Histogram":
            fig = px.histogram(filtered, x=x_col, nbins=40, title=f"Distribution of {x_col}", color_discrete_sequence=["#06B6D4"])
        elif chart_type == "Box":
            fig = px.box(chart_df, x=x_col if x_col in categorical_cols else None,
                         y=y_col if y_col in numeric_cols else x_col, title=f"Box Plot: {y_col} by {x_col}")
        elif chart_type == "Violin":
            fig = px.violin(chart_df, x=x_col if x_col in categorical_cols else None,
                            y=y_col, box=True, points="outliers", title=f"Violin: {y_col} by {x_col}")
        elif chart_type == "Area":
            agg = chart_df.groupby(x_col, as_index=False)[y_col].mean().sort_values(x_col)
            fig = px.area(agg, x=x_col, y=y_col, title=f"{y_col} by {x_col}", color_discrete_sequence=["#14B8A6"])
        else:
            pie_data = filtered[x_col].value_counts().head(12).rename_axis(x_col).reset_index(name="Count")
            fig = px.pie(pie_data, names=x_col, values="Count", hole=.35,
                         title=f"Distribution of {x_col}", color_discrete_sequence=palette)
        show_chart(fig)
    except Exception as e:
        st.error(f"Could not create chart: {e}")

# ---------------------------------------------------------
# DATA PREVIEW + DOWNLOAD + COMPLETION
# ---------------------------------------------------------
st.divider()
with st.expander("🔍 View filtered data"):
    st.dataframe(filtered.head(1000), use_container_width=True, height=350)
    st.caption(f"Showing up to 1,000 rows from {len(filtered):,} filtered records.")

csv_data = filtered.to_csv(index=False).encode("utf-8")
st.download_button("⬇️ Download filtered data as CSV", csv_data,
                   "airbnb_filtered_data.csv", "text/csv")

with st.expander("📊 Dashboard Summary"):
    st.success("Dashboard Successfully Completed!")
    st.write("✔ Data cleaning completed")
    st.write("✔ Main-page interactive filters added")
    st.write("✔ KPI cards created")
    st.write("✔ Location and price analysis")
    st.write("✔ Availability analysis")
    st.write("✔ Host analysis")
    st.write("✔ Reviews and ratings analysis")
    st.write("✔ Interactive chart explorer")
    st.write("✔ Filtered CSV download enabled")

st.markdown("---")
st.markdown("""
<div style="text-align:center; padding:22px; border-radius:16px;
            background:linear-gradient(90deg,#EDE9FE,#FCE7F3,#E0F7FA);">
    <h2 style="color:#7C3AED;">🎉 Dashboard Successfully Completed!</h2>
    <p style="color:#4338CA;">Airbnb Data Analytics Dashboard</p>
    <p style="color:#6D28D9;">Developed using Python, Streamlit, Pandas and Plotly</p>
    <p style="color:#DB2777;">✨ Thank you for exploring the dashboard! ✨</p>
</div>
""", unsafe_allow_html=True)
