
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import re

# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Airbnb Analytics Dashboard",
    page_icon="🏡",
    layout="wide"
)

# =========================================================
# BACKGROUND THEMES
# =========================================================

themes = {
    "Ocean Blue": {
        "bg": "linear-gradient(135deg,#0f2027,#203a43,#2c5364)",
        "card": "#203a43",
        "text": "#ffffff",
        "accent": "#00d4ff"
    },
    "Purple Dream": {
        "bg": "linear-gradient(135deg,#240046,#5a189a,#9d4edd)",
        "card": "#4a148c",
        "text": "#ffffff",
        "accent": "#e0aaff"
    },
    "Sunset": {
        "bg": "linear-gradient(135deg,#422006,#9a3412,#ea580c)",
        "card": "#7c2d12",
        "text": "#ffffff",
        "accent": "#fbbf24"
    },
    "Emerald Green": {
        "bg": "linear-gradient(135deg,#052e16,#14532d,#166534)",
        "card": "#14532d",
        "text": "#ffffff",
        "accent": "#86efac"
    },
    "Pink Paradise": {
        "bg": "linear-gradient(135deg,#500724,#9d174d,#be185d)",
        "card": "#831843",
        "text": "#ffffff",
        "accent": "#fbcfe8"
    },
    "Dark Black": {
        "bg": "linear-gradient(135deg,#09090b,#18181b,#27272a)",
        "card": "#27272a",
        "text": "#ffffff",
        "accent": "#a3e635"
    },
    "Light Lavender": {
        "bg": "linear-gradient(135deg,#e9d5ff,#ddd6fe,#c4b5fd)",
        "card": "#f5f3ff",
        "text": "#312e81",
        "accent": "#7c3aed"
    },
    "Light Blue": {
        "bg": "linear-gradient(135deg,#dbeafe,#bfdbfe,#93c5fd)",
        "card": "#eff6ff",
        "text": "#172554",
        "accent": "#2563eb"
    }
}

# =========================================================
# TOP CONTROLS
# =========================================================

top1, top2 = st.columns([3, 1])

with top1:
    st.markdown("# 🏡 Airbnb Data Analytics Dashboard")
    st.markdown("### Explore listings, prices, hosts and customer reviews")

with top2:
    theme_name = st.selectbox(
        "🎨 Choose Dashboard Theme",
        list(themes.keys())
    )

theme = themes[theme_name]

# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown(f"""
<style>

.stApp {{
    background: {theme['bg']};
    background-attachment: fixed;
    color: {theme['text']};
}}

h1, h2, h3, p, label, span {{
    color: {theme['text']};
}}

[data-testid="stMetric"] {{
    background: {theme['card']};
    padding: 20px;
    border-radius: 16px;
    border: 1px solid {theme['accent']};
    box-shadow: 0 5px 15px rgba(0,0,0,0.18);
}}

[data-testid="stMetricLabel"] {{
    color: {theme['text']} !important;
}}

[data-testid="stMetricValue"] {{
    color: {theme['accent']} !important;
    font-weight: bold;
}}

div[data-testid="stFileUploader"] {{
    background: {theme['card']};
    padding: 15px;
    border-radius: 15px;
}}

div[data-testid="stSelectbox"] {{
    background: {theme['card']};
    border-radius: 10px;
}}

.stTabs [data-baseweb="tab-list"] {{
    gap: 12px;
}}

.stTabs [data-baseweb="tab"] {{
    background: {theme['card']};
    border-radius: 10px;
    padding: 12px 20px;
}}

.stButton button {{
    background: {theme['accent']};
    color: #111827;
    border-radius: 10px;
    font-weight: bold;
}}

</style>
""", unsafe_allow_html=True)

# =========================================================
# FILE UPLOAD
# =========================================================

st.markdown("## 📂 Upload Your Airbnb Dataset")

uploaded_file = st.file_uploader(
    "Upload Airbnb_Open_Data.csv",
    type=["csv"],
    help="Select your Airbnb CSV dataset from your computer."
)

if uploaded_file is None:
    st.info("👆 Please upload your Airbnb CSV file to open the dashboard.")

    st.markdown("""
    ### Dashboard Features
    - 📊 Location and listings analysis
    - 💰 Pricing analysis
    - 📅 Availability analysis
    - 👤 Host analysis
    - ⭐ Customer preferences
    - 💬 Reviews and ratings
    - 🚨 Outlier detection
    """)

    st.stop()

# =========================================================
# LOAD AND CLEAN DATA
# =========================================================

@st.cache_data
def load_data(file):

    data = pd.read_csv(file, low_memory=False)

    # Standardize column names
    data.columns = [
        re.sub(r"_+", "_",
            re.sub(r"[^a-z0-9]+", "_", str(col).strip().lower())
        ).strip("_")
        for col in data.columns
    ]

    # Remove unnecessary columns
    data = data.drop(
        columns=[
            "id", "lat", "long", "country_code", "house_rules"
        ],
        errors="ignore"
    )

    # Clean neighbourhood names
    if "neighbourhood_group" in data.columns:
        data["neighbourhood_group"] = (
            data["neighbourhood_group"]
            .replace({
                "brookln": "Brooklyn",
                "manhatan": "Manhattan"
            })
        )

    # Convert currency columns
    for col in ["price", "service_fee"]:
        if col in data.columns:
            data[col] = pd.to_numeric(
                data[col].astype(str)
                .str.replace(r"[$,]", "", regex=True)
                .str.strip(),
                errors="coerce"
            )

    # Convert numeric columns
    numeric_cols = [
        "construction_year",
        "minimum_nights",
        "number_of_reviews",
        "reviews_per_month",
        "review_rate_number",
        "calculated_host_listings_count",
        "availability_365",
        "price",
        "service_fee"
    ]

    for col in numeric_cols:
        if col in data.columns:
            data[col] = pd.to_numeric(
                data[col].astype(str)
                .str.replace(r"[$,]", "", regex=True)
                .str.strip(),
                errors="coerce"
            )

            data[col] = data[col].fillna(data[col].median())

    # Convert dates
    if "last_review" in data.columns:
        data["last_review"] = pd.to_datetime(
            data["last_review"],
            errors="coerce"
        )

        data["Year"] = data["last_review"].dt.year
        data["Month"] = data["last_review"].dt.month

    # Fill categorical missing values
    categorical_cols = data.select_dtypes(
        include=["object", "category"]
    ).columns

    for col in categorical_cols:
        data[col] = data[col].fillna("Unknown")

    return data


try:
    df = load_data(uploaded_file)

except Exception as e:
    st.error(f"Error loading dataset: {e}")
    st.stop()

if df.empty:
    st.error("The uploaded dataset is empty.")
    st.stop()

st.success("✅ Airbnb Dataset Loaded Successfully!")

# =========================================================
# FILTERS - NO SIDEBAR
# =========================================================

st.markdown("---")
st.markdown("## 🔎 Dashboard Filters")

f1, f2, f3 = st.columns(3)

filtered_df = df.copy()

with f1:
    if "neighbourhood_group" in df.columns:
        neighbourhood_options = sorted(
            df["neighbourhood_group"].astype(str).unique()
        )

        selected_neighbourhood = st.multiselect(
            "Select Neighbourhood",
            neighbourhood_options,
            default=neighbourhood_options
        )

        if selected_neighbourhood:
            filtered_df = filtered_df[
                filtered_df["neighbourhood_group"].astype(str).isin(
                    selected_neighbourhood
                )
            ]

with f2:
    if "room_type" in df.columns:
        room_options = sorted(df["room_type"].astype(str).unique())

        selected_room = st.multiselect(
            "Select Room Type",
            room_options,
            default=room_options
        )

        if selected_room:
            filtered_df = filtered_df[
                filtered_df["room_type"].astype(str).isin(selected_room)
            ]

with f3:
    if "host_identity_verified" in df.columns:
        host_options = sorted(
            df["host_identity_verified"].astype(str).unique()
        )

        selected_host = st.multiselect(
            "Host Verification",
            host_options,
            default=host_options
        )

        if selected_host:
            filtered_df = filtered_df[
                filtered_df["host_identity_verified"].astype(str).isin(
                    selected_host
                )
            ]

if filtered_df.empty:
    st.warning("No records match the selected filters.")
    st.stop()

# =========================================================
# HELPER FUNCTION FOR CHARTS
# =========================================================

chart_template = "plotly_dark" if theme_name != "Light Lavender" and theme_name != "Light Blue" else "plotly_white"

def style_chart(fig, height=400):
    fig.update_layout(
        template=chart_template,
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(size=12),
        margin=dict(l=20, r=20, t=65, b=30),
        title_x=0.02,
        legend_title_text=""
    )
    return fig

# =========================================================
# KPI CARDS
# =========================================================

st.markdown("---")
st.markdown("## 📌 Airbnb Business Overview")

total_listings = len(filtered_df)

avg_price = (
    filtered_df["price"].mean()
    if "price" in filtered_df.columns else 0
)

avg_availability = (
    filtered_df["availability_365"].mean()
    if "availability_365" in filtered_df.columns else 0
)

total_hosts = (
    filtered_df["host_id"].nunique()
    if "host_id" in filtered_df.columns
    else filtered_df["host_name"].nunique()
    if "host_name" in filtered_df.columns else 0
)

total_reviews = (
    filtered_df["number_of_reviews"].sum()
    if "number_of_reviews" in filtered_df.columns else 0
)

k1, k2, k3, k4, k5 = st.columns(5)

k1.metric("🏠 Total Listings", f"{total_listings:,}")
k2.metric("💰 Average Price", f"${avg_price:,.2f}")
k3.metric("📅 Avg Availability", f"{avg_availability:,.1f} Days")
k4.metric("👤 Total Hosts", f"{total_hosts:,}")
k5.metric("⭐ Total Reviews", f"{total_reviews:,.0f}")

# =========================================================
# TABS
# =========================================================

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "📍 Location Analysis",
    "💰 Price Analysis",
    "📅 Availability",
    "👤 Host Analysis",
    "⭐ Customer & Reviews",
    "🚨 Outliers & Correlation"
])

# =========================================================
# TAB 1 - LOCATION ANALYSIS
# =========================================================

with tab1:

    st.markdown("## 📍 Location & Listings Analysis")

    if "neighbourhood_group" in filtered_df.columns:

        c1, c2 = st.columns(2)

        with c1:
            ng = filtered_df["neighbourhood_group"].value_counts().reset_index()
            ng.columns = ["Neighbourhood", "Listings"]

            fig = px.bar(
                ng,
                x="Neighbourhood",
                y="Listings",
                color="Neighbourhood",
                title="Listings Across Neighbourhood Groups",
                color_discrete_sequence=px.colors.qualitative.Vivid,
                text_auto=True
            )
            st.plotly_chart(style_chart(fig), use_container_width=True)

        with c2:
            if "room_type" in filtered_df.columns:
                fig = px.sunburst(
                    filtered_df,
                    path=["neighbourhood_group", "room_type"],
                    title="Neighbourhood and Room Type Distribution",
                    color="room_type"
                )
                st.plotly_chart(style_chart(fig), use_container_width=True)

    if "neighbourhood" in filtered_df.columns:

        top = filtered_df["neighbourhood"].value_counts().head(10).reset_index()
        top.columns = ["Neighbourhood", "Listings"]

        fig = px.bar(
            top,
            x="Listings",
            y="Neighbourhood",
            orientation="h",
            color="Listings",
            title="Top 10 Neighbourhoods by Listings",
            color_continuous_scale="Viridis",
            text_auto=True
        )
        st.plotly_chart(style_chart(fig), use_container_width=True)

# =========================================================
# TAB 2 - PRICE ANALYSIS
# =========================================================

with tab2:

    st.markdown("## 💰 Pricing Analysis")

    if "price" in filtered_df.columns:

        c1, c2 = st.columns(2)

        with c1:
            fig = px.histogram(
                filtered_df,
                x="price",
                nbins=40,
                title="Price Distribution",
                color_discrete_sequence=["#00CC96"]
            )
            st.plotly_chart(style_chart(fig), use_container_width=True)

        with c2:
            fig = px.box(
                filtered_df,
                y="price",
                color_discrete_sequence=["#AB63FA"],
                title="Price Outlier Distribution"
            )
            st.plotly_chart(style_chart(fig), use_container_width=True)

        if "room_type" in filtered_df.columns:

            room_price = (
                filtered_df.groupby("room_type", as_index=False)["price"]
                .mean()
            )

            fig = px.bar(
                room_price,
                x="room_type",
                y="price",
                color="room_type",
                title="Average Price by Room Type",
                text_auto=".2f",
                color_discrete_sequence=px.colors.qualitative.Bold
            )
            st.plotly_chart(style_chart(fig), use_container_width=True)

        if "neighbourhood_group" in filtered_df.columns:

            area_price = (
                filtered_df.groupby("neighbourhood_group", as_index=False)["price"]
                .mean()
                .sort_values("price", ascending=False)
            )

            fig = px.bar(
                area_price,
                x="neighbourhood_group",
                y="price",
                color="price",
                title="Average Price by Neighbourhood Group",
                color_continuous_scale="Plasma",
                text_auto=".2f"
            )
            st.plotly_chart(style_chart(fig), use_container_width=True)

        if "neighbourhood" in filtered_df.columns:

            np = (
                filtered_df.groupby("neighbourhood", as_index=False)["price"]
                .mean()
                .nlargest(10, "price")
            )

            fig = px.bar(
                np,
                x="neighbourhood",
                y="price",
                color="price",
                title="Top 10 Expensive Neighbourhoods",
                color_continuous_scale="Magma"
            )
            st.plotly_chart(style_chart(fig), use_container_width=True)

# =========================================================
# TAB 3 - AVAILABILITY ANALYSIS
# =========================================================

with tab3:

    st.markdown("## 📅 Availability Analysis")

    if "availability_365" in filtered_df.columns:

        c1, c2 = st.columns(2)

        with c1:
            fig = px.histogram(
                filtered_df,
                x="availability_365",
                nbins=30,
                title="Availability Distribution",
                color_discrete_sequence=["#FFA15A"]
            )
            st.plotly_chart(style_chart(fig), use_container_width=True)

        with c2:
            if "room_type" in filtered_df.columns:
                av = (
                    filtered_df.groupby("room_type", as_index=False)
                    ["availability_365"].mean()
                )

                fig = px.bar(
                    av,
                    x="room_type",
                    y="availability_365",
                    color="room_type",
                    title="Average Availability by Room Type",
                    text_auto=".2f"
                )
                st.plotly_chart(style_chart(fig), use_container_width=True)

    if "Year" in filtered_df.columns:

        year_data = (
            filtered_df.dropna(subset=["Year"])
            .groupby("Year", as_index=False)["availability_365"]
            .mean()
        ) if "availability_365" in filtered_df.columns else pd.DataFrame()

        if not year_data.empty:
            fig = px.line(
                year_data,
                x="Year",
                y="availability_365",
                markers=True,
                title="Availability Trends by Review Year"
            )
            st.plotly_chart(style_chart(fig), use_container_width=True)

    if "Month" in filtered_df.columns:

        month_data = (
            filtered_df.dropna(subset=["Month"])
            .groupby("Month", as_index=False)["availability_365"]
            .mean()
        ) if "availability_365" in filtered_df.columns else pd.DataFrame()

        if not month_data.empty:
            fig = px.area(
                month_data,
                x="Month",
                y="availability_365",
                title="Monthly Availability Trends",
                markers=True
            )
            st.plotly_chart(style_chart(fig), use_container_width=True)

# =========================================================
# TAB 4 - HOST ANALYSIS
# =========================================================

with tab4:

    st.markdown("## 👤 Host Analysis")

    if "host_name" in filtered_df.columns:

        host = (
            filtered_df.groupby("host_name")
            .size()
            .nlargest(10)
            .reset_index(name="Listings")
        )

        fig = px.bar(
            host,
            x="host_name",
            y="Listings",
            color="Listings",
            title="Top 10 Hosts by Number of Listings",
            text_auto=True,
            color_continuous_scale="Turbo"
        )
        st.plotly_chart(style_chart(fig), use_container_width=True)

        if "number_of_reviews" in filtered_df.columns:

            host_reviews = (
                filtered_df.groupby("host_name", as_index=False)
                ["number_of_reviews"].sum()
                .nlargest(10, "number_of_reviews")
            )

            fig = px.bar(
                host_reviews,
                x="host_name",
                y="number_of_reviews",
                color="number_of_reviews",
                title="Top 10 Hosts by Total Reviews",
                color_continuous_scale="Agsunset"
            )
            st.plotly_chart(style_chart(fig), use_container_width=True)

    if "host_identity_verified" in filtered_df.columns:

        if "review_rate_number" in filtered_df.columns:

            verified = (
                filtered_df.groupby("host_identity_verified", as_index=False)
                ["review_rate_number"].mean()
            )

            fig = px.bar(
                verified,
                x="host_identity_verified",
                y="review_rate_number",
                color="host_identity_verified",
                title="Host Verification vs Average Rating",
                text_auto=".2f"
            )
            st.plotly_chart(style_chart(fig), use_container_width=True)

        if "price" in filtered_df.columns:

            verified_price = (
                filtered_df.groupby("host_identity_verified", as_index=False)
                ["price"].mean()
            )

            fig = px.bar(
                verified_price,
                x="host_identity_verified",
                y="price",
                color="host_identity_verified",
                title="Verified Hosts vs Average Price"
            )
            st.plotly_chart(style_chart(fig), use_container_width=True)

# =========================================================
# TAB 5 - CUSTOMER PREFERENCES AND REVIEWS
# =========================================================

with tab5:

    st.markdown("## ⭐ Customer Preferences & Reviews")

    if "room_type" in filtered_df.columns:

        c1, c2 = st.columns(2)

        with c1:
            room_count = (
                filtered_df["room_type"].value_counts()
                .reset_index()
            )
            room_count.columns = ["Room Type", "Listings"]

            fig = px.pie(
                room_count,
                names="Room Type",
                values="Listings",
                hole=0.45,
                title="Most Popular Room Types",
                color_discrete_sequence=px.colors.qualitative.Pastel
            )
            st.plotly_chart(style_chart(fig), use_container_width=True)

        with c2:
            if "number_of_reviews" in filtered_df.columns:

                room_reviews = (
                    filtered_df.groupby("room_type", as_index=False)
                    ["number_of_reviews"].mean()
                )

                fig = px.bar(
                    room_reviews,
                    x="room_type",
                    y="number_of_reviews",
                    color="room_type",
                    title="Average Reviews by Room Type"
                )
                st.plotly_chart(style_chart(fig), use_container_width=True)

    if "neighbourhood" in filtered_df.columns and "number_of_reviews" in filtered_df.columns:

        review_area = (
            filtered_df.groupby("neighbourhood", as_index=False)
            ["number_of_reviews"].sum()
            .nlargest(10, "number_of_reviews")
        )

        fig = px.bar(
            review_area,
            x="neighbourhood",
            y="number_of_reviews",
            color="number_of_reviews",
            title="Top 10 Neighbourhoods by Reviews",
            color_continuous_scale="Sunset"
        )
        st.plotly_chart(style_chart(fig), use_container_width=True)

    if "price" in filtered_df.columns and "number_of_reviews" in filtered_df.columns:

        fig = px.scatter(
            filtered_df,
            x="price",
            y="number_of_reviews",
            color="room_type" if "room_type" in filtered_df.columns else None,
            hover_data=["neighbourhood"] if "neighbourhood" in filtered_df.columns else None,
            title="Price vs Number of Reviews",
            opacity=0.6
        )
        st.plotly_chart(style_chart(fig), use_container_width=True)

    if "minimum_nights" in filtered_df.columns and "number_of_reviews" in filtered_df.columns:

        fig = px.scatter(
            filtered_df,
            x="minimum_nights",
            y="number_of_reviews",
            color="room_type" if "room_type" in filtered_df.columns else None,
            title="Minimum Nights vs Reviews",
            opacity=0.6
        )
        st.plotly_chart(style_chart(fig), use_container_width=True)

# =========================================================
# TAB 6 - OUTLIERS AND CORRELATION
# =========================================================

with tab6:

    st.markdown("## 🚨 Outlier Detection & Correlation")

    numeric_data = filtered_df.select_dtypes(include=np.number)

    if "price" in numeric_data.columns:

        fig = px.box(
            filtered_df,
            x="price",
            title="Price Outlier Detection",
            color_discrete_sequence=["#EF553B"]
        )
        st.plotly_chart(style_chart(fig), use_container_width=True)

    if len(numeric_data.columns) > 1:

        correlation = numeric_data.corr()

        fig = px.imshow(
            correlation,
            text_auto=".2f",
            color_continuous_scale="RdBu_r",
            aspect="auto",
            title="Correlation Heatmap"
        )
        st.plotly_chart(style_chart(fig, 600), use_container_width=True)

    if "price" in filtered_df.columns and "availability_365" in filtered_df.columns:

        fig = px.scatter(
            filtered_df,
            x="price",
            y="availability_365",
            color="room_type" if "room_type" in filtered_df.columns else None,
            title="Price vs Availability",
            opacity=0.6
        )
        st.plotly_chart(style_chart(fig), use_container_width=True)

# =========================================================
# DATA TABLE AND DOWNLOAD
# =========================================================

st.markdown("---")
st.markdown("## 📋 Filtered Airbnb Dataset")

st.dataframe(
    filtered_df.head(1000),
    use_container_width=True,
    height=350
)

st.download_button(
    label="⬇️ Download Filtered Dataset CSV",
    data=filtered_df.to_csv(index=False).encode("utf-8"),
    file_name="Airbnb_Filtered_Data.csv",
    mime="text/csv"
)

# =========================================================
# FOOTER
# =========================================================

st.markdown("---")

st.markdown(
    "<h4 style='text-align:center;'>"
    "🏡 Airbnb Data Analytics Dashboard | Created with Python, "
    "Streamlit & Plotly"
    "</h4>",
    unsafe_allow_html=True
)
