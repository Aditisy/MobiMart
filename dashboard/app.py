import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path


# ============================================
# PAGE CONFIGURATION
# ============================================

st.set_page_config(
    page_title="MobiMart Inventory Intelligence",
    page_icon="📱",
    layout="wide"
)


# ============================================
# LOAD DATA
# ============================================

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

stores = pd.read_csv(
    DATA_DIR / "stores.csv"
)

products = pd.read_csv(
    DATA_DIR / "products.csv"
)

sales = pd.read_csv(
    DATA_DIR / "sales_history.csv"
)

allocation = pd.read_csv(
    DATA_DIR / "final_monday_allocation.csv"
)


# ============================================
# LOAD BASELINE COMPARISON
# ============================================

baseline_path = DATA_DIR / "baseline_comparison.csv"

if baseline_path.exists():
    baseline = pd.read_csv(baseline_path)
else:
    baseline = pd.DataFrame()


# ============================================
# PRODUCT LIFECYCLE / EOL DATA
# ============================================

eol_data = products.copy()

if "successor_date" in eol_data.columns:

    eol_data["successor_date"] = pd.to_datetime(
        eol_data["successor_date"],
        errors="coerce"
    )

    latest_date = pd.Timestamp("2026-07-31")

    eol_data["days_to_successor"] = (
        eol_data["successor_date"]
        - latest_date
    ).dt.days

    eol_data["eol_risk"] = "Low"

    eol_data.loc[
        eol_data["days_to_successor"] <= 90,
        "eol_risk"
    ] = "Medium"

    eol_data.loc[
        eol_data["days_to_successor"] <= 30,
        "eol_risk"
    ] = "High"

else:

    eol_data["days_to_successor"] = 999
    eol_data["eol_risk"] = "Low"


# ============================================
# TITLE
# ============================================

st.title("📱 MobiMart Inventory Intelligence")

st.markdown(
    """
    ### Weekly Inventory Allocation & Demand Intelligence

    This dashboard helps MobiMart decide:

    - What phones should be allocated?
    - Which stores need stock?
    - How much inventory capital is being used?
    - Which products are approaching end-of-life?
    - How does the smart allocation compare with a naive baseline?
    """
)


# ============================================
# KPI CALCULATIONS
# ============================================

total_stores = stores["store_id"].nunique()

total_products = products["product_id"].nunique()

total_sales_units = sales["units_sold"].sum()

allocation_units = allocation[
    "recommended_units"
].sum()

allocation_value = allocation[
    "allocation_value"
].sum()


# ₹4 crore inventory allocation limit
BUDGET = 4_00_00_000

budget_remaining = BUDGET - allocation_value

budget_used_pct = (
    allocation_value / BUDGET
) * 100


# ============================================
# KPI CARDS
# ============================================

st.subheader("📊 MobiMart Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Stores",
    f"{total_stores}"
)

col2.metric(
    "Phone Models",
    f"{total_products}"
)

col3.metric(
    "Historical Units Sold",
    f"{total_sales_units:,.0f}"
)

col4.metric(
    "Monday Allocation",
    f"₹{allocation_value:,.0f}"
)


# ============================================
# BUDGET STATUS
# ============================================

st.subheader("💰 Inventory Capital")

budget_col1, budget_col2, budget_col3 = st.columns(3)

budget_col1.metric(
    "₹4 Crore Budget",
    f"₹{BUDGET:,.0f}"
)

budget_col2.metric(
    "Allocation Value",
    f"₹{allocation_value:,.0f}"
)

budget_col3.metric(
    "Budget Used",
    f"{budget_used_pct:.2f}%"
)

if allocation_value <= BUDGET:

    st.success(
        f"✅ Allocation is within the ₹4 crore limit. "
        f"Remaining budget: ₹{budget_remaining:,.0f}"
    )

else:

    st.error(
        f"⚠️ Allocation exceeds the ₹4 crore limit by "
        f"₹{abs(budget_remaining):,.0f}"
    )


# ============================================
# CITY FILTER
# ============================================

st.subheader("🔎 Allocation Recommendations")

selected_city = st.selectbox(
    "Select City",
    ["All"] + sorted(
        allocation["city"]
        .dropna()
        .unique()
        .tolist()
    )
)

if selected_city != "All":

    filtered_allocation = allocation[
        allocation["city"] == selected_city
    ].copy()

else:

    filtered_allocation = allocation.copy()


# ============================================
# ALLOCATION TABLE
# ============================================

st.markdown("### 🏪 Monday Store Allocation")

st.dataframe(
    filtered_allocation[
        [
            "store_name",
            "city",
            "store_type",
            "model_name",
            "category",
            "recommended_units",
            "price",
            "allocation_value",
            "priority_score"
        ]
    ].sort_values(
        "allocation_value",
        ascending=False
    ),
    use_container_width=True,
    hide_index=True
)


# ============================================
# ALLOCATION BY CITY
# ============================================

st.subheader("💰 Allocation Value by City")

city_allocation = (
    allocation
    .groupby("city")["allocation_value"]
    .sum()
    .reset_index()
    .sort_values(
        "allocation_value",
        ascending=False
    )
)

fig_city = px.bar(
    city_allocation,
    x="city",
    y="allocation_value",
    title="Monday Allocation Value by City",
    labels={
        "city": "City",
        "allocation_value": "Allocation Value (₹)"
    }
)

st.plotly_chart(
    fig_city,
    use_container_width=True
)


# ============================================
# ALLOCATION BY CATEGORY
# ============================================

st.subheader("📱 Allocation by Phone Category")

category_allocation = (
    allocation
    .groupby("category")["allocation_value"]
    .sum()
    .reset_index()
)

fig_category = px.pie(
    category_allocation,
    names="category",
    values="allocation_value",
    title="Allocation Value by Phone Category"
)

st.plotly_chart(
    fig_category,
    use_container_width=True
)


# ============================================
# TOP PRIORITY RECOMMENDATIONS
# ============================================

st.subheader("⭐ Highest Priority Recommendations")

top_recommendations = allocation.sort_values(
    "priority_score",
    ascending=False
).head(10)

st.dataframe(
    top_recommendations[
        [
            "store_name",
            "model_name",
            "category",
            "recommended_units",
            "allocation_value",
            "priority_score"
        ]
    ],
    use_container_width=True,
    hide_index=True
)


# ============================================
# END-OF-LIFE MANAGEMENT
# ============================================

st.subheader("⚠️ End-of-Life Inventory")

eol_view = allocation.merge(
    eol_data[
        [
            "product_id",
            "days_to_successor",
            "eol_risk"
        ]
    ],
    on="product_id",
    how="left"
)

# Default action
eol_view["action"] = "Hold"

# Medium risk
eol_view.loc[
    eol_view["eol_risk"] == "Medium",
    "action"
] = "Transfer"

# High risk
eol_view.loc[
    eol_view["eol_risk"] == "High",
    "action"
] = "Markdown"


# Only display products with EOL risk
eol_view = eol_view[
    eol_view["eol_risk"] != "Low"
].copy()


if len(eol_view) > 0:

    st.warning(
        f"⚠️ {len(eol_view)} allocation records "
        "involve products approaching successor launch."
    )

    st.dataframe(
        eol_view[
            [
                "store_name",
                "model_name",
                "category",
                "days_to_successor",
                "eol_risk",
                "action",
                "recommended_units",
                "allocation_value"
            ]
        ].sort_values(
            "days_to_successor"
        ),
        use_container_width=True,
        hide_index=True
    )

else:

    st.success(
        "✅ No products currently classified as medium/high EOL risk."
    )


# ============================================
# EOL RISK SUMMARY
# ============================================

st.subheader("📦 EOL Risk Summary")

eol_summary = (
    eol_data["eol_risk"]
    .value_counts()
    .reset_index()
)

eol_summary.columns = [
    "Risk Level",
    "Products"
]

fig_eol = px.bar(
    eol_summary,
    x="Risk Level",
    y="Products",
    title="Products by EOL Risk Level",
    labels={
        "Risk Level": "Risk Level",
        "Products": "Number of Products"
    }
)

st.plotly_chart(
    fig_eol,
    use_container_width=True
)


# ============================================
# SMART VS NAIVE BASELINE
# ============================================

st.subheader("⚔️ Smart Allocation vs Naive Baseline")

if not baseline.empty:

    # Display comparison table
    st.dataframe(
        baseline,
        use_container_width=True,
        hide_index=True
    )

    # Allocation value comparison
    fig_baseline_value = px.bar(
        baseline,
        x="method",
        y="allocation_value",
        title="Allocation Value: Smart vs Naive",
        labels={
            "method": "Method",
            "allocation_value": "Allocation Value (₹)"
        },
        text_auto=".2s"
    )

    st.plotly_chart(
        fig_baseline_value,
        use_container_width=True
    )

    # Units comparison
    fig_baseline_units = px.bar(
        baseline,
        x="method",
        y="allocated_units",
        title="Allocated Units: Smart vs Naive",
        labels={
            "method": "Method",
            "allocated_units": "Allocated Units"
        },
        text_auto=True
    )

    st.plotly_chart(
        fig_baseline_units,
        use_container_width=True
    )

else:

    st.warning(
        "Baseline comparison data is not available yet."
    )

    st.info(
        "Run the baseline comparison cell in "
        "01_data_analysis.ipynb first."
    )


# ============================================
# BUSINESS SUMMARY
# ============================================

st.subheader("🧠 Decision Summary")

summary_col1, summary_col2 = st.columns(2)

with summary_col1:

    st.markdown(
        f"""
        **Current Monday Decision**

        - Stores covered: **{total_stores}**
        - Phone models: **{total_products}**
        - Units recommended: **{allocation_units:,.0f}**
        - Allocation value: **₹{allocation_value:,.0f}**
        - Budget utilization: **{budget_used_pct:.2f}%**
        """
    )


with summary_col2:

    if not eol_view.empty:

        high_risk_count = (
            eol_view["eol_risk"]
            .eq("High")
            .sum()
        )

        medium_risk_count = (
            eol_view["eol_risk"]
            .eq("Medium")
            .sum()
        )

        st.markdown(
            f"""
            **End-of-Life Watchlist**

            - High-risk records: **{high_risk_count}**
            - Medium-risk records: **{medium_risk_count}**
            - High risk → **Markdown**
            - Medium risk → **Transfer**
            - Low risk → **Hold**
            """
        )

    else:

        st.markdown(
            """
            **End-of-Life Watchlist**

            No medium/high-risk products detected.
            """
        )


# ============================================
# FOOTER
# ============================================

st.divider()

st.success(
    "✅ MobiMart Inventory Intelligence Dashboard loaded successfully."
)

st.caption(
    "Synthetic data generated for the MobiMart inventory optimization assessment."
)