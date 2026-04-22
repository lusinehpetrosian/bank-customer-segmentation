import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(
    page_title="Bank Customer Segmentation Dashboard",
    layout="wide",
)

# -----------------------------
# Helpers
# -----------------------------
def format_amd(value: float) -> str:
    if pd.isna(value):
        return "N/A"
    if abs(value) >= 1_000_000:
        return f"{value / 1_000_000:.2f}M AMD"
    if abs(value) >= 1_000:
        return f"{value / 1_000:.1f}K AMD"
    return f"{value:,.0f} AMD"


def format_number(value: float) -> str:
    if pd.isna(value):
        return "N/A"
    return f"{value:,.2f}"


def build_segment_notes() -> dict[int, dict[str, str]]:
    return {
        0: {
            "name": "Credit-Dependent Clients",
            "description": "Clients with moderate transaction activity and loan usage, but essentially no deposit balances.",
            "strategy": "Encourage savings products, improve relationship depth, and reduce reliance on credit-only behavior.",
        },
        1: {
            "name": "Balanced Retail Clients",
            "description": "Typical retail clients with moderate transactions, deposits, and loans across multiple services.",
            "strategy": "Cross-sell additional banking products and gradually deepen engagement.",
        },
        2: {
            "name": "High-Value Savers",
            "description": "High-income clients with very large deposit balances and relatively moderate transactional behavior.",
            "strategy": "Offer premium savings, investment, and wealth management products.",
        },
        3: {
            "name": "Risky Borrowers",
            "description": "Clients with high loan exposure and the highest overdue behavior among all clusters.",
            "strategy": "Monitor risk closely, consider restructuring options, and apply targeted credit control measures.",
        },
        4: {
            "name": "High Exposure Financial Clients",
            "description": "Clients with very large loans, high deposits, and strong overall product usage.",
            "strategy": "Provide tailored relationship management and monitor both opportunity and credit concentration.",
        },
        5: {
            "name": "Highly Active Users",
            "description": "Clients with the highest transaction counts and volumes, showing strong day-to-day engagement.",
            "strategy": "Monetize activity with premium card offers, loyalty programs, and digital product bundles.",
        },
    }


# -----------------------------
# Load data
# -----------------------------
@st.cache_data
def load_data() -> pd.DataFrame:
    return pd.read_csv("final_client_segments.csv")


df = load_data()

required_columns = [
    "cluster",
    "monthly_salary_amd",
    "txn_count",
    "txn_total_amount",
    "deposit_total_balance",
    "loan_total_amount",
    "overdue_loans",
    "product_count",
]

missing_columns = [column for column in required_columns if column not in df.columns]
if missing_columns:
    st.error(f"Missing required columns in CSV: {missing_columns}")
    st.stop()

segment_notes = build_segment_notes()

optional_numeric_columns = [
    "age",
    "tenure_days",
    "txn_avg_amount",
    "txn_recency_days",
    "deposit_count",
    "deposit_avg_balance",
    "deposit_types",
    "loan_count",
    "loan_avg_amount",
    "active_loans",
]

available_optional_columns = [column for column in optional_numeric_columns if column in df.columns]

profile_columns = [
    "monthly_salary_amd",
    "txn_count",
    "txn_total_amount",
    "deposit_total_balance",
    "loan_total_amount",
    "overdue_loans",
    "product_count",
] + available_optional_columns

cluster_profile = (
    df.groupby("cluster")[profile_columns]
    .mean()
    .round(2)
    .reset_index()
)

cluster_sizes = (
    df["cluster"]
    .value_counts()
    .sort_index()
    .rename_axis("cluster")
    .reset_index(name="client_count")
)

# -----------------------------
# Sidebar
# -----------------------------
st.sidebar.title("Dashboard Controls")

cluster_options = ["All"] + sorted(df["cluster"].dropna().unique().tolist())
selected_cluster = st.sidebar.selectbox("Select cluster", options=cluster_options)

feature_options = [
    "txn_total_amount",
    "deposit_total_balance",
    "loan_total_amount",
    "monthly_salary_amd",
    "txn_count",
    "product_count",
]
feature_options = [feature for feature in feature_options if feature in df.columns]
selected_feature = st.sidebar.selectbox("Feature for distribution chart", options=feature_options)

show_raw_data = st.sidebar.checkbox("Show raw data preview", value=True)

if selected_cluster == "All":
    filtered_df = df.copy()
else:
    filtered_df = df[df["cluster"] == selected_cluster].copy()

# -----------------------------
# Styling
# -----------------------------
st.markdown(
    """
    <style>
    .metric-card {
        background-color: #111827;
        padding: 18px;
        border-radius: 14px;
        border: 1px solid #1f2937;
    }
    .metric-title {
        font-size: 0.95rem;
        color: #9ca3af;
        margin-bottom: 4px;
    }
    .metric-value {
        font-size: 1.6rem;
        font-weight: 700;
        color: #f9fafb;
    }
    .info-box {
        background-color: #0f172a;
        padding: 16px;
        border-radius: 12px;
        border: 1px solid #1e293b;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# -----------------------------
# Title / intro
# -----------------------------
st.title("Bank Customer Segmentation Dashboard")
st.markdown(
    """
This dashboard presents the results of customer segmentation based on
demographic, transaction, deposit, and loan behavior.

It is designed to support:
- customer profiling
- targeted marketing
- relationship management
- risk-oriented decision making
"""
)

# -----------------------------
# Executive overview
# -----------------------------
st.header("Executive Overview")

total_clients = len(df)
num_clusters = df["cluster"].nunique()
avg_salary = df["monthly_salary_amd"].mean()
avg_txn_total = df["txn_total_amount"].mean()
avg_deposit_total = df["deposit_total_balance"].mean()
avg_loan_total = df["loan_total_amount"].mean()

metric_cols = st.columns(6)

metric_data = [
    ("Total Clients", f"{total_clients:,}"),
    ("Clusters", f"{num_clusters}"),
    ("Avg Salary", format_amd(avg_salary)),
    ("Avg Transaction Total", format_amd(avg_txn_total)),
    ("Avg Deposit Balance", format_amd(avg_deposit_total)),
    ("Avg Loan Total", format_amd(avg_loan_total)),
]

for column, (title, value) in zip(metric_cols, metric_data):
    column.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-title">{title}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# -----------------------------
# Cluster size + selected segment summary
# -----------------------------
left_col, right_col = st.columns([1.2, 1])

with left_col:
    st.subheader("Cluster Size Distribution")

    fig_cluster_sizes = px.bar(
        cluster_sizes,
        x="cluster",
        y="client_count",
        text="client_count",
        title="Number of Clients per Cluster",
    )
    fig_cluster_sizes.update_traces(textposition="outside")
    fig_cluster_sizes.update_layout(
        xaxis_title="Cluster",
        yaxis_title="Number of Clients",
        height=420,
    )
    st.plotly_chart(fig_cluster_sizes, width="stretch")

with right_col:
    st.subheader("Selected Segment Summary")

    if selected_cluster == "All":
        st.markdown(
            """
            <div class="info-box">
                <h4>All Segments</h4>
                <p>You are currently viewing the full customer base across all clusters.</p>
                <p>Use the sidebar filter to inspect a specific customer segment.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        cluster_id = int(selected_cluster)
        note = segment_notes.get(cluster_id, {})
        st.markdown(
            f"""
            <div class="info-box">
                <h4>Cluster {cluster_id} — {note.get("name", "Segment")}</h4>
                <p><b>Description:</b> {note.get("description", "No description available.")}</p>
                <p><b>Suggested Action:</b> {note.get("strategy", "No strategy available.")}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

# -----------------------------
# Cluster profile table
# -----------------------------
st.header("Cluster Characteristics")

display_profile = cluster_profile.copy()

money_columns = [
    "monthly_salary_amd",
    "txn_total_amount",
    "deposit_total_balance",
    "loan_total_amount",
    "txn_avg_amount",
    "deposit_avg_balance",
    "loan_avg_amount",
]

for column in money_columns:
    if column in display_profile.columns:
        display_profile[column] = display_profile[column].apply(format_amd)

for column in display_profile.columns:
    if column not in ["cluster"] + money_columns:
        display_profile[column] = display_profile[column].apply(
            lambda value: format_number(value) if isinstance(value, (int, float)) else value
        )

st.dataframe(display_profile, width="stretch")

# -----------------------------
# Normalized heatmap
# -----------------------------
st.subheader("Normalized Cluster Profile Heatmap")

heatmap_features = [
    "monthly_salary_amd",
    "txn_count",
    "txn_total_amount",
    "deposit_total_balance",
    "loan_total_amount",
    "overdue_loans",
    "product_count",
]
heatmap_features = [feature for feature in heatmap_features if feature in cluster_profile.columns]

heatmap_data = cluster_profile.set_index("cluster")[heatmap_features].copy()

normalized_heatmap = heatmap_data.copy()
for column in normalized_heatmap.columns:
    column_min = normalized_heatmap[column].min()
    column_max = normalized_heatmap[column].max()
    if column_max > column_min:
        normalized_heatmap[column] = (normalized_heatmap[column] - column_min) / (column_max - column_min)
    else:
        normalized_heatmap[column] = 0.0

fig_heatmap = px.imshow(
    normalized_heatmap.T,
    aspect="auto",
    color_continuous_scale="RdBu_r",
    origin="lower",
    labels={"x": "Cluster", "y": "Feature", "color": "Normalized value"},
    title="Relative Strength of Each Cluster Across Key Features",
)
fig_heatmap.update_layout(height=500)
st.plotly_chart(fig_heatmap, width="stretch")

# -----------------------------
# Charts by cluster
# -----------------------------
st.header("Feature Exploration")

chart_left, chart_right = st.columns(2)

with chart_left:
    fig_box_feature = px.box(
        df,
        x="cluster",
        y=selected_feature,
        title=f"{selected_feature} by Cluster",
    )
    fig_box_feature.update_layout(height=420)
    st.plotly_chart(fig_box_feature, width="stretch")

with chart_right:
    cluster_feature_avg = (
        df.groupby("cluster")[selected_feature]
        .mean()
        .reset_index()
    )
    fig_bar_feature = px.bar(
        cluster_feature_avg,
        x="cluster",
        y=selected_feature,
        text_auto=".2s",
        title=f"Average {selected_feature} by Cluster",
    )
    fig_bar_feature.update_layout(height=420)
    st.plotly_chart(fig_bar_feature, width="stretch")

# -----------------------------
# Selected cluster deep dive
# -----------------------------
st.header("Selected Cluster Deep Dive")

deep_left, deep_right = st.columns(2)

selected_summary = filtered_df[profile_columns].mean().round(2).to_frame(name="value")

formatted_values = []
for index, row in selected_summary.iterrows():
    value = row["value"]
    if index in money_columns:
        formatted_values.append(format_amd(value))
    else:
        formatted_values.append(format_number(value))

selected_summary_display = selected_summary.copy()
selected_summary_display["value"] = formatted_values

with deep_left:
    st.subheader("Summary Statistics")
    st.dataframe(selected_summary_display, width="stretch")

with deep_right:
    st.subheader("Selected Cluster Profile (Normalized)")

    compare_features = [
        "monthly_salary_amd",
        "txn_count",
        "txn_total_amount",
        "deposit_total_balance",
        "loan_total_amount",
        "product_count",
    ]
    compare_features = [feature for feature in compare_features if feature in cluster_profile.columns]

    if selected_cluster == "All":
        cluster_id = int(cluster_profile.iloc[0]["cluster"])
    else:
        cluster_id = int(selected_cluster)

    compare_base = cluster_profile.set_index("cluster")[compare_features].copy()
    compare_norm = compare_base.copy()

    for column in compare_norm.columns:
        min_val = compare_norm[column].min()
        max_val = compare_norm[column].max()
        if max_val > min_val:
            compare_norm[column] = (compare_norm[column] - min_val) / (max_val - min_val)
        else:
            compare_norm[column] = 0.0

    selected_values = compare_norm.loc[cluster_id].reset_index()
    selected_values.columns = ["feature", "value"]

    fig_selected_bar = px.bar(
        selected_values.sort_values("value", ascending=True),
        x="value",
        y="feature",
        orientation="h",
        title=f"Normalized Profile — Cluster {cluster_id}",
        text_auto=".2f",
    )
    fig_selected_bar.update_layout(
        xaxis_title="Normalized value (0 to 1)",
        yaxis_title="Feature",
        height=450,
    )
    st.plotly_chart(fig_selected_bar, width="stretch")

# -----------------------------
# Cluster vs overall comparison
# -----------------------------
st.subheader("Selected Cluster vs Overall Average")

comparison_features = [
    "monthly_salary_amd",
    "txn_count",
    "txn_total_amount",
    "deposit_total_balance",
    "loan_total_amount",
    "product_count",
]
comparison_features = [feature for feature in comparison_features if feature in cluster_profile.columns]

if selected_cluster == "All":
    comparison_cluster_id = int(cluster_profile.iloc[0]["cluster"])
else:
    comparison_cluster_id = int(selected_cluster)

overall_avg = df[comparison_features].mean()
cluster_avg = cluster_profile.set_index("cluster").loc[comparison_cluster_id][comparison_features]

comparison_df = pd.DataFrame({
    "feature": comparison_features,
    f"cluster_{comparison_cluster_id}": cluster_avg.values,
    "overall_average": overall_avg.values,
})

comparison_long = comparison_df.melt(
    id_vars="feature",
    var_name="group",
    value_name="value",
)

fig_compare = px.bar(
    comparison_long,
    x="feature",
    y="value",
    color="group",
    barmode="group",
    title=f"Cluster {comparison_cluster_id} vs Overall Average",
)
fig_compare.update_layout(
    xaxis_title="Feature",
    yaxis_title="Value",
    height=450,
)
st.plotly_chart(fig_compare, width="stretch")

# -----------------------------
# Segment notes for all clusters
# -----------------------------
st.header("Business Interpretation")

notes_cols = st.columns(2)
cluster_ids_sorted = sorted(df["cluster"].dropna().unique().tolist())

for index, cluster_id in enumerate(cluster_ids_sorted):
    note = segment_notes.get(cluster_id, {
        "name": f"Cluster {cluster_id}",
        "description": "No description available.",
        "strategy": "No strategy available.",
    })
    with notes_cols[index % 2]:
        st.markdown(
            f"""
            <div class="info-box">
                <h4>Cluster {cluster_id} — {note["name"]}</h4>
                <p><b>Profile:</b> {note["description"]}</p>
                <p><b>Recommended Action:</b> {note["strategy"]}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

# -----------------------------
# Raw data preview
# -----------------------------
if show_raw_data:
    st.header("Raw Data Preview")
    st.dataframe(filtered_df.head(100), width="stretch")