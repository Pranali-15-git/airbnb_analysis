import re
from io import BytesIO

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px


# =========================================================
# 1. PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Airbnb Data Analytics Dashboard",
    page_icon="🏡",
    layout="wide"
)


# =========================================================
# 2. DASHBOARD THEMES AND FONT SETTINGS
# =========================================================

themes = {
    "Royal Purple": "linear-gradient(135deg,#17153B,#2E236C,#A367B1)",
    "Ocean Blue": "linear-gradient(135deg,#03045E,#0077B6,#00B4D8)",
    "Sunset Orange": "linear-gradient(135deg,#7F1D1D,#EA580C,#FDBA74)",
    "Emerald Green": "linear-gradient(135deg,#022C22,#047857,#34D399)",
    "Pink Paradise": "linear-gradient(135deg,#500724,#BE185D,#F9A8D4)",
    "Dark Black": "linear-gradient(135deg,#09090B,#27272A,#52525B)",
    "Lavender": "linear-gradient(135deg,#DDD6FE,#A78BFA,#7C3AED)",
    "Rose Gold": "linear-gradient(135deg,#78350F,#BE8C72,#F5D0C5)",
    "Midnight Blue": "linear-gradient(135deg,#020617,#172554,#1E40AF)",
    "Aqua Fresh": "linear-gradient(135deg,#134E4A,#0D9488,#5EEAD4)",
    "Peach Cream": "linear-gradient(135deg,#FFEDD5,#FDBA74,#FB7185)",
    "Cherry Blossom": "linear-gradient(135deg,#831843,#DB2777,#FBCFE8)"
}

heading_colors = {
    "White": "#FFFFFF",
    "Gold": "#FFD700",
    "Pink": "#FF69B4",
    "Cyan": "#00FFFF",
    "Orange": "#FFA500",
    "Lime": "#ADFF2F",
    "Red": "#FF4444",
    "Lavender": "#E6E6FA",
    "Black": "#111111",
    "Navy Blue": "#000080"
}

font_styles = {
    "Bold": "800",
    "Extra Bold": "900",
    "Semi Bold": "600",
    "Normal": "400"
}


# =========================================================
# 3. DASHBOARD CUSTOMIZATION
# =========================================================

st.markdown("## 🎨 Customize Your Dashboard")

theme_col, color_col, font_col = st.columns(3)

with theme_col:
    selected_theme = st.selectbox(
        "🌈 Background Theme",
        list(themes.keys())
    )

with color_col:
    selected_heading = st.selectbox(
        "🎨 Heading Font Colour",
        list(heading_colors.keys()),
        index=1
    )

with font_col:
    selected_font = st.selectbox(
        "✍️ Heading Font Style",
        list(font_styles.keys()),
        index=1
    )

background = themes[selected_theme]
heading_color = heading_colors[selected_heading]
heading_weight = font_styles[selected_font]

st.markdown(
    f"""
    <style>
    .stApp {{
        background: {background};
        background-attachment: fixed;
    }}

    header {{
        background: transparent !important;
    }}

    .block-container {{
        max-width: 1500px;
        padding-top: 1.5rem;
        padding-bottom: 2rem;
    }}

    h1, h2, h3, h4 {{
        color: {heading_color} !important;
        font-weight: {heading_weight} !important;
    }}

    p, label, [data-testid="stCaptionContainer"] {{
        color: white;
    }}

    .main-title {{
        text-align: center;
        color: {heading_color};
        font-size: 38px;
        font-weight: {heading_weight};
        padding: 15px;
        text-shadow: 2px 3px 8px rgba(0,0,0,0.4);
    }}

    .sub-title {{
        text-align: center;
        color: white;
        font-size: 16px;
        margin-bottom: 25px;
    }}

    [data-testid="stMetric"] {{
        background: linear-gradient(135deg,#FF6B9A,#845EC2);
        padding: 18px;
        border-radius: 16px;
        border: 1px solid rgba(255,255,255,0.35);
        box-shadow: 0 5px 18px rgba(0,0,0,0.22);
    }}

    [data-testid="stMetricLabel"],
    [data-testid="stMetricValue"] {{
        color: white !important;
        font-weight: 800 !important;
    }}

    div[data-testid="stFileUploader"] {{
        background: rgba(255,255,255,0.12);
        padding: 16px;
        border-radius: 14px;
    }}

    .stDownloadButton button {{
        background: linear-gradient(90deg,#FF6B9A,#845EC2);
        color: white !important;
        border: none;
        border-radius: 10px;
        font-weight: 800;
    }}

    .stDownloadButton button:hover {{
        background: #FF477E;
        color: white !important;
    }}
    </style>
    """,
    unsafe_allow_html=True
)


# =========================================================
# 4. DASHBOARD TITLE
# =========================================================

st.markdown(
    """
    <div class="main-title">
        🏡 AIRBNB DATA ANALYTICS DASHBOARD
    </div>

    <div class="sub-title">
        Explore Listings | Pricing | Hosts | Availability | Customer Reviews
    </div>
    """,
    unsafe_allow_html=True
)


# =========================================================
# 5. UPLOAD DATASET
# =========================================================

st.markdown("## 📂 Upload Your Airbnb Dataset")

uploaded_file = st.file_uploader(
    "Choose Airbnb_Open_Data.csv",
    type=["csv"]
)

if uploaded_file is None:
    st.info("👆 Upload your Airbnb CSV file to start exploring.")

    st.markdown("""
    ### Dashboard includes

    - 📍 Location and listings analysis
    - 💰 Price analysis
    - 📅 Availability analysis
    - 👥 Host analysis
    - ⭐ Customer reviews and ratings
    - 🚨 Outlier detection
    - 📊 Custom visualizations
    """)

    st.stop()


# =========================================================
# 6. LOAD AND CLEAN DATA
# =========================================================

@st.cache_data(show_spinner="Loading Airbnb dataset...")

def load_data(file_bytes):

    data = pd.read_csv(
        BytesIO(file_bytes),
        low_memory=False
    )

    # Standardize column names

    data.columns = [
        re.sub(
            r"_+",
            "_",
            re.sub(
                r"[^a-z0-9]+",
                "_",
                str(col).strip().lower()
            )
        ).strip("_")
        for col in data.columns
    ]

    # Drop unnecessary columns

    data = data.drop(
        columns=[
            "id",
            "lat",
            "long",
            "country_code",
            "house_rules"
        ],
        errors="ignore"
    )

    # Correct neighbourhood names

    if "neighbourhood_group" in data.columns:

        data["neighbourhood_group"] = (
            data["neighbourhood_group"].replace({
                "brookln": "Brooklyn",
                "manhatan": "Manhattan"
            })
        )

    # Convert numeric columns

    numeric_columns = [
        "construction_year",
        "price",
        "service_fee",
        "minimum_nights",
        "number_of_reviews",
        "reviews_per_month",
        "review_rate_number",
        "calculated_host_listings_count",
        "availability_365"
    ]

    for col in numeric_columns:

        if col in data.columns:

            data[col] = pd.to_numeric(
                data[col]
                .astype(str)
                .str.replace(r"[$,]", "", regex=True)
                .str.strip(),
                errors="coerce"
            )

    # Convert last review column

    if "last_review" in data.columns:

        data["last_review"] = pd.to_datetime(
            data["last_review"],
            errors="coerce"
        )

        data["Year"] = data["last_review"].dt.year
        data["Month"] = data["last_review"].dt.month

    # Fill missing numerical values

    for col in data.select_dtypes(include=np.number).columns:

        median_value = data[col].median()

        if pd.notna(median_value):
            data[col] = data[col].fillna(median_value)

    # Fill missing categorical values

    for col in data.select_dtypes(
        include=["object", "string"]
    ).columns:

        data[col] = data[col].fillna("Unknown")

    return data


try:

    df = load_data(uploaded_file.getvalue())

except Exception as error:

    st.error(f"Unable to load CSV file: {error}")
    st.stop()


if df.empty:

    st.error("Uploaded dataset is empty.")
    st.stop()


st.success(
    f"✅ Dataset loaded successfully! "
    f"{df.shape[0]:,} rows and {df.shape[1]:,} columns."
)


# =========================================================
# 7. HELPER FUNCTIONS
# =========================================================

def has_cols(data, *columns):

    return all(col in data.columns for col in columns)


def show_chart(fig, height=420):

    light_theme = selected_theme in [
        "Lavender",
        "Peach Cream",
        "Cherry Blossom"
    ]

    template = "plotly_white" if light_theme else "plotly_dark"

    fig.update_layout(
        template=template,
        height=height,
        margin=dict(l=25, r=25, t=65, b=35),
        title_font=dict(size=18),
        legend_title_text=""
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =========================================================
# 8. FILTERS
# =========================================================

st.divider()
st.markdown("## 🔎 Filter Airbnb Data")

filtered_df = df.copy()

filter_col1, filter_col2, filter_col3 = st.columns(3)

with filter_col1:

    if "neighbourhood_group" in df.columns:

        neighbourhood_options = sorted(
            df["neighbourhood_group"].astype(str).unique()
        )

        selected_neighbourhood = st.multiselect(
            "Select Neighbourhood",
            neighbourhood_options,
            default=neighbourhood_options
        )

        filtered_df = filtered_df[
            filtered_df["neighbourhood_group"].astype(str).isin(
                selected_neighbourhood
            )
        ]

with filter_col2:

    if "room_type" in df.columns:

        room_options = sorted(
            df["room_type"].astype(str).unique()
        )

        selected_room = st.multiselect(
            "Select Room Type",
            room_options,
            default=room_options
        )

        filtered_df = filtered_df[
            filtered_df["room_type"].astype(str).isin(
                selected_room
            )
        ]

with filter_col3:

    if "host_identity_verified" in df.columns:

        host_options = sorted(
            df["host_identity_verified"].astype(str).unique()
        )

        selected_host = st.multiselect(
            "Host Verification",
            host_options,
            default=host_options
        )

        filtered_df = filtered_df[
            filtered_df["host_identity_verified"].astype(str).isin(
                selected_host
            )
        ]


if filtered_df.empty:

    st.warning("No data found for the selected filters.")
    st.stop()


# =========================================================
# 9. KPI CARDS
# =========================================================

st.divider()
st.markdown("## 📊 Airbnb Business Overview")

total_listings = len(filtered_df)

avg_price = (
    filtered_df["price"].mean()
    if "price" in filtered_df.columns else 0
)

avg_availability = (
    filtered_df["availability_365"].mean()
    if "availability_365" in filtered_df.columns else 0
)

if "host_id" in filtered_df.columns:

    total_hosts = filtered_df["host_id"].nunique()

elif "host_name" in filtered_df.columns:

    total_hosts = filtered_df["host_name"].nunique()

else:

    total_hosts = 0


total_reviews = (
    filtered_df["number_of_reviews"].sum()
    if "number_of_reviews" in filtered_df.columns else 0
)

k1, k2, k3, k4, k5 = st.columns(5)

k1.metric("🏠 Total Listings", f"{total_listings:,}")
k2.metric("💰 Average Price", f"${avg_price:,.2f}")
k3.metric("📅 Avg Availability", f"{avg_availability:,.1f} days")
k4.metric("👥 Total Hosts", f"{total_hosts:,}")
k5.metric("⭐ Total Reviews", f"{total_reviews:,.0f}")


# =========================================================
# 10. SELECT ANALYSIS
# =========================================================

st.divider()
st.markdown("## 📈 Data Visualization")

analysis = st.selectbox(
    "Select Analysis Category",
    [
        "Location & Listings Analysis",
        "Price Analysis",
        "Availability Analysis",
        "Host Analysis",
        "Customer Preferences",
        "Anomaly Detection",
        "Reviews & Ratings Analysis",
        "Complete Data Overview"
    ]
)


# =========================================================
# 11. LOCATION AND LISTINGS ANALYSIS
# =========================================================

if analysis == "Location & Listings Analysis":

    st.markdown("### 📍 Location & Listings Analysis")

    col1, col2 = st.columns(2)

    with col1:

        if has_cols(filtered_df, "neighbourhood_group"):

            location_data = (
                filtered_df["neighbourhood_group"]
                .value_counts()
                .reset_index()
            )

            location_data.columns = [
                "neighbourhood_group",
                "listings"
            ]

            fig = px.bar(
                location_data,
                x="neighbourhood_group",
                y="listings",
                color="listings",
                title="Listings by Neighbourhood Group"
            )

            show_chart(fig)

    with col2:

        if has_cols(filtered_df, "neighbourhood"):

            top_neighbourhood = (
                filtered_df["neighbourhood"]
                .value_counts()
                .head(10)
                .reset_index()
            )

            top_neighbourhood.columns = [
                "neighbourhood",
                "listings"
            ]

            fig = px.bar(
                top_neighbourhood,
                x="neighbourhood",
                y="listings",
                color="listings",
                title="Top 10 Neighbourhoods"
            )

            fig.update_xaxes(tickangle=45)

            show_chart(fig)

    if has_cols(filtered_df, "room_type"):

        room_data = filtered_df["room_type"].value_counts().reset_index()

        room_data.columns = ["room_type", "count"]

        fig = px.pie(
            room_data,
            names="room_type",
            values="count",
            title="Room Type Distribution",
            hole=0.4
        )

        show_chart(fig)

    if has_cols(filtered_df, "neighbourhood", "price"):

        price_location = (
            filtered_df.groupby("neighbourhood", as_index=False)
            ["price"].mean()
            .nlargest(10, "price")
        )

        fig = px.bar(
            price_location,
            x="neighbourhood",
            y="price",
            color="price",
            title="Average Price by Neighbourhood"
        )

        fig.update_xaxes(tickangle=45)

        show_chart(fig)


# =========================================================
# 12. PRICE ANALYSIS
# =========================================================

elif analysis == "Price Analysis":

    st.markdown("### 💰 Price Analysis")

    col1, col2 = st.columns(2)

    with col1:

        if has_cols(filtered_df, "price"):

            fig = px.histogram(
                filtered_df,
                x="price",
                nbins=50,
                title="Price Distribution",
                color_discrete_sequence=["#FF6B9A"]
            )

            show_chart(fig)

    with col2:

        if has_cols(filtered_df, "price"):

            fig = px.box(
                filtered_df,
                y="price",
                title="Price Box Plot",
                color_discrete_sequence=["#00C9A7"]
            )

            show_chart(fig)

    if has_cols(filtered_df, "room_type", "price"):

        room_price = (
            filtered_df.groupby("room_type", as_index=False)
            ["price"].mean()
        )

        fig = px.bar(
            room_price,
            x="room_type",
            y="price",
            color="room_type",
            title="Average Price by Room Type"
        )

        show_chart(fig)

    if has_cols(filtered_df, "neighbourhood_group", "price"):

        group_price = (
            filtered_df.groupby(
                "neighbourhood_group",
                as_index=False
            )["price"].mean()
        )

        fig = px.bar(
            group_price,
            x="neighbourhood_group",
            y="price",
            color="price",
            title="Average Price by Neighbourhood Group"
        )

        show_chart(fig)

    if has_cols(filtered_df, "price", "number_of_reviews"):

        sample = filtered_df.sample(
            min(5000, len(filtered_df)),
            random_state=42
        )

        fig = px.scatter(
            sample,
            x="price",
            y="number_of_reviews",
            color="room_type" if "room_type" in sample.columns else None,
            title="Price vs Number of Reviews",
            opacity=0.6
        )

        show_chart(fig)


# =========================================================
# 13. AVAILABILITY ANALYSIS
# =========================================================

elif analysis == "Availability Analysis":

    st.markdown("### 📅 Availability Analysis")

    if has_cols(filtered_df, "availability_365"):

        col1, col2 = st.columns(2)

        with col1:

            fig = px.histogram(
                filtered_df,
                x="availability_365",
                nbins=30,
                title="Availability Distribution",
                color_discrete_sequence=["#845EC2"]
            )

            show_chart(fig)

        with col2:

            fig = px.box(
                filtered_df,
                y="availability_365",
                title="Availability Box Plot",
                color_discrete_sequence=["#00C9A7"]
            )

            show_chart(fig)

    if has_cols(filtered_df, "room_type", "availability_365"):

        availability_room = (
            filtered_df.groupby("room_type", as_index=False)
            ["availability_365"].mean()
        )

        fig = px.bar(
            availability_room,
            x="room_type",
            y="availability_365",
            color="room_type",
            title="Average Availability by Room Type"
        )

        show_chart(fig)

    if has_cols(filtered_df, "neighbourhood_group", "availability_365"):

        availability_location = (
            filtered_df.groupby(
                "neighbourhood_group",
                as_index=False
            )["availability_365"].mean()
        )

        fig = px.bar(
            availability_location,
            x="neighbourhood_group",
            y="availability_365",
            color="availability_365",
            title="Availability by Neighbourhood Group"
        )

        show_chart(fig)

    if has_cols(filtered_df, "Month", "number_of_reviews"):

        monthly_reviews = (
            filtered_df.groupby("Month", as_index=False)
            ["number_of_reviews"].sum()
        )

        fig = px.line(
            monthly_reviews,
            x="Month",
            y="number_of_reviews",
            markers=True,
            title="Monthly Reviews Trend"
        )

        show_chart(fig)


# =========================================================
# 14. HOST ANALYSIS
# =========================================================

elif analysis == "Host Analysis":

    st.markdown("### 👥 Host Analysis")

    if has_cols(filtered_df, "host_name"):

        host_data = (
            filtered_df["host_name"]
            .value_counts()
            .head(10)
            .reset_index()
        )

        host_data.columns = ["host_name", "listings"]

        fig = px.bar(
            host_data,
            x="host_name",
            y="listings",
            color="listings",
            title="Top 10 Hosts by Listings"
        )

        fig.update_xaxes(tickangle=45)

        show_chart(fig)

    if has_cols(filtered_df, "host_identity_verified", "price"):

        verified_price = (
            filtered_df.groupby(
                "host_identity_verified",
                as_index=False
            )["price"].mean()
        )

        fig = px.bar(
            verified_price,
            x="host_identity_verified",
            y="price",
            color="host_identity_verified",
            title="Average Price by Host Verification"
        )

        show_chart(fig)

    if has_cols(filtered_df, "host_identity_verified", "review_rate_number"):

        verified_rating = (
            filtered_df.groupby(
                "host_identity_verified",
                as_index=False
            )["review_rate_number"].mean()
        )

        fig = px.bar(
            verified_rating,
            x="host_identity_verified",
            y="review_rate_number",
            color="host_identity_verified",
            title="Average Rating by Host Verification"
        )

        show_chart(fig)

    if has_cols(filtered_df, "host_name", "number_of_reviews"):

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
            title="Top 10 Hosts by Reviews"
        )

        fig.update_xaxes(tickangle=45)

        show_chart(fig)


# =========================================================
# 15. CUSTOMER PREFERENCES
# =========================================================

elif analysis == "Customer Preferences":

    st.markdown("### ⭐ Customer Preferences")

    col1, col2 = st.columns(2)

    with col1:

        if has_cols(filtered_df, "room_type"):

            room_data = filtered_df["room_type"].value_counts().reset_index()

            room_data.columns = ["room_type", "count"]

            fig = px.pie(
                room_data,
                names="room_type",
                values="count",
                title="Popular Room Types",
                hole=0.4
            )

            show_chart(fig)

    with col2:

        if has_cols(filtered_df, "neighbourhood_group", "number_of_reviews"):

            review_location = (
                filtered_df.groupby(
                    "neighbourhood_group",
                    as_index=False
                )["number_of_reviews"].sum()
            )

            fig = px.bar(
                review_location,
                x="neighbourhood_group",
                y="number_of_reviews",
                color="number_of_reviews",
                title="Reviews by Neighbourhood Group"
            )

            show_chart(fig)

    if has_cols(filtered_df, "minimum_nights", "number_of_reviews"):

        fig = px.scatter(
            filtered_df.sample(
                min(5000, len(filtered_df)),
                random_state=42
            ),
            x="minimum_nights",
            y="number_of_reviews",
            title="Minimum Nights vs Reviews",
            opacity=0.6
        )

        show_chart(fig)

    if has_cols(filtered_df, "room_type", "number_of_reviews"):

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

        show_chart(fig)


# =========================================================
# 16. ANOMALY DETECTION
# =========================================================

elif analysis == "Anomaly Detection":

    st.markdown("### 🚨 Anomaly Detection & Outliers")

    col1, col2 = st.columns(2)

    with col1:

        if has_cols(filtered_df, "price"):

            fig = px.box(
                filtered_df,
                y="price",
                title="Price Outlier Detection"
            )

            show_chart(fig)

    with col2:

        if has_cols(filtered_df, "price"):

            fig = px.histogram(
                filtered_df,
                x="price",
                nbins=50,
                title="Price Distribution"
            )

            show_chart(fig)

    if has_cols(filtered_df, "neighbourhood", "price"):

        high_price = (
            filtered_df.groupby("neighbourhood", as_index=False)
            ["price"].mean()
            .nlargest(10, "price")
        )

        fig = px.bar(
            high_price,
            x="neighbourhood",
            y="price",
            color="price",
            title="Highest Priced Neighbourhoods"
        )

        fig.update_xaxes(tickangle=45)

        show_chart(fig)

    if has_cols(filtered_df, "minimum_nights"):

        fig = px.box(
            filtered_df,
            y="minimum_nights",
            title="Minimum Nights Outlier Detection"
        )

        show_chart(fig)


# =========================================================
# 17. REVIEWS AND RATINGS ANALYSIS
# =========================================================

elif analysis == "Reviews & Ratings Analysis":

    st.markdown("### ⭐ Reviews & Ratings Analysis")

    col1, col2 = st.columns(2)

    with col1:

        if has_cols(filtered_df, "neighbourhood", "number_of_reviews"):

            review_data = (
                filtered_df.groupby("neighbourhood", as_index=False)
                ["number_of_reviews"].mean()
                .nlargest(10, "number_of_reviews")
            )

            fig = px.bar(
                review_data,
                x="neighbourhood",
                y="number_of_reviews",
                color="number_of_reviews",
                title="Top Neighbourhoods by Average Reviews"
            )

            fig.update_xaxes(tickangle=45)

            show_chart(fig)

    with col2:

        if has_cols(filtered_df, "neighbourhood", "review_rate_number"):

            rating_data = (
                filtered_df.groupby("neighbourhood", as_index=False)
                ["review_rate_number"].mean()
                .nlargest(10, "review_rate_number")
            )

            fig = px.bar(
                rating_data,
                x="neighbourhood",
                y="review_rate_number",
                color="review_rate_number",
                title="Top Neighbourhoods by Average Rating"
            )

            fig.update_xaxes(tickangle=45)

            show_chart(fig)

    if has_cols(filtered_df, "price", "number_of_reviews"):

        sample = filtered_df.sample(
            min(5000, len(filtered_df)),
            random_state=42
        )

        fig = px.scatter(
            sample,
            x="price",
            y="number_of_reviews",
            color="room_type" if "room_type" in sample.columns else None,
            title="Price vs Number of Reviews",
            opacity=0.6
        )

        show_chart(fig)

    correlation_columns = [
        col for col in [
            "price",
            "service_fee",
            "minimum_nights",
            "number_of_reviews",
            "reviews_per_month",
            "review_rate_number",
            "availability_365"
        ]
        if col in filtered_df.columns
    ]

    if len(correlation_columns) >= 2:

        corr = filtered_df[correlation_columns].corr()

        fig = px.imshow(
            corr,
            text_auto=".2f",
            color_continuous_scale="RdBu_r",
            title="Price, Reviews and Availability Correlation",
            aspect="auto"
        )

        show_chart(fig, height=550)


# =========================================================
# 18. COMPLETE DATA OVERVIEW
# =========================================================

elif analysis == "Complete Data Overview":

    st.markdown("### 📊 Complete Data Overview")

    numeric_columns = filtered_df.select_dtypes(
        include=np.number
    ).columns.tolist()

    if numeric_columns:

        selected_column = st.selectbox(
            "Select Numerical Parameter",
            numeric_columns
        )

        col1, col2 = st.columns(2)

        with col1:

            fig = px.histogram(
                filtered_df,
                x=selected_column,
                title=f"{selected_column} Distribution"
            )

            show_chart(fig)

        with col2:

            fig = px.box(
                filtered_df,
                y=selected_column,
                title=f"{selected_column} Box Plot"
            )

            show_chart(fig)

    st.markdown("#### Dataset Summary")

    st.dataframe(
        filtered_df.describe(include="all").transpose(),
        use_container_width=True
    )

    st.markdown("#### Missing Values")

    missing_values = (
        filtered_df.isnull().sum()
        .loc[lambda x: x > 0]
        .rename("Missing Values")
        .to_frame()
    )

    if missing_values.empty:

        st.success("No missing values in the filtered dataset.")

    else:

        st.dataframe(
            missing_values,
            use_container_width=True
        )


# =========================================================
# 19. CUSTOM VISUALIZATION
# =========================================================

st.divider()
st.markdown("## 🎨 Create Your Own Visualization")

available_columns = filtered_df.columns.tolist()

numeric_columns = filtered_df.select_dtypes(
    include=np.number
).columns.tolist()

if len(available_columns) >= 2 and numeric_columns:

    custom_col1, custom_col2, custom_col3 = st.columns(3)

    with custom_col1:

        x_col = st.selectbox(
            "Select X-axis Parameter",
            available_columns,
            key="custom_x"
        )

    y_options = [
        col for col in numeric_columns
        if col != x_col
    ]

    with custom_col2:

        if y_options:

            y_col = st.selectbox(
                "Select Y-axis Parameter",
                y_options,
                key="custom_y"
            )

        else:

            y_col = None

    with custom_col3:

        graph_type = st.selectbox(
            "Select Graph Type",
            [
                "Bar Chart",
                "Line Chart",
                "Pie Chart",
                "Scatter Plot",
                "Histogram",
                "Box Plot"
            ],
            key="custom_graph"
        )

    color_options = ["None"] + available_columns

    color_col = st.selectbox(
        "Select Color Parameter",
        color_options,
        key="custom_color"
    )

    if y_col:

        chart_sample = filtered_df.sample(
            min(5000, len(filtered_df)),
            random_state=42
        )

        color_value = (
            None if color_col == "None"
            else color_col
        )

        if graph_type == "Bar Chart":

            fig = px.bar(
                chart_sample,
                x=x_col,
                y=y_col,
                color=color_value,
                title=f"{y_col} by {x_col}"
            )

        elif graph_type == "Line Chart":

            line_data = chart_sample.sort_values(x_col)

            fig = px.line(
                line_data,
                x=x_col,
                y=y_col,
                color=color_value,
                title=f"{y_col} Trend"
            )

        elif graph_type == "Pie Chart":

            pie_data = (
                chart_sample.groupby(x_col, as_index=False)[y_col]
                .sum()
                .nlargest(10, y_col)
            )

            fig = px.pie(
                pie_data,
                names=x_col,
                values=y_col,
                title=f"{y_col} by {x_col}",
                hole=0.35
            )

        elif graph_type == "Scatter Plot":

            fig = px.scatter(
                chart_sample,
                x=x_col,
                y=y_col,
                color=color_value,
                title=f"{x_col} vs {y_col}"
            )

        elif graph_type == "Histogram":

            fig = px.histogram(
                chart_sample,
                x=y_col,
                color=color_value,
                title=f"{y_col} Distribution"
            )

        else:

            fig = px.box(
                chart_sample,
                x=x_col,
                y=y_col,
                color=color_value,
                title=f"{y_col} Box Plot"
            )

        show_chart(fig)

else:

    st.info(
        "Dataset needs at least two columns and one numerical column."
    )


# =========================================================
# 20. DATASET PREVIEW
# =========================================================

st.divider()
st.markdown("## 📋 Airbnb Dataset Preview")

st.dataframe(
    filtered_df.head(1000),
    use_container_width=True,
    height=400
)

st.caption(
    "Showing the first 1,000 rows for a smoother dashboard experience."
)


# =========================================================
# 21. DOWNLOAD FILTERED DATA
# =========================================================

st.markdown("## 📥 Download Filtered Dataset")

csv_data = filtered_df.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered Data CSV",
    data=csv_data,
    file_name="Airbnb_Filtered_Data.csv",
    mime="text/csv"
)


# =========================================================
# 22. FOOTER
# =========================================================

st.markdown(
    """
    <div style="
        background:rgba(255,255,255,0.13);
        padding:20px;
        border-radius:15px;
        text-align:center;
        margin-top:25px;">

        <h3>🏡 Airbnb Data Analytics Project</h3>

        <p>Python | Pandas | Streamlit | Plotly</p>

        <p>Interactive Data Analytics Dashboard</p>

    </div>
    """,
    unsafe_allow_html=True
)
