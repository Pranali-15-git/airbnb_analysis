
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Airbnb Analytics Dashboard",
    page_icon="🏡",
    layout="wide"
)

# --------------------------------------------------
# ATTRACTIVE BACKGROUND AND CSS
# --------------------------------------------------

st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg,
        #17153B 0%,
        #2E236C 35%,
        #493B91 65%,
        #A367B1 100%);
    color: white;
}

header {
    background: transparent !important;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}

h1, h2, h3, p, label {
    color: white !important;
}

.main-title {
    text-align: center;
    font-size: 42px;
    font-weight: 800;
    color: white;
    padding: 15px;
}

.sub-title {
    text-align: center;
    font-size: 17px;
    color: #E5D9F2;
    margin-bottom: 30px;
}

.metric-card {
    background: linear-gradient(135deg, #FF6B9A, #845EC2);
    padding: 22px;
    border-radius: 18px;
    text-align: center;
    box-shadow: 0px 5px 20px rgba(0,0,0,0.25);
    border: 1px solid rgba(255,255,255,0.3);
}

.metric-card h4 {
    color: white;
    font-size: 15px;
    margin-bottom: 10px;
}

.metric-card h2 {
    color: white;
    font-size: 27px;
    margin: 0;
}

.section-box {
    background: rgba(255,255,255,0.12);
    padding: 20px;
    border-radius: 16px;
    border: 1px solid rgba(255,255,255,0.2);
    margin-bottom: 20px;
}

div[data-testid="stFileUploader"] {
    background: rgba(255,255,255,0.12);
    padding: 20px;
    border-radius: 15px;
}

.stSelectbox div[data-baseweb="select"] {
    background-color: white;
    border-radius: 10px;
}

.stDownloadButton button {
    background: linear-gradient(90deg,#FF6B9A,#845EC2);
    color: white;
    border-radius: 10px;
    border: none;
    font-weight: bold;
}

.stDownloadButton button:hover {
    background: #FF477E;
    color: white;
}

div[data-testid="stDataFrame"] {
    background: white;
    border-radius: 12px;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# TITLE
# --------------------------------------------------

st.markdown("""
<div class="main-title">
    🏡 AIRBNB DATA ANALYTICS DASHBOARD
</div>
<div class="sub-title">
    Explore Listings | Pricing | Hosts | Availability | Reviews
</div>
""", unsafe_allow_html=True)


# --------------------------------------------------
# CSV UPLOAD
# --------------------------------------------------

st.markdown("### 📂 Upload Your Airbnb Dataset")

uploaded_file = st.file_uploader(
    "Choose your Airbnb CSV file (35 MB supported)",
    type=["csv"]
)

if uploaded_file is None:
    st.info("👆 Please upload your Airbnb_Open_Data.csv file to view the dashboard.")
    st.stop()


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

@st.cache_data(show_spinner="Loading and preparing your dataset...")
def load_data(file):
    data = pd.read_csv(file, low_memory=False)

    data.columns = data.columns.str.strip()

    # Standardize column names
    rename_columns = {
        'host id': 'host_id',
        'host name': 'host_name',
        'neighbourhood group': 'neighbourhood_group',
        'room type': 'room_type',
        'Construction year': 'Construction_year',
        'service fee': 'service_fee',
        'minimum nights': 'minimum_nights',
        'number of reviews': 'number_of_reviews',
        'last review': 'last_review',
        'reviews per month': 'reviews_per_month',
        'review rate number': 'review_rate_number',
        'calculated host listings count': 'calculated_host_listings_count',
        'availability 365': 'availability_365'
    }

    data = data.rename(columns=rename_columns)

    # Remove unnecessary columns
    drop_columns = [
        'id', 'lat', 'long', 'country code', 'house_rules'
    ]

    data = data.drop(
        columns=[c for c in drop_columns if c in data.columns],
        errors='ignore'
    )

    # Correct neighbourhood names
    if 'neighbourhood_group' in data.columns:
        data['neighbourhood_group'] = (
            data['neighbourhood_group']
            .replace({
                'brookln': 'Brooklyn',
                'manhatan': 'Manhattan'
            })
        )

    # Clean numerical columns
    numeric_columns = [
        'price', 'service_fee', 'Construction_year',
        'minimum_nights', 'number_of_reviews',
        'reviews_per_month', 'review_rate_number',
        'calculated_host_listings_count',
        'availability_365'
    ]

    for col in numeric_columns:
        if col in data.columns:
            data[col] = pd.to_numeric(
                data[col].astype(str)
                .str.replace(r'[$,]', '', regex=True)
                .str.replace(r'\.', '', regex=False)
                if col == 'Construction_year'
                else data[col].astype(str).str.replace(r'[$,]', '', regex=True),
                errors='coerce'
            )

    # Fill missing text values
    text_columns = data.select_dtypes(
        include=['object', 'string']
    ).columns

    for col in text_columns:
        data[col] = data[col].fillna('Unknown')

    # Fill numeric missing values with median
    for col in data.select_dtypes(include=np.number).columns:
        median_value = data[col].median()
        if pd.notna(median_value):
            data[col] = data[col].fillna(median_value)

    # Convert review date
    if 'last_review' in data.columns:
        data['last_review'] = pd.to_datetime(
            data['last_review'],
            errors='coerce'
        )

        data['Year'] = data['last_review'].dt.year
        data['Month'] = data['last_review'].dt.month

    return data


try:
    df = load_data(uploaded_file)
except Exception as e:
    st.error(f"Unable to load CSV: {e}")
    st.stop()


# --------------------------------------------------
# SUCCESS MESSAGE
# --------------------------------------------------

st.success(
    f"✅ Dataset loaded successfully! "
    f"{df.shape[0]:,} Rows and {df.shape[1]} Columns"
)


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def has_cols(*cols):
    return all(col in df.columns for col in cols)


def chart_layout(fig, height=420):
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(255,255,255,0.96)",
        plot_bgcolor="rgba(255,255,255,0.96)",
        font=dict(color="#25204A", size=12),
        title_font=dict(size=18, color="#493B91"),
        margin=dict(l=30, r=30, t=65, b=40),
        legend_title_text=""
    )
    return fig


def show_chart(fig):
    st.plotly_chart(
        chart_layout(fig),
        use_container_width=True
    )


# --------------------------------------------------
# KPI CARDS
# --------------------------------------------------

st.markdown("## 📊 Dashboard Overview")

total_listings = len(df)

avg_price = (
    df['price'].mean()
    if 'price' in df.columns else 0
)

avg_availability = (
    df['availability_365'].mean()
    if 'availability_365' in df.columns else 0
)

if 'host_id' in df.columns:
    total_hosts = df['host_id'].nunique()
elif 'host_name' in df.columns:
    total_hosts = df['host_name'].nunique()
else:
    total_hosts = 0

total_reviews = (
    df['number_of_reviews'].sum()
    if 'number_of_reviews' in df.columns else 0
)

c1, c2, c3, c4, c5 = st.columns(5)

metrics = [
    (c1, "🏠 Total Listings", f"{total_listings:,}"),
    (c2, "💰 Average Price", f"${avg_price:,.2f}"),
    (c3, "📅 Avg Availability", f"{avg_availability:,.1f} Days"),
    (c4, "👥 Total Hosts", f"{total_hosts:,}"),
    (c5, "⭐ Total Reviews", f"{total_reviews:,.0f}")
]

for col, label, value in metrics:
    with col:
        st.markdown(f"""
        <div class="metric-card">
            <h4>{label}</h4>
            <h2>{value}</h2>
        </div>
        """, unsafe_allow_html=True)


st.divider()


# --------------------------------------------------
# FILTERS - NO SIDEBAR
# --------------------------------------------------

st.markdown("## 🎛️ Select Dashboard Parameters")

f1, f2, f3 = st.columns(3)

filtered_df = df.copy()

with f1:
    if 'neighbourhood_group' in df.columns:
        neighbourhood_options = sorted(
            df['neighbourhood_group'].dropna().astype(str).unique()
        )

        selected_neighbourhood = st.selectbox(
            "📍 Select Neighbourhood",
            ["All"] + neighbourhood_options
        )

        if selected_neighbourhood != "All":
            filtered_df = filtered_df[
                filtered_df['neighbourhood_group'].astype(str)
                == selected_neighbourhood
            ]

with f2:
    if 'room_type' in df.columns:
        room_options = sorted(
            df['room_type'].dropna().astype(str).unique()
        )

        selected_room = st.selectbox(
            "🛏️ Select Room Type",
            ["All"] + room_options
        )

        if selected_room != "All":
            filtered_df = filtered_df[
                filtered_df['room_type'].astype(str) == selected_room
            ]

with f3:
    if 'host_identity_verified' in df.columns:
        host_options = sorted(
            df['host_identity_verified'].dropna().astype(str).unique()
        )

        selected_host = st.selectbox(
            "👤 Host Verification",
            ["All"] + host_options
        )

        if selected_host != "All":
            filtered_df = filtered_df[
                filtered_df['host_identity_verified'].astype(str)
                == selected_host
            ]


st.info(f"Showing {len(filtered_df):,} listings after filtering.")


# --------------------------------------------------
# ANALYSIS DROPDOWN
# --------------------------------------------------

st.markdown("## 📈 Explore Data Analysis")

analysis = st.selectbox(
    "Select Analysis Category",
    [
        "Location & Listings Analysis",
        "Pricing Analysis",
        "Availability Analysis",
        "Host Analysis",
        "Customer Preferences",
        "Anomaly Detection",
        "Reviews & Ratings Analysis",
        "Complete Data Overview"
    ]
)

graph_type = st.selectbox(
    "Select Graph Type",
    [
        "Bar Chart",
        "Line Chart",
        "Pie Chart",
        "Scatter Plot",
        "Histogram",
        "Box Plot"
    ]
)

# --------------------------------------------------
# LOCATION & LISTINGS ANALYSIS
# --------------------------------------------------

if analysis == "Location & Listings Analysis":

    st.markdown("### 📍 Location & Listings Analysis")

    if has_cols('neighbourhood_group'):

        a, b = st.columns(2)

        with a:
            counts = filtered_df['neighbourhood_group'].value_counts()

            fig = px.bar(
                x=counts.index,
                y=counts.values,
                color=counts.index,
                title="Listings Across Neighbourhood Groups",
                labels={'x': 'Neighbourhood', 'y': 'Listings'},
                color_discrete_sequence=px.colors.qualitative.Bold
            )
            show_chart(fig)

        with b:
            if has_cols('neighbourhood', 'price'):
                top = (
                    filtered_df.groupby('neighbourhood')['price']
                    .mean().nlargest(10).reset_index()
                )

                fig = px.bar(
                    top,
                    x='neighbourhood',
                    y='price',
                    color='price',
                    title="Top 10 Neighbourhoods by Average Price",
                    color_continuous_scale='Sunset'
                )
                show_chart(fig)

    if has_cols('neighbourhood_group', 'room_type'):
        room_data = (
            filtered_df.groupby(
                ['neighbourhood_group', 'room_type']
            ).size().reset_index(name='Listings')
        )

        fig = px.bar(
            room_data,
            x='neighbourhood_group',
            y='Listings',
            color='room_type',
            barmode='group',
            title="Room Type by Neighbourhood"
        )
        show_chart(fig)


# --------------------------------------------------
# PRICING ANALYSIS
# --------------------------------------------------

elif analysis == "Pricing Analysis":

    st.markdown("### 💰 Pricing Analysis")

    if has_cols('price', 'neighbourhood_group'):

        a, b = st.columns(2)

        with a:
            price_data = (
                filtered_df.groupby('neighbourhood_group')['price']
                .mean().reset_index()
            )

            fig = px.bar(
                price_data,
                x='neighbourhood_group',
                y='price',
                color='price',
                title="Average Price by Neighbourhood",
                color_continuous_scale='Plasma'
            )
            show_chart(fig)

        with b:
            fig = px.histogram(
                filtered_df,
                x='price',
                nbins=40,
                title="Price Distribution",
                color_discrete_sequence=['#FF6B9A']
            )
            show_chart(fig)

    if has_cols('room_type', 'price'):

        room_price = (
            filtered_df.groupby('room_type')['price']
            .mean().reset_index()
        )

        fig = px.bar(
            room_price,
            x='room_type',
            y='price',
            color='room_type',
            title="Average Price by Room Type",
            color_discrete_sequence=px.colors.qualitative.Vivid
        )
        show_chart(fig)

    if has_cols('price', 'service_fee'):
        fig = px.scatter(
            filtered_df.sample(
                min(5000, len(filtered_df)),
                random_state=42
            ),
            x='price',
            y='service_fee',
            color='room_type' if 'room_type' in filtered_df.columns else None,
            title="Price vs Service Fee"
        )
        show_chart(fig)


# --------------------------------------------------
# AVAILABILITY ANALYSIS
# --------------------------------------------------

elif analysis == "Availability Analysis":

    st.markdown("### 📅 Availability Analysis")

    if has_cols('availability_365'):

        a, b = st.columns(2)

        with a:
            fig = px.histogram(
                filtered_df,
                x='availability_365',
                nbins=30,
                title="Availability Distribution",
                color_discrete_sequence=['#00C9A7']
            )
            show_chart(fig)

        with b:
            fig = px.box(
                filtered_df,
                y='availability_365',
                title="Availability Box Plot",
                color_discrete_sequence=['#845EC2']
            )
            show_chart(fig)

    if has_cols('Year', 'availability_365'):
        yearly = (
            filtered_df.groupby('Year')['availability_365']
            .mean().reset_index()
        )

        fig = px.line(
            yearly,
            x='Year',
            y='availability_365',
            markers=True,
            title="Average Availability Over the Year"
        )
        show_chart(fig)

    if has_cols('Month', 'availability_365'):
        monthly = (
            filtered_df.groupby('Month')['availability_365']
            .mean().reset_index()
        )

        fig = px.line(
            monthly,
            x='Month',
            y='availability_365',
            markers=True,
            title="Monthly Availability Trends"
        )
        show_chart(fig)


# --------------------------------------------------
# HOST ANALYSIS
# --------------------------------------------------

elif analysis == "Host Analysis":

    st.markdown("### 👥 Host Analysis")

    a, b = st.columns(2)

    with a:
        if 'host_name' in filtered_df.columns:
            top_hosts = filtered_df['host_name'].value_counts().nlargest(10)

            fig = px.bar(
                x=top_hosts.index,
                y=top_hosts.values,
                title="Top 10 Hosts by Listings",
                color=top_hosts.values,
                color_continuous_scale='Turbo',
                labels={'x': 'Host', 'y': 'Listings'}
            )
            fig.update_xaxes(tickangle=45)
            show_chart(fig)

    with b:
        if has_cols('host_identity_verified', 'review_rate_number'):
            host_rating = (
                filtered_df.groupby('host_identity_verified')
                ['review_rate_number'].mean().reset_index()
            )

            fig = px.bar(
                host_rating,
                x='host_identity_verified',
                y='review_rate_number',
                color='host_identity_verified',
                title="Verified Hosts vs Average Rating"
            )
            show_chart(fig)

    if has_cols('host_name', 'number_of_reviews'):
        reviews = (
            filtered_df.groupby('host_name')['number_of_reviews']
            .sum().nlargest(10).reset_index()
        )

        fig = px.bar(
            reviews,
            x='host_name',
            y='number_of_reviews',
            color='number_of_reviews',
            title="Top 10 Hosts by Reviews",
            color_continuous_scale='Magma'
        )
        fig.update_xaxes(tickangle=45)
        show_chart(fig)

    if has_cols('room_type', 'number_of_reviews'):
        room_reviews = (
            filtered_df.groupby('room_type')['number_of_reviews']
            .mean().reset_index()
        )

        fig = px.bar(
            room_reviews,
            x='room_type',
            y='number_of_reviews',
            color='room_type',
            title="Average Reviews by Room Type"
        )
        show_chart(fig)


# --------------------------------------------------
# CUSTOMER PREFERENCES
# --------------------------------------------------

elif analysis == "Customer Preferences":

    st.markdown("### ❤️ Customer Preferences")

    a, b = st.columns(2)

    with a:
        if 'room_type' in filtered_df.columns:
            room_counts = filtered_df['room_type'].value_counts()

            fig = px.pie(
                values=room_counts.values,
                names=room_counts.index,
                title="Most Popular Room Types",
                hole=0.4
            )
            show_chart(fig)

    with b:
        if has_cols('neighbourhood', 'number_of_reviews'):
            popular = (
                filtered_df.groupby('neighbourhood')
                ['number_of_reviews'].sum()
                .nlargest(10).reset_index()
            )

            fig = px.bar(
                popular,
                x='neighbourhood',
                y='number_of_reviews',
                color='number_of_reviews',
                title="Top 10 Neighbourhoods by Reviews"
            )
            fig.update_xaxes(tickangle=45)
            show_chart(fig)

    if has_cols('minimum_nights', 'number_of_reviews'):
        fig = px.scatter(
            filtered_df.sample(
                min(5000, len(filtered_df)),
                random_state=42
            ),
            x='minimum_nights',
            y='number_of_reviews',
            title="Minimum Nights vs Reviews",
            color='room_type' if 'room_type' in filtered_df.columns else None
        )
        show_chart(fig)


# --------------------------------------------------
# ANOMALY DETECTION
# --------------------------------------------------

elif analysis == "Anomaly Detection":

    st.markdown("### 🔍 Anomaly Detection & Outliers")

    if 'price' in filtered_df.columns:

        a, b = st.columns(2)

        with a:
            fig = px.box(
                filtered_df,
                y='price',
                title="Price Outlier Detection",
                color_discrete_sequence=['#FF6B9A']
            )
            show_chart(fig)

        with b:
            fig = px.histogram(
                filtered_df,
                x='price',
                nbins=50,
                title="Price Distribution"
            )
            show_chart(fig)

    if has_cols('neighbourhood', 'price'):
        high_price = (
            filtered_df.groupby('neighbourhood')['price']
            .mean().nlargest(10).reset_index()
        )

        fig = px.bar(
            high_price,
            x='neighbourhood',
            y='price',
            color='price',
            title="Highest Priced Neighbourhoods"
        )
        fig.update_xaxes(tickangle=45)
        show_chart(fig)


# --------------------------------------------------
# REVIEWS & RATINGS
# --------------------------------------------------

elif analysis == "Reviews & Ratings Analysis":

    st.markdown("### ⭐ Reviews & Ratings Analysis")

    a, b = st.columns(2)

    with a:
        if has_cols('neighbourhood', 'number_of_reviews'):
            review_data = (
                filtered_df.groupby('neighbourhood')
                ['number_of_reviews'].mean()
                .nlargest(10).reset_index()
            )

            fig = px.bar(
                review_data,
                x='neighbourhood',
                y='number_of_reviews',
                color='number_of_reviews',
                title="Average Reviews by Neighbourhood"
            )
            fig.update_xaxes(tickangle=45)
            show_chart(fig)

    with b:
        if has_cols('neighbourhood', 'review_rate_number'):
            rating_data = (
                filtered_df.groupby('neighbourhood')
                ['review_rate_number'].mean()
                .nlargest(10).reset_index()
            )

            fig = px.bar(
                rating_data,
                x='neighbourhood',
                y='review_rate_number',
                color='review_rate_number',
                title="Top Neighbourhoods by Rating"
            )
            fig.update_xaxes(tickangle=45)
            show_chart(fig)

    if has_cols('price', 'number_of_reviews'):
        fig = px.scatter(
            filtered_df.sample(
                min(5000, len(filtered_df)),
                random_state=42
            ),
            x='price',
            y='number_of_reviews',
            color='room_type' if 'room_type' in filtered_df.columns else None,
            title="Price vs Number of Reviews"
        )
        show_chart(fig)

    if has_cols('price', 'service_fee', 'number_of_reviews',
                'availability_365'):
        corr_cols = [
            'price', 'service_fee',
            'number_of_reviews', 'availability_365'
        ]

        corr = filtered_df[corr_cols].corr()

        fig = px.imshow(
            corr,
            text_auto='.2f',
            color_continuous_scale='RdBu_r',
            title="Correlation Heatmap"
        )
        show_chart(fig)


# --------------------------------------------------
# COMPLETE DATA OVERVIEW
# --------------------------------------------------

elif analysis == "Complete Data Overview":

    st.markdown("### 📊 Complete Data Overview")

    numeric_cols = filtered_df.select_dtypes(
        include=np.number
    ).columns.tolist()

    if numeric_cols:
        selected_column = st.selectbox(
            "Select Numerical Parameter",
            numeric_cols
        )

        a, b = st.columns(2)

        with a:
            fig = px.histogram(
                filtered_df,
                x=selected_column,
                title=f"{selected_column} Distribution",
                color_discrete_sequence=['#FF6B9A']
            )
            show_chart(fig)

        with b:
            fig = px.box(
                filtered_df,
                y=selected_column,
                title=f"{selected_column} Box Plot",
                color_discrete_sequence=['#00C9A7']
            )
            show_chart(fig)

    st.markdown("### 📋 Dataset Information")

    st.write("Rows:", f"{filtered_df.shape[0]:,}")
    st.write("Columns:", filtered_df.shape[1])

    st.markdown("### Missing Values")

    missing = filtered_df.isnull().sum()

    st.dataframe(
        missing[missing > 0].rename("Missing Values"),
        use_container_width=True
    )


# --------------------------------------------------
# GRAPH TYPE PREVIEW / CUSTOM GRAPH
# --------------------------------------------------

st.divider()

st.markdown("## 🎨 Custom Visualization")

available_numeric = filtered_df.select_dtypes(
    include=np.number
).columns.tolist()

available_columns = filtered_df.columns.tolist()

if len(available_columns) >= 2:

    x_col = st.selectbox(
        "Select X-axis Parameter",
        available_columns,
        key="custom_x"
    )

    y_options = [
        c for c in available_numeric if c != x_col
    ]

    if y_options:
        y_col = st.selectbox(
            "Select Y-axis Parameter",
            y_options,
            key="custom_y"
        )

        color_col = st.selectbox(
            "Select Color Parameter",
            ["None"] + available_columns,
            key="custom_color"
        )

        chart_sample = filtered_df.sample(
            min(5000, len(filtered_df)),
            random_state=42
        )

        color_value = None if color_col == "None" else color_col

        if graph_type == "Bar Chart":
            fig = px.bar(
                chart_sample,
                x=x_col,
                y=y_col,
                color=color_value,
                title=f"{y_col} by {x_col}"
            )

        elif graph_type == "Line Chart":
            fig = px.line(
                chart_sample.sort_values(x_col),
                x=x_col,
                y=y_col,
                color=color_value,
                title=f"{y_col} Trend"
            )

        elif graph_type == "Pie Chart":
            pie_data = (
                chart_sample.groupby(x_col)[y_col]
                .sum().reset_index()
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


# --------------------------------------------------
# DATA TABLE
# --------------------------------------------------

st.divider()

st.markdown("## 📋 Airbnb Dataset")

st.dataframe(
    filtered_df.head(1000),
    use_container_width=True,
    height=400
)

st.caption(
    "Showing the first 1,000 rows for a smoother dashboard experience."
)


# --------------------------------------------------
# DOWNLOAD FILTERED DATA
# --------------------------------------------------

st.markdown("### 📥 Download Filtered Dataset")

csv_data = filtered_df.to_csv(
    index=False
).encode('utf-8')

st.download_button(
    label="⬇️ Download Filtered Data CSV",
    data=csv_data,
    file_name="Airbnb_Filtered_Data.csv",
    mime="text/csv"
)


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown("""
<br>
<div style="
    background:rgba(255,255,255,0.12);
    padding:20px;
    border-radius:15px;
    text-align:center;
    color:white;">
    <h3>🏡 Airbnb Data Analytics Project</h3>
    <p>Python | Pandas | Streamlit | Plotly</p>
    <p>Interactive Data Analytics Dashboard</p>
</div>
""", unsafe_allow_html=True)
