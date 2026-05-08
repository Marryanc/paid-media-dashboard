import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Paid Media Performance Dashboard",
    layout="wide"
)

st.title("Paid Media Performance Dashboard")
st.write("Analyze paid advertising campaign performance across platforms.")

uploaded_file = st.file_uploader("Upload campaign CSV", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)
else:
    df = pd.read_csv("sample_campaign_data.csv")

df["date"] = pd.to_datetime(df["date"])

df["ctr"] = df["clicks"] / df["impressions"]
df["cpc"] = df["spend"] / df["clicks"]
df["cpa"] = df["spend"] / df["conversions"]
df["roas"] = df["revenue"] / df["spend"]
df["conversion_rate"] = df["conversions"] / df["clicks"]

st.sidebar.header("Filters")

platforms = st.sidebar.multiselect(
    "Platform",
    options=df["platform"].unique(),
    default=df["platform"].unique()
)

campaigns = st.sidebar.multiselect(
    "Campaign",
    options=df["campaign"].unique(),
    default=df["campaign"].unique()
)

filtered_df = df[
    (df["platform"].isin(platforms)) &
    (df["campaign"].isin(campaigns))
]

total_spend = filtered_df["spend"].sum()
total_revenue = filtered_df["revenue"].sum()
total_clicks = filtered_df["clicks"].sum()
total_conversions = filtered_df["conversions"].sum()
overall_roas = total_revenue / total_spend if total_spend else 0
overall_cpa = total_spend / total_conversions if total_conversions else 0

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Total Spend", f"${total_spend:,.2f}")
col2.metric("Revenue", f"${total_revenue:,.2f}")
col3.metric("Clicks", f"{total_clicks:,}")
col4.metric("Conversions", f"{total_conversions:,}")
col5.metric("ROAS", f"{overall_roas:.2f}x")

st.divider()

col1, col2 = st.columns(2)

with col1:
    st.subheader("Spend by Platform")
    spend_chart = px.bar(
        filtered_df.groupby("platform", as_index=False)["spend"].sum(),
        x="platform",
        y="spend",
        title="Ad Spend by Platform"
    )
    st.plotly_chart(spend_chart, use_container_width=True)

with col2:
    st.subheader("ROAS by Campaign")
    campaign_roas = filtered_df.groupby("campaign", as_index=False).agg({
        "spend": "sum",
        "revenue": "sum"
    })
    campaign_roas["roas"] = campaign_roas["revenue"] / campaign_roas["spend"]

    roas_chart = px.bar(
        campaign_roas,
        x="campaign",
        y="roas",
        title="Return on Ad Spend by Campaign"
    )
    st.plotly_chart(roas_chart, use_container_width=True)

st.subheader("Performance Over Time")

daily = filtered_df.groupby("date", as_index=False).agg({
    "spend": "sum",
    "revenue": "sum",
    "conversions": "sum"
})

line_chart = px.line(
    daily,
    x="date",
    y=["spend", "revenue", "conversions"],
    title="Daily Campaign Performance"
)

st.plotly_chart(line_chart, use_container_width=True)

st.subheader("Campaign Performance Table")

summary = filtered_df.groupby(["platform", "campaign"], as_index=False).agg({
    "spend": "sum",
    "impressions": "sum",
    "clicks": "sum",
    "conversions": "sum",
    "revenue": "sum"
})

summary["CTR"] = summary["clicks"] / summary["impressions"]
summary["CPC"] = summary["spend"] / summary["clicks"]
summary["CPA"] = summary["spend"] / summary["conversions"]
summary["ROAS"] = summary["revenue"] / summary["spend"]

st.dataframe(summary, use_container_width=True)

best_campaign = summary.sort_values("ROAS", ascending=False).iloc[0]
worst_campaign = summary.sort_values("ROAS", ascending=True).iloc[0]

st.subheader("Insights")

st.write(f"Best performing campaign by ROAS: **{best_campaign['campaign']}** with **{best_campaign['ROAS']:.2f}x ROAS**.")
st.write(f"Lowest performing campaign by ROAS: **{worst_campaign['campaign']}** with **{worst_campaign['ROAS']:.2f}x ROAS**.")
st.write(f"Overall CPA: **${overall_cpa:.2f}**.")