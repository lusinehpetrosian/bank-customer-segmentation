import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Bank Customer Segmentation Dashboard", layout="wide")

# -----------------------------
# Load data
# -----------------------------
@st.cache_data
def load_data() -> pd.DataFrame:
    dataframe = pd.read_csv("final_client_segments.csv")
    return dataframe

df = load_data()

# -----------------------------
# Title
# -----------------------------
st.title("Bank Customer Segmentation Dashboard")
st.markdown(
    """
This dashboard summarizes the customer segmentation analysis based on
transaction, deposit, loan, and demographic behavior.
"""
)

# -----------------------------
# Basic checks
# -----------------------------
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

# -----------------------------
# Sidebar filters
# -----------------------------
st.sidebar.header("Filters")

all_clusters = sorted(df["cluster"].dropna().unique().tolist())
selected_cluster = st.sidebar.selectbox("Select cluster", options=["All"] + all_clusters)

if selected_cluster == "All":
    filtered_df = df.copy()
else:
    filtered_df = df[df["cluster"] == selected_cluster].copy()

# -----------------------------
# Top KPIs
# -----------------------------
st.subheader("Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Clients", f"{len(filtered_df):,}")
col2.metric("Avg Salary", f"{filtered_df['monthly_salary_amd'].mean():,.0f} AMD")
col3.metric("Avg Transaction Total", f"{filtered_df['txn_total_amount'].mean():,.0f} AMD")
col4.metric("Avg Loan Total", f"{filtered_df['loan_total_amount'].mean():,.0f} AMD")

# -----------------------------
# Cluster sizes
# -----------------------------
st.subheader("Cluster Size Distribution")

cluster_sizes = (
    df["cluster"]
    .value_counts()
    .sort_index()
    .rename_axis("cluster")
    .reset_index(name="client_count")
)

fig_cluster_sizes = px.bar(
    cluster_sizes,
    x="cluster",
    y="client_count",
    title="Number of Clients per Cluster",
)

st.plotly_chart(fig_cluster_sizes, use_container_width=True)

# -----------------------------
# Cluster profile table
# -----------------------------
st.subheader("Cluster Profile Table")

profile_columns = [
    "monthly_salary_amd",
    "txn_count",
    "txn_total_amount",
    "deposit_total_balance",
    "loan_total_amount",
    "overdue_loans",
    "product_count",
]

cluster_profile = (
    df.groupby("cluster")[profile_columns]
    .mean()
    .round(2)
    .reset_index()
)

st.dataframe(cluster_profile, use_container_width=True)

# -----------------------------
# Feature comparison charts
# -----------------------------
st.subheader("Key Feature Comparisons by Cluster")

left_col, right_col = st.columns(2)

with left_col:
    fig_txn = px.box(
        df,
        x="cluster",
        y="txn_total_amount",
        title="Transaction Total by Cluster",
    )
    st.plotly_chart(fig_txn, use_container_width=True)

with right_col:
    fig_dep = px.box(
        df,
        x="cluster",
        y="deposit_total_balance",
        title="Deposit Balance by Cluster",
    )
    st.plotly_chart(fig_dep, use_container_width=True)

fig_loan = px.box(
    df,
    x="cluster",
    y="loan_total_amount",
    title="Loan Total by Cluster",
)
st.plotly_chart(fig_loan, use_container_width=True)

# -----------------------------
# Selected cluster details
# -----------------------------
st.subheader("Selected Segment Details")

detail_columns = [
    "monthly_salary_amd",
    "txn_count",
    "txn_total_amount",
    "deposit_total_balance",
    "loan_total_amount",
    "overdue_loans",
    "product_count",
]

selected_summary = filtered_df[detail_columns].mean().round(2).to_frame(name="value")
st.dataframe(selected_summary, use_container_width=True)

# -----------------------------
# Business-friendly segment notes
# -----------------------------
st.subheader("Segment Notes")

segment_notes = {
    0: "Credit-dependent clients: moderate loans, no deposits, moderate activity.",
    1: "Balanced retail clients: moderate usage across products.",
    2: "High-value savers: very high deposits and strong income.",
    3: "Risky borrowers: high loans and elevated overdue behavior.",
    4: "High exposure financial clients: very large loans and strong product usage.",
    5: "Highly active users: highest transaction activity and engagement.",
}

if selected_cluster == "All":
    for cluster_id in sorted(segment_notes):
        st.markdown(f"**Cluster {cluster_id}:** {segment_notes[cluster_id]}")
else:
    cluster_id = int(selected_cluster)
    note = segment_notes.get(cluster_id, "No description available.")
    st.markdown(f"**Cluster {cluster_id}:** {note}")

# -----------------------------
# Raw data preview
# -----------------------------
st.subheader("Raw Data Preview")
st.dataframe(filtered_df.head(50), use_container_width=True)