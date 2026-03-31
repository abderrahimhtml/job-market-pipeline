import streamlit as st
import duckdb
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

DB_PATH = "data/jobs_warehouse.duckdb"

st.set_page_config(
    page_title="Job Market Intelligence",
    layout="wide",
    page_icon="📊",
    initial_sidebar_state="expanded"
)

# ── CSS profesional ──
st.markdown("""
<style>
    .main { background-color: #0f1117; }
    .block-container { padding-top: 2rem; padding-bottom: 2rem; }
    .metric-card {
        background: linear-gradient(135deg, #1e2130, #252a3d);
        border: 1px solid #2e3250;
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        text-align: center;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: 700;
        color: #4f8ef7;
        margin: 0;
    }
    .metric-label {
        font-size: 0.8rem;
        color: #8b92a5;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin: 0;
    }
    .section-title {
        font-size: 1rem;
        font-weight: 600;
        color: #e2e8f0;
        margin-bottom: 1rem;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #4f8ef7;
        display: inline-block;
    }
    div[data-testid="stSidebar"] {
        background-color: #1a1d27;
        border-right: 1px solid #2e3250;
    }
    .stDataFrame { border-radius: 8px; overflow: hidden; }
</style>
""", unsafe_allow_html=True)

COUNTRY_MAP = {
    "gb": "🇬🇧 UK", "de": "🇩🇪 Germany", "nl": "🇳🇱 Netherlands",
    "fr": "🇫🇷 France", "es": "🇪🇸 Spain", "no": "🇳🇴 Norway", "se": "🇸🇪 Sweden"
}

CURRENCY_MAP = {
    "gb": "£", "de": "€", "nl": "€", "fr": "€", "es": "€", "no": "kr", "se": "kr"
}

@st.cache_data(ttl=3600)
def load_data():
    conn = duckdb.connect(DB_PATH, read_only=True)
    jobs        = conn.execute("SELECT * FROM jobs").df()
    by_query    = conn.execute("SELECT * FROM summary_by_query").df()
    by_location = conn.execute("SELECT * FROM summary_by_location").df()
    companies   = conn.execute("SELECT * FROM top_companies").df()
    by_contract = conn.execute("SELECT * FROM salary_by_contract").df()
    conn.close()
    return jobs, by_query, by_location, companies, by_contract

jobs, by_query, by_location, companies, by_contract = load_data()

# ── Sidebar ──
with st.sidebar:
    st.markdown("## 📊 Job Market Intelligence")
    st.markdown("---")

    all_roles = ["All"] + sorted(jobs["search_query"].dropna().unique().tolist())
    all_locations = ["All"] + sorted(jobs["search_location"].dropna().unique().tolist())
    all_contracts = ["All"] + sorted(jobs["contract_type"].dropna().unique().tolist())

    selected_role     = st.selectbox("Role", all_roles)
    selected_location = st.selectbox("Market", all_locations)
    selected_contract = st.selectbox("Contract type", all_contracts)

    st.markdown("---")
    salary_range = st.slider(
        "Min salary filter (£/€)",
        min_value=0,
        max_value=int(jobs["salary_avg"].max()) if jobs["salary_avg"].notna().any() else 200000,
        value=0,
        step=5000
    )
    st.markdown("---")
    st.markdown("**Data source:** Adzuna API")
    st.markdown("**Markets:** UK · DE · NL · FR · ES · NO · SE")
    st.caption("Refreshed every 6 hours")

# ── Filtros ──
filtered = jobs.copy()
if selected_role != "All":
    filtered = filtered[filtered["search_query"] == selected_role]
if selected_location != "All":
    filtered = filtered[filtered["search_location"] == selected_location]
if selected_contract != "All":
    filtered = filtered[filtered["contract_type"] == selected_contract]
if salary_range > 0:
    filtered = filtered[filtered["salary_avg"] >= salary_range]

# ── Header ──
st.markdown("# 📊 Job Market Intelligence")
st.markdown(f"*{len(filtered)} offers matching current filters across 7 European markets*")
st.markdown("---")

# ── KPIs ──
col1, col2, col3, col4, col5 = st.columns(5)
kpis = [
    ("Total Offers",      f"{len(filtered):,}"),
    ("Avg Salary",        f"£{filtered['salary_avg'].mean():,.0f}" if filtered['salary_avg'].notna().any() else "N/A"),
    ("Max Salary",        f"£{filtered['salary_avg'].max():,.0f}" if filtered['salary_avg'].notna().any() else "N/A"),
    ("Companies",         f"{filtered['company'].nunique():,}"),
    ("Markets",           f"{filtered['search_location'].nunique()}"),
]
for col, (label, value) in zip([col1, col2, col3, col4, col5], kpis):
    col.markdown(f"""
    <div class="metric-card">
        <p class="metric-label">{label}</p>
        <p class="metric-value">{value}</p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Fila 1: salario por rol + ofertas por mercado ──
col1, col2 = st.columns(2)

with col1:
    st.markdown('<p class="section-title">Average Salary by Role</p>', unsafe_allow_html=True)
    fig = px.bar(
        by_query.sort_values("avg_salary"),
        x="avg_salary", y="search_query",
        orientation="h",
        color="avg_salary",
        color_continuous_scale=[[0, "#1e2d5e"], [0.5, "#2d6ae0"], [1, "#4f8ef7"]],
        text=by_query.sort_values("avg_salary")["avg_salary"].apply(lambda x: f"£{x:,.0f}"),
        template="plotly_dark",
        labels={"avg_salary": "Avg Salary", "search_query": ""}
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(
        paper_bgcolor="#1e2130", plot_bgcolor="#1e2130",
        coloraxis_showscale=False, height=300,
        margin=dict(l=10, r=10, t=10, b=10)
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown('<p class="section-title">Offers by Market</p>', unsafe_allow_html=True)
    loc_data = filtered.groupby("search_location").size().reset_index(name="count").sort_values("count")
    fig = px.bar(
        loc_data,
        x="count", y="search_location",
        orientation="h",
        color="count",
        color_continuous_scale=[[0, "#1e3a2e"], [0.5, "#1a7a4a"], [1, "#22c55e"]],
        text="count",
        template="plotly_dark",
        labels={"count": "Offers", "search_location": ""}
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(
        paper_bgcolor="#1e2130", plot_bgcolor="#1e2130",
        coloraxis_showscale=False, height=300,
        margin=dict(l=10, r=10, t=10, b=10)
    )
    st.plotly_chart(fig, use_container_width=True)

# ── Fila 2: contrato + top empresas ──
col1, col2 = st.columns([1, 2])

with col1:
    st.markdown('<p class="section-title">Contract Type</p>', unsafe_allow_html=True)
    fig = px.pie(
        by_contract,
        names="contract_type", values="total_jobs",
        hole=0.55,
        color_discrete_sequence=["#4f8ef7", "#22c55e", "#f59e0b"],
        template="plotly_dark"
    )
    fig.update_layout(
        paper_bgcolor="#1e2130", height=280,
        margin=dict(l=10, r=10, t=10, b=10),
        legend=dict(orientation="h", y=-0.1)
    )
    fig.update_traces(textinfo="percent+label")
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown('<p class="section-title">Top Companies Hiring</p>', unsafe_allow_html=True)
    fig = px.bar(
        companies.head(12).sort_values("total_jobs"),
        x="total_jobs", y="company",
        orientation="h",
        color="avg_salary",
        color_continuous_scale=[[0, "#3b1f5e"], [0.5, "#7c3aed"], [1, "#a855f7"]],
        text="total_jobs",
        template="plotly_dark",
        labels={"total_jobs": "Open positions", "company": "", "avg_salary": "Avg Salary"}
    )
    fig.update_traces(textposition="outside")
    fig.update_layout(
        paper_bgcolor="#1e2130", plot_bgcolor="#1e2130",
        height=280, margin=dict(l=10, r=10, t=10, b=10)
    )
    st.plotly_chart(fig, use_container_width=True)

# ── Tabla ──
st.markdown("---")
st.markdown('<p class="section-title">Job Explorer</p>', unsafe_allow_html=True)

col1, col2 = st.columns([3, 1])
with col1:
    search_kw = st.text_input("🔍 Search by title or company", placeholder="e.g. Senior Data Engineer")
with col2:
    sort_by = st.selectbox("Sort by", ["salary_avg", "company", "title", "search_location"])

display = filtered.copy()
if search_kw:
    display = display[
        display["title"].str.contains(search_kw, case=False, na=False) |
        display["company"].str.contains(search_kw, case=False, na=False)
    ]

display = display.sort_values(sort_by, ascending=False)

st.dataframe(
    display[["title", "company", "location", "salary_min", "salary_max", "salary_avg", "contract_type", "search_query", "search_location"]].rename(columns={
        "title": "Title", "company": "Company", "location": "Location",
        "salary_min": "Min £", "salary_max": "Max £", "salary_avg": "Avg £",
        "contract_type": "Contract", "search_query": "Role", "search_location": "Market"
    }),
    use_container_width=True,
    height=420,
    hide_index=True
)

st.caption(f"Showing {len(display)} of {len(filtered)} filtered results")
# ── Historial de ejecuciones (TinyDB) ──
st.markdown("---")
st.markdown('<p class="section-title">Pipeline Run History</p>', unsafe_allow_html=True)

try:
    from alerts import get_pipeline_history
    history = get_pipeline_history()

    if history:
        df_history = pd.DataFrame(history)
        df_history = df_history.sort_values("timestamp", ascending=False)

        # KPIs historial
        col1, col2, col3 = st.columns(3)
        col1.markdown(f"""
        <div class="metric-card">
            <p class="metric-label">Total Runs</p>
            <p class="metric-value">{len(df_history)}</p>
        </div>""", unsafe_allow_html=True)
        col2.markdown(f"""
        <div class="metric-card">
            <p class="metric-label">Last Run</p>
            <p class="metric-value" style="font-size:1.1rem">{df_history.iloc[0]['timestamp'][:16].replace('T',' ')}</p>
        </div>""", unsafe_allow_html=True)
        successful = len(df_history[df_history["status"] == "success"])
        col3.markdown(f"""
        <div class="metric-card">
            <p class="metric-label">Success Rate</p>
            <p class="metric-value">{successful}/{len(df_history)}</p>
        </div>""", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # Grafico de jobs extraidos por run
        col1, col2 = st.columns(2)
        with col1:
            st.markdown('<p class="section-title">Jobs Extracted per Run</p>', unsafe_allow_html=True)
            fig = px.line(
                df_history.sort_values("timestamp"),
                x="timestamp", y="total_jobs",
                markers=True,
                template="plotly_dark",
                labels={"timestamp": "Run", "total_jobs": "Jobs extracted"}
            )
            fig.update_traces(line_color="#4f8ef7", marker_color="#4f8ef7")
            fig.update_layout(
                paper_bgcolor="#1e2130", plot_bgcolor="#1e2130",
                height=250, margin=dict(l=10, r=10, t=10, b=10)
            )
            st.plotly_chart(fig, use_container_width=True)

        with col2:
            st.markdown('<p class="section-title">Avg Salary per Run</p>', unsafe_allow_html=True)
            fig = px.line(
                df_history.sort_values("timestamp"),
                x="timestamp", y="avg_salary",
                markers=True,
                template="plotly_dark",
                labels={"timestamp": "Run", "avg_salary": "Avg Salary (£)"}
            )
            fig.update_traces(line_color="#22c55e", marker_color="#22c55e")
            fig.update_layout(
                paper_bgcolor="#1e2130", plot_bgcolor="#1e2130",
                height=250, margin=dict(l=10, r=10, t=10, b=10)
            )
            st.plotly_chart(fig, use_container_width=True)

        # Tabla historial
        st.dataframe(
            df_history[["timestamp", "total_jobs", "avg_salary", "status"]].rename(columns={
                "timestamp": "Timestamp", "total_jobs": "Jobs",
                "avg_salary": "Avg Salary", "status": "Status"
            }),
            use_container_width=True,
            height=250,
            hide_index=True
        )
    else:
        st.info("No pipeline runs recorded yet. Run main.py to start.")

except Exception as e:
    st.warning(f"Could not load pipeline history: {e}")