
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from io import BytesIO

# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="Airbnb Explorer Pro",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =====================================================
# 2. UNIQUE BACKGROUND THEMES
# =====================================================

THEMES = {
    "Emerald & Coral": {
        "bg": "linear-gradient(135deg,#071F24,#103B3A,#163B50)",
        "card": "#174B49",
        "text": "#F2FFFC",
        "muted": "#B9D9D2",
        "accent": "#FF987A",
        "plot": "#174B49",
        "grid": "#376A65"
    },
    "Royal Purple": {
        "bg": "linear-gradient(135deg,#160C2B,#39205C,#171B42)",
        "card": "#382451",
        "text": "#FFFFFF",
        "muted": "#D0BCE8",
        "accent": "#E4A0FF",
        "plot": "#382451",
        "grid": "#64467D"
    },
    "Coral Sunset": {
        "bg": "linear-gradient(135deg,#311521,#71352E,#A64C3B)",
        "card": "#64372F",
        "text": "#FFF8F3",
        "muted": "#F0C9B8",
        "accent": "#FFC078",
        "plot": "#64372F",
        "grid": "#96604D"
    },
    "Ocean Blue": {
        "bg": "linear-gradient(135deg,#06152D,#0A3960,#126B78)",
        "card": "#12405A",
        "text": "#F2FAFF",
        "muted": "#B8D7E8",
        "accent": "#50E3D1",
        "plot": "#12405A",
        "grid": "#37647D"
    },
    "Dark Luxury": {
        "bg": "linear-gradient(135deg,#101010,#252525,#40331E)",
        "card": "#292929",
        "text": "#FFFDF5",
        "muted": "#D0C9B6",
        "accent": "#E6BD69",
        "plot": "#292929",
        "grid": "#555044"
    },
    "Rose Pink": {
        "bg": "linear-gradient(135deg,#291426,#552B48,#803E68)",
        "card": "#512B48",
        "text": "#FFF5FB",
        "muted": "#EBC8DD",
        "accent": "#FF9FCB",
        "plot": "#512B48",
        "grid": "#80516F"
    },
    "Fresh Mint": {
        "bg": "linear-gradient(135deg,#092C26,#17634C,#49866A)",
        "card": "#225A47",
        "text": "#F5FFF8",
        "muted": "#C5E4D1",
        "accent": "#F5D98A",
        "plot": "#225A47",
        "grid": "#4C8069"
    },
    "Clean White": {
        "bg": "linear-gradient(135deg,#E8F0FA,#DDEAF5,#F7EAF1)",
        "card": "#FFFFFF",
        "text": "#17243A",
        "muted": "#53657B",
        "accent": "#E05B76",
        "plot": "#FFFFFF",
        "grid": "#D6DFE9"
    }
}

# =====================================================
# 3. TOP MENU
# =====================================================

st.markdown("""
<div style="text-align:center;padding:12px 0 5px 0;">
    <div style="font-size:48px;">🏡</div>
    <h1 style="font-size:38px;font-weight:900;">
        AIRBNB EXPLORER PRO
    </h1>
    <p style="font-size:16px;">
        Discover • Analyse • Visualise • Explore
    </p>
</div>
""", unsafe_allow_html=True)

theme_col, info_col = st.columns([1, 2])

with theme_col:
    theme_name = st.selectbox(
        "🎨 Select Your Dashboard Background",
        list(THEMES.keys())
    )

theme = THEMES[theme_name]

# =====================================================
# 4. CUSTOM CSS
# =====================================================

st.markdown(f"""
<style>

.stApp {{
    background: {theme['bg']};
    background-attachment: fixed;
    color: {theme['text']};
}}

[data-testid="stSidebar"] {{
    display: none;
}}

[data-testid="stHeader"] {{
    background: transparent;
}}

.block-container {{
    padding-top: 1rem;
    padding-bottom: 3rem;
    max-width: 1500px;
}}

h1, h2, h3 {{
    color: {theme['text']} !important;
    font-weight: 850 !important;
}}

p, label, .stMarkdown {{
    color: {theme['text']};
}}

div[data-testid="stMetric"] {{
    background: {theme['card']};
    border: 1px solid {theme['grid']};
    border-radius: 18px;
    padding: 20px;
    box-shadow: 0px 8px 20px rgba(0,0,0,0.20);
}}

div[data-testid="stMetricLabel"] {{
    color: {theme['muted']} !important;
    font-weight: 700;
}}

div[data-testid="stMetricValue"] {{
    color: {theme['accent']} !important;
    font-weight: 900;
}}

div[data-testid="stSelectbox"],
div[data-testid="stMultiSelect"] {{
    background: {theme['card']};
    border-radius: 12px;
}}

div[data-testid="stTabs"] button {{
    font-weight: 800;
    border-radius: 10px;
}}

.stButton button,
.stDownloadButton button {{
    background: {theme['accent']};
    color: #172033;
    border-radius: 12px;
    font-weight: 800;
    border: none;
    padding: 10px 20px;
}}

.stButton button:hover,
.stDownloadButton button:hover {{
    background: white;
    color: #172033;
}}

div[data-testid="stFileUploader"] {{
    background: {theme['card']};
    border: 2px dashed {theme['accent']};
    border-radius: 18px;
    padding: 18px;
}}

div[data-testid="stExpander"] {{
    background: {theme['card']};
    border-radius: 14px;
}}

hr {{
    border-color: {theme['grid']};
}}

</style>
""", unsafe_allow_html=True)

# =====================================================
# 5. DATA UPLOAD
# =====================================================

st.markdown("## 📂 Upload Your Airbnb Dataset")

uploaded_file = st.file_uploader(
    "Choose Airbnb CSV File",
    type=["csv"]
)

if uploaded_file is None:

    st.info("Please upload your Airbnb CSV file to start analysis.")

    st.markdown("""
    ### ✨ Dashboard Features

    - 📊 Interactive Data Visualization
    - 💰 Price Analysis
    - 📍 Location Analysis
    - 👤 Host Analysis
    - ⭐ Customer Reviews
    - 🎨 Custom Background Themes
    - 📈 Dynamic Chart Builder
    """)

    st.stop()

# =====================================================
# 6. LOAD AND CLEAN DATA
# =====================================================

@st.cache_data(show_spinner="Preparing your Airbnb dataset...")

def load_data(file_bytes):

    data = pd.read_csv(
        BytesIO(file_bytes),
        low_memory=False
    )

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

    drop_cols = [
        "id", "lat", "long", "country code", "house_rules"
    ]

    data = data.drop(
        columns=[c for c in drop_cols if c in data.columns]
    )

    if "neighbourhood_group" in data.columns:

        data["neighbourhood_group"] = (
            data["neighbourhood_group"]
            .replace({
                "brookln": "Brooklyn",
                "manhatan": "Manhattan"
            })
        )

    text_cols = [
        "NAME", "host_name", "host_identity_verified",
        "neighbourhood_group", "neighbourhood",
        "room_type", "country", "instant_bookable",
        "cancellation_policy", "license"
    ]

    for col in text_cols:

        if col in data.columns:

            data[col] = (
                data[col]
                .fillna("Unknown")
                .astype(str)
                .str.strip()
            )

    numeric_cols = [
        "price", "service_fee", "Construction_year",
        "minimum_nights", "number_of_reviews",
        "reviews_per_month", "review_rate_number",
        "calculated_host_listings_count",
        "availability_365", "host_id"
    ]

    for col in numeric_cols:

        if col in data.columns:

            data[col] = pd.to_numeric(
                data[col].astype(str).str.replace(
                    r"[$,]", "", regex=True
                ),
                errors="coerce"
            )

            median = data[col].median()

            data[col] = data[col].fillna(
                median if pd.notna(median) else 0
            )

    if "last_review" in data.columns:

        data["last_review"] = pd.to_datetime(
            data["last_review"],
            errors="coerce"
        )

        data["Year"] = data["last_review"].dt.year
        data["Month"] = data["last_review"].dt.month_name()
        data["Month_Number"] = data["last_review"].dt.month

    return data


try:

    df = load_data(uploaded_file.getvalue())

except Exception as e:

    st.error(f"Error loading dataset: {e}")
    st.stop()

if df.empty:

    st.warning("Your dataset is empty.")
    st.stop()

st.success("✅ Dataset Loaded Successfully!")

# =====================================================
# 7. MAIN PAGE FILTER DROPDOWNS
# =====================================================

st.markdown("---")
st.markdown("## 🎛️ Explore Your Airbnb Data")

f1, f2, f3 = st.columns(3)

filtered = df.copy()

if "neighbourhood_group" in df.columns:

    group_options = sorted(
        df["neighbourhood_group"].dropna().unique().tolist()
    )

    with f1:

        selected_groups = st.multiselect(
            "📍 Select Neighbourhood",
            group_options,
            default=group_options
        )

    if selected_groups:

        filtered = filtered[
            filtered["neighbourhood_group"].isin(selected_groups)
        ]

if "room_type" in df.columns:

    room_options = sorted(
        df["room_type"].dropna().unique().tolist()
    )

    with f2:

        selected_rooms = st.multiselect(
            "🛏️ Select Room Type",
            room_options,
            default=room_options
        )

    if selected_rooms:

        filtered = filtered[
            filtered["room_type"].isin(selected_rooms)
        ]

if "host_identity_verified" in df.columns:

    verify_options = sorted(
        df["host_identity_verified"].dropna().unique().tolist()
    )

    with f3:

        selected_verify = st.multiselect(
            "🛡️ Host Verification",
            verify_options,
            default=verify_options
        )

    if selected_verify:

        filtered = filtered[
            filtered["host_identity_verified"].isin(selected_verify)
        ]

if filtered.empty:

    st.warning("No data found for the selected filters.")
    st.stop()

# =====================================================
# 8. KPI CARDS
# =====================================================

st.markdown("---")
st.markdown("## 💎 Dashboard Highlights")

total_listings = len(filtered)

avg_price = (
    filtered["price"].mean()
    if "price" in filtered.columns else 0
)

avg_availability = (
    filtered["availability_365"].mean()
    if "availability_365" in filtered.columns else 0
)

if "host_id" in filtered.columns:
    total_hosts = filtered["host_id"].nunique()
elif "host_name" in filtered.columns:
    total_hosts = filtered["host_name"].nunique()
else:
    total_hosts = 0

total_reviews = (
    filtered["number_of_reviews"].sum()
    if "number_of_reviews" in filtered.columns else 0
)

k1, k2, k3, k4, k5 = st.columns(5)

k1.metric("🏠 Total Listings", f"{total_listings:,}")
k2.metric("💰 Average Price", f"${avg_price:,.2f}")
k3.metric("📅 Avg Availability", f"{avg_availability:,.1f} Days")
k4.metric("👥 Total Hosts", f"{total_hosts:,}")
k5.metric("⭐ Total Reviews", f"{total_reviews:,.0f}")

# =====================================================
# 9. PLOTLY DESIGN
# =====================================================

plot_template = (
    "plotly_white" if theme_name == "Clean White"
    else "plotly_dark"
)

def show_chart(fig, height=430):

    fig.update_layout(
        template=plot_template,
        paper_bgcolor=theme["card"],
        plot_bgcolor=theme["plot"],
        font=dict(
            color=theme["text"],
            size=12
        ),
        title_font=dict(size=18),
        height=height,
        margin=dict(l=30, r=30, t=65, b=40),
        legend_title_text=""
    )

    fig.update_xaxes(
        showgrid=False,
        automargin=True
    )

    fig.update_yaxes(
        gridcolor=theme["grid"],
        automargin=True
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        theme=None
    )

# =====================================================
# 10. LOCATION AND PRICE ANALYSIS
# =====================================================

st.markdown("---")
st.markdown("## 📊 Airbnb Analysis")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📍 Location & Price",
    "📅 Availability",
    "👤 Host Analysis",
    "⭐ Reviews",
    "🎨 Custom Visualization"
])

with tab1:

    c1, c2 = st.columns(2)

    if "neighbourhood" in filtered.columns:

        top_location = (
            filtered["neighbourhood"]
            .value_counts()
            .head(10)
            .reset_index()
        )

        top_location.columns = ["Neighbourhood", "Listings"]

        fig = px.bar(
            top_location,
            x="Listings",
            y="Neighbourhood",
            orientation="h",
            color="Listings",
            color_continuous_scale="Teal",
            title="Top 10 Neighbourhoods by Listings"
        )

        with c1:
            show_chart(fig)

    if "price" in filtered.columns and "neighbourhood" in filtered.columns:

        price_area = (
            filtered.groupby("neighbourhood", as_index=False)["price"]
            .mean()
            .nlargest(10, "price")
        )

        fig = px.bar(
            price_area,
            x="price",
            y="neighbourhood",
            orientation="h",
            color="price",
            color_continuous_scale="Sunset",
            title="Top 10 Areas by Average Price"
        )

        with c2:
            show_chart(fig)

    c3, c4 = st.columns(2)

    if "price" in filtered.columns:

        price_clean = filtered[
            filtered["price"] >= 0
        ]

        fig = px.histogram(
            price_clean,
            x="price",
            nbins=40,
            marginal="box",
            title="Price Distribution",
            color_discrete_sequence=[theme["accent"]]
        )

        with c3:
            show_chart(fig)

    if "room_type" in filtered.columns:

        room_count = filtered["room_type"].value_counts().reset_index()

        room_count.columns = ["Room Type", "Count"]

        fig = px.pie(
            room_count,
            names="Room Type",
            values="Count",
            hole=0.55,
            title="Room Type Distribution",
            color_discrete_sequence=px.colors.qualitative.Bold
        )

        with c4:
            show_chart(fig)

    if {"room_type", "price"}.issubset(filtered.columns):

        fig = px.box(
            filtered,
            x="room_type",
            y="price",
            color="room_type",
            title="Price Comparison by Room Type"
        )

        show_chart(fig)

# =====================================================
# 11. AVAILABILITY ANALYSIS
# =====================================================

with tab2:

    c1, c2 = st.columns(2)

    if "availability_365" in filtered.columns:

        fig = px.histogram(
            filtered,
            x="availability_365",
            nbins=35,
            title="Availability Distribution",
            color_discrete_sequence=["#38D9C8"]
        )

        with c1:
            show_chart(fig)

    if {"neighbourhood_group", "availability_365"}.issubset(filtered.columns):

        availability = (
            filtered.groupby(
                "neighbourhood_group",
                as_index=False
            )["availability_365"].mean()
        )

        fig = px.bar(
            availability,
            x="neighbourhood_group",
            y="availability_365",
            color="availability_365",
            title="Average Availability by Neighbourhood"
        )

        with c2:
            show_chart(fig)

    if (
        "Month_Number" in filtered.columns
        and filtered["Month_Number"].notna().any()
        and "availability_365" in filtered.columns
    ):

        monthly = (
            filtered.dropna(subset=["Month_Number"])
            .groupby("Month_Number", as_index=False)["availability_365"]
            .mean()
            .sort_values("Month_Number")
        )

        month_labels = {
            1: "Jan", 2: "Feb", 3: "Mar",
            4: "Apr", 5: "May", 6: "Jun",
            7: "Jul", 8: "Aug", 9: "Sep",
            10: "Oct", 11: "Nov", 12: "Dec"
        }

        monthly["Month"] = monthly["Month_Number"].map(month_labels)

        fig = px.line(
            monthly,
            x="Month",
            y="availability_365",
            markers=True,
            title="Average Availability by Last Review Month"
        )

        show_chart(fig)

    else:

        st.info("Monthly analysis requires valid last_review dates.")

# =====================================================
# 12. HOST ANALYSIS
# =====================================================

with tab3:

    c1, c2 = st.columns(2)

    if "host_name" in filtered.columns:

        host_count = (
            filtered["host_name"]
            .value_counts()
            .head(10)
            .reset_index()
        )

        host_count.columns = ["Host", "Listings"]

        fig = px.bar(
            host_count,
            x="Listings",
            y="Host",
            orientation="h",
            color="Listings",
            title="Top 10 Hosts by Listings"
        )

        with c1:
            show_chart(fig)

    if (
        "host_identity_verified" in filtered.columns
        and "price" in filtered.columns
    ):

        host_price = (
            filtered.groupby(
                "host_identity_verified",
                as_index=False
            )["price"].mean()
        )

        fig = px.bar(
            host_price,
            x="host_identity_verified",
            y="price",
            color="host_identity_verified",
            title="Average Price by Verification Status"
        )

        with c2:
            show_chart(fig)

    if (
        "host_identity_verified" in filtered.columns
        and "review_rate_number" in filtered.columns
    ):

        ratings = (
            filtered.groupby(
                "host_identity_verified",
                as_index=False
            )["review_rate_number"].mean()
        )

        fig = px.bar(
            ratings,
            x="host_identity_verified",
            y="review_rate_number",
            color="host_identity_verified",
            title="Host Verification vs Average Rating"
        )

        show_chart(fig)

# =====================================================
# 13. REVIEW ANALYSIS
# =====================================================

with tab4:

    c1, c2 = st.columns(2)

    if (
        "room_type" in filtered.columns
        and "number_of_reviews" in filtered.columns
    ):

        room_reviews = (
            filtered.groupby(
                "room_type",
                as_index=False
            )["number_of_reviews"].mean()
        )

        fig = px.bar(
            room_reviews,
            x="room_type",
            y="number_of_reviews",
            color="room_type",
            title="Average Reviews by Room Type"
        )

        with c1:
            show_chart(fig)

    if (
        "neighbourhood" in filtered.columns
        and "number_of_reviews" in filtered.columns
    ):

        review_area = (
            filtered.groupby(
                "neighbourhood",
                as_index=False
            )["number_of_reviews"]
            .sum()
            .nlargest(10, "number_of_reviews")
        )

        fig = px.bar(
            review_area,
            x="number_of_reviews",
            y="neighbourhood",
            orientation="h",
            color="number_of_reviews",
            title="Top 10 Neighbourhoods by Reviews"
        )

        with c2:
            show_chart(fig)

    if {"price", "number_of_reviews"}.issubset(filtered.columns):

        fig = px.scatter(
            filtered,
            x="price",
            y="number_of_reviews",
            opacity=0.5,
            title="Price vs Number of Reviews",
            color_discrete_sequence=[theme["accent"]]
        )

        show_chart(fig)

    numeric_data = filtered.select_dtypes(
        include=np.number
    )

    if numeric_data.shape[1] >= 2:

        fig = px.imshow(
            numeric_data.corr(),
            text_auto=".2f",
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            title="Numerical Correlation Heatmap"
        )

        show_chart(fig)

# =====================================================
# 14. DYNAMIC PARAMETER DROPDOWN
# =====================================================

with tab5:

    st.markdown("### 🎨 Create Your Own Visualization")

    st.write(
        "Choose your own dataset parameters and create different charts."
    )

    numeric_columns = filtered.select_dtypes(
        include=np.number
    ).columns.tolist()

    categorical_columns = filtered.select_dtypes(
        include=["object", "category"]
    ).columns.tolist()

    all_columns = filtered.columns.tolist()

    p1, p2, p3 = st.columns(3)

    with p1:

        x_parameter = st.selectbox(
            "📌 Select X-Axis Parameter",
            all_columns,
            key="x_parameter"
        )

    with p2:

        y_options = [
            col for col in numeric_columns
            if col != x_parameter
        ]

        if not y_options:
            y_options = numeric_columns

        if y_options:

            y_parameter = st.selectbox(
                "📊 Select Y-Axis Parameter",
                y_options,
                key="y_parameter"
            )

        else:

            y_parameter = None

    with p3:

        chart_type = st.selectbox(
            "📈 Select Chart Type",
            [
                "Bar Chart",
                "Line Chart",
                "Scatter Plot",
                "Histogram",
                "Box Plot",
                "Violin Plot",
                "Area Chart",
                "Pie Chart"
            ]
        )

    if y_parameter:

        chart_data = filtered[
            [x_parameter, y_parameter]
        ].dropna()

        if len(chart_data) > 12000:

            chart_data = chart_data.sample(
                12000,
                random_state=42
            )

        try:

            if chart_type == "Bar Chart":

                chart_data = (
                    chart_data.groupby(
                        x_parameter,
                        as_index=False
                    )[y_parameter]
                    .mean()
                    .nlargest(25, y_parameter)
                )

                fig = px.bar(
                    chart_data,
                    x=x_parameter,
                    y=y_parameter,
                    color=y_parameter,
                    title=f"{y_parameter} by {x_parameter}",
                    color_continuous_scale="Turbo"
                )

            elif chart_type == "Line Chart":

                chart_data = (
                    chart_data.groupby(
                        x_parameter,
                        as_index=False
                    )[y_parameter]
                    .mean()
                    .sort_values(x_parameter)
                )

                fig = px.line(
                    chart_data,
                    x=x_parameter,
                    y=y_parameter,
                    markers=True,
                    title=f"{y_parameter} Trend"
                )

            elif chart_type == "Scatter Plot":

                fig = px.scatter(
                    chart_data,
                    x=x_parameter,
                    y=y_parameter,
                    color=y_parameter,
                    title=f"{y_parameter} vs {x_parameter}"
                )

            elif chart_type == "Histogram":

                fig = px.histogram(
                    filtered,
                    x=x_parameter,
                    nbins=40,
                    title=f"Distribution of {x_parameter}"
                )

            elif chart_type == "Box Plot":

                if x_parameter in categorical_columns:

                    fig = px.box(
                        chart_data,
                        x=x_parameter,
                        y=y_parameter,
                        color=x_parameter,
                        title=f"{y_parameter} by {x_parameter}"
                    )

                else:

                    fig = px.box(
                        chart_data,
                        y=y_parameter,
                        title=f"Box Plot of {y_parameter}"
                    )

            elif chart_type == "Violin Plot":

                if x_parameter in categorical_columns:

                    fig = px.violin(
                        chart_data,
                        x=x_parameter,
                        y=y_parameter,
                        color=x_parameter,
                        box=True,
                        title=f"Violin Plot of {y_parameter}"
                    )

                else:

                    fig = px.violin(
                        chart_data,
                        y=y_parameter,
                        box=True,
                        title=f"Violin Plot of {y_parameter}"
                    )

            elif chart_type == "Area Chart":

                chart_data = (
                    chart_data.groupby(
                        x_parameter,
                        as_index=False
                    )[y_parameter]
                    .mean()
                    .sort_values(x_parameter)
                )

                fig = px.area(
                    chart_data,
                    x=x_parameter,
                    y=y_parameter,
                    title=f"{y_parameter} Area Chart"
                )

            else:

                if x_parameter in categorical_columns:

                    pie_data = (
                        filtered[x_parameter]
                        .value_counts()
                        .head(12)
                        .reset_index()
                    )

                    pie_data.columns = [
                        x_parameter,
                        "Count"
                    ]

                    fig = px.pie(
                        pie_data,
                        names=x_parameter,
                        values="Count",
                        hole=0.45,
                        title=f"{x_parameter} Distribution"
                    )

                else:

                    st.warning(
                        "For Pie Chart, select a categorical X-axis parameter."
                    )

                    fig = None

            if fig is not None:

                show_chart(fig, height=500)

        except Exception as e:

            st.error(f"Unable to generate chart: {e}")

# =====================================================
# 15. DATA PREVIEW
# =====================================================

st.markdown("---")
st.markdown("## 🔍 Dataset Preview")

with st.expander("View Filtered Airbnb Data"):

    st.dataframe(
        filtered.head(1000),
        use_container_width=True
    )

    st.write("Total filtered rows:", len(filtered))

# =====================================================
# 16. DOWNLOAD CSV
# =====================================================

st.markdown("---")

csv = filtered.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="⬇️ Download Filtered Airbnb Dataset",
    data=csv,
    file_name="Airbnb_Explorer_Data.csv",
    mime="text/csv"
)

# =====================================================
# 17. FOOTER
# =====================================================

st.markdown("---")

st.markdown("""
<div style="text-align:center;padding:20px;">
    <h3>🏡 AIRBNB EXPLORER PRO</h3>
    <p>Designed with Python | Streamlit | Pandas | Plotly</p>
    <p>✨ Explore Data • Discover Insights • Make Better Decisions</p>
</div>
""", unsafe_allow_html=True)
