"""
dashboard.py — Ireland Jobs Market Dashboard
=============================================
Streamlit app visualising the Irish job market:
salary distributions, top skills, sector trends,
experience requirements. All filterable.

Run locally:  streamlit run app/dashboard.py
Live demo:    https://ireland-jobs-dashboard.streamlit.app
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
from collections import Counter

# ── Page config ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Ireland Jobs Dashboard",
    page_icon="🇮🇪",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Dark theme via custom CSS ───────────────────────────────────────────────
st.markdown("""
<style>
    .block-container { padding-top: 1.5rem; }
    .kpi-card {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(0,255,238,0.15);
        border-radius: 14px;
        padding: 1.2rem 1.4rem;
        text-align: center;
    }
    .kpi-value { font-size: 2.2rem; font-weight: 800; color: #00ffee; line-height: 1.1; }
    .kpi-label { font-size: 0.85rem; color: #8899aa; margin-top: 0.3rem; }
    .kpi-sub   { font-size: 0.8rem;  color: #6b7a99; }
    h1, h2, h3 { color: #e0e6f0 !important; }
</style>
""", unsafe_allow_html=True)

# ── Load data ──────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    path = Path(__file__).parent.parent / "data" / "jobs.csv"
    df = pd.read_csv(path, parse_dates=["posted_date"])
    df["posted_week"] = df["posted_date"].dt.to_period("W").astype(str)
    return df

df_all = load_data()

# ── Sidebar filters ────────────────────────────────────────────────────────
with st.sidebar:
    st.image("https://img.shields.io/badge/Ireland-Jobs-00ffee?style=for-the-badge", width=200)
    st.markdown("### Filters")

    sectors = ["All Sectors"] + sorted(df_all["sector"].unique())
    sel_sector = st.selectbox("Sector", sectors)

    locations = ["All Locations"] + sorted(df_all["location"].unique())
    sel_loc = st.selectbox("Location", locations)

    exp_opts = ["All Levels"] + list(df_all["experience"].unique())
    sel_exp = st.selectbox("Experience", exp_opts)

    work_opts = ["All"] + list(df_all["work_type"].unique())
    sel_work = st.selectbox("Work Type", work_opts)

    sal_min, sal_max = int(df_all["salary_eur"].min()), int(df_all["salary_eur"].max())
    sal_range = st.slider("Salary Range (€)", sal_min, sal_max,
                          (sal_min, sal_max), step=2500,
                          format="€%d")

    st.markdown("---")
    st.markdown("**Built by [Lizebio Junior](https://lizebio.github.io/Portfolio-Lizebio/)**")
    st.markdown("Data: synthetic, modelled on Irish job market 2024")

# ── Apply filters ──────────────────────────────────────────────────────────
df = df_all.copy()
if sel_sector != "All Sectors":   df = df[df["sector"]    == sel_sector]
if sel_loc    != "All Locations": df = df[df["location"]  == sel_loc]
if sel_exp    != "All Levels":    df = df[df["experience"]== sel_exp]
if sel_work   != "All":           df = df[df["work_type"] == sel_work]
df = df[(df["salary_eur"] >= sal_range[0]) & (df["salary_eur"] <= sal_range[1])]

# ── Header ─────────────────────────────────────────────────────────────────
st.title("🇮🇪 Ireland Jobs Market Dashboard")
st.caption(f"Showing **{len(df):,}** of {len(df_all):,} postings — adjust filters in the sidebar")

if len(df) == 0:
    st.warning("No results match your filters. Try widening the selection.")
    st.stop()

# ── KPI Row ────────────────────────────────────────────────────────────────
k1, k2, k3, k4, k5 = st.columns(5)

def kpi(col, value, label, sub=""):
    col.markdown(f"""
    <div class="kpi-card">
        <div class="kpi-value">{value}</div>
        <div class="kpi-label">{label}</div>
        <div class="kpi-sub">{sub}</div>
    </div>""", unsafe_allow_html=True)

kpi(k1, f"{len(df):,}", "Job Postings", f"of {len(df_all):,} total")
kpi(k2, f"€{int(df['salary_eur'].median()):,}", "Median Salary", "per year")
kpi(k3, f"€{int(df['salary_eur'].mean()):,}", "Average Salary", "per year")
kpi(k4, df["sector"].value_counts().index[0] if len(df)>0 else "—",
    "Top Sector", f"{df['sector'].value_counts().iloc[0]} postings" if len(df)>0 else "")
kpi(k5, df["location"].value_counts().index[0] if len(df)>0 else "—",
    "Top Location", f"{df['location'].value_counts().iloc[0]} postings" if len(df)>0 else "")

st.markdown("<br>", unsafe_allow_html=True)

# ── Row 1: Salary by Sector + Location split ───────────────────────────────
col1, col2 = st.columns([3, 2])

with col1:
    st.subheader("💰 Salary by Sector")
    sal_sector = (df.groupby("sector")["salary_eur"]
                    .agg(["median","mean","count"])
                    .reset_index()
                    .sort_values("median", ascending=True))
    fig = px.bar(sal_sector, y="sector", x="median",
                 orientation="h",
                 labels={"median":"Median Salary (€)","sector":"Sector","count":"Postings"},
                 hover_data={"mean": ":.0f", "count": True},
                 color="median",
                 color_continuous_scale=[[0,"#083fa1"],[0.5,"#00bcd4"],[1,"#00ffee"]])
    fig.update_layout(coloraxis_showscale=False, margin=dict(l=0,r=0,t=10,b=0),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font_color="#e0e6f0", yaxis_title="", xaxis_title="Median Annual Salary (€)")
    fig.update_xaxes(tickformat="€,.0f", gridcolor="#1e2433")
    fig.update_yaxes(gridcolor="#1e2433")
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("📍 Jobs by Location")
    loc_counts = df["location"].value_counts().reset_index()
    loc_counts.columns = ["location","count"]
    fig2 = px.pie(loc_counts, names="location", values="count",
                  color_discrete_sequence=px.colors.sequential.Teal,
                  hole=0.45)
    fig2.update_layout(margin=dict(l=0,r=0,t=10,b=0),
                       paper_bgcolor="rgba(0,0,0,0)",
                       font_color="#e0e6f0",
                       legend=dict(bgcolor="rgba(0,0,0,0)"))
    fig2.update_traces(textfont_color="#e0e6f0")
    st.plotly_chart(fig2, use_container_width=True)

# ── Row 2: Salary distribution + Work type ────────────────────────────────
col3, col4 = st.columns([3, 2])

with col3:
    st.subheader("📊 Salary Distribution")
    fig3 = px.histogram(df, x="salary_eur", nbins=40,
                        color="work_type",
                        barmode="overlay",
                        opacity=0.75,
                        labels={"salary_eur":"Annual Salary (€)","work_type":"Work Type"},
                        color_discrete_map={"On-site":"#00ffee","Hybrid":"#7c4dff","Remote":"#00e676"})
    fig3.update_layout(margin=dict(l=0,r=0,t=10,b=0),
                       paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                       font_color="#e0e6f0",
                       legend=dict(bgcolor="rgba(0,0,0,0)"))
    fig3.update_xaxes(tickformat="€,.0f", gridcolor="#1e2433")
    fig3.update_yaxes(gridcolor="#1e2433", title="Number of Postings")
    st.plotly_chart(fig3, use_container_width=True)

with col4:
    st.subheader("🏢 Work Type & Contract")
    wt = df.groupby(["work_type","contract"]).size().reset_index(name="count")
    fig4 = px.sunburst(wt, path=["work_type","contract"], values="count",
                       color="work_type",
                       color_discrete_map={"On-site":"#00bcd4","Hybrid":"#7c4dff","Remote":"#00e676"})
    fig4.update_layout(margin=dict(l=0,r=0,t=10,b=0),
                       paper_bgcolor="rgba(0,0,0,0)",
                       font_color="#e0e6f0")
    st.plotly_chart(fig4, use_container_width=True)

# ── Row 3: Top Skills ──────────────────────────────────────────────────────
st.subheader("🔧 Most In-Demand Skills")

all_skills = []
for s in df["skills"].dropna():
    all_skills.extend([x.strip() for x in s.split(",")])

skill_counts = Counter(all_skills).most_common(20)
skill_df = pd.DataFrame(skill_counts, columns=["skill","count"])

fig5 = px.bar(skill_df.sort_values("count"), y="skill", x="count",
              orientation="h",
              labels={"count":"Number of Job Postings","skill":"Skill"},
              color="count",
              color_continuous_scale=[[0,"#083fa1"],[0.5,"#00bcd4"],[1,"#00ffee"]])
fig5.update_layout(coloraxis_showscale=False, height=500,
                   margin=dict(l=0,r=0,t=10,b=0),
                   paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                   font_color="#e0e6f0", yaxis_title="", xaxis_title="Postings requiring this skill")
fig5.update_xaxes(gridcolor="#1e2433")
fig5.update_yaxes(gridcolor="#1e2433")
st.plotly_chart(fig5, use_container_width=True)

# ── Row 4: Salary by Experience ────────────────────────────────────────────
col5, col6 = st.columns(2)

with col5:
    st.subheader("📈 Salary by Experience Level")
    exp_order = ["0-1 years","1-3 years","3-5 years","5-8 years","8+ years"]
    exp_sal = df[df["experience"].isin(exp_order)].copy()
    fig6 = px.box(exp_sal, x="experience", y="salary_eur",
                  category_orders={"experience": exp_order},
                  color="experience",
                  labels={"salary_eur":"Annual Salary (€)","experience":"Experience"},
                  color_discrete_sequence=px.colors.sequential.Teal_r)
    fig6.update_layout(showlegend=False, margin=dict(l=0,r=0,t=10,b=0),
                       paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                       font_color="#e0e6f0")
    fig6.update_yaxes(tickformat="€,.0f", gridcolor="#1e2433")
    fig6.update_xaxes(gridcolor="#1e2433")
    st.plotly_chart(fig6, use_container_width=True)

with col6:
    st.subheader("📅 Posting Volume Over Time")
    weekly = df.groupby("posted_week").size().reset_index(name="postings")
    weekly = weekly.tail(24)  # last 24 weeks
    fig7 = px.area(weekly, x="posted_week", y="postings",
                   labels={"posted_week":"Week","postings":"Job Postings"},
                   color_discrete_sequence=["#00ffee"])
    fig7.update_traces(fillcolor="rgba(0,255,238,0.10)", line_color="#00ffee")
    fig7.update_layout(margin=dict(l=0,r=0,t=10,b=0),
                       paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                       font_color="#e0e6f0")
    fig7.update_xaxes(gridcolor="#1e2433", tickangle=45)
    fig7.update_yaxes(gridcolor="#1e2433")
    st.plotly_chart(fig7, use_container_width=True)

# ── Data Table ─────────────────────────────────────────────────────────────
st.subheader("📋 Job Postings")
show_cols = ["role","company","sector","location","salary_eur","experience","work_type","contract","skills"]
st.dataframe(
    df[show_cols].sort_values("salary_eur", ascending=False)
                 .rename(columns={"salary_eur":"Salary (€)"}),
    use_container_width=True,
    height=350,
)
