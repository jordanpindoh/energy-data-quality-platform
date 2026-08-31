"""
ENERGY DATA QUALITY PLATFORM
============================

Professional Streamlit application for:

- Executive portfolio monitoring
- Data quality governance
- Site exploration
- Anomaly detection
- Business analytics
- Data catalog
- Methodology & governance

Architecture:
    RAW DATA
        ↓
    PROFILING
        ↓
    QUALITY RULES
        ↓
    TRANSFORMATION
        ↓
    VALIDATION
        ↓
    DUCKDB
        ↓
    STREAMLIT APPLICATION
"""

from pathlib import Path

import duckdb
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

DATABASE_PATH = (
    PROJECT_ROOT
    / "data"
    / "database"
    / "energy_quality.duckdb"
)


st.set_page_config(
    page_title="Energy Data Quality Platform",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ============================================================
# CUSTOM CSS
# ============================================================

st.markdown(
    """
    <style>

    /* Main application */

    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1500px;
    }

    /* Sidebar */

    section[data-testid="stSidebar"] {
        border-right: 1px solid rgba(128,128,128,0.18);
    }

    section[data-testid="stSidebar"] .block-container {
        padding-top: 2rem;
    }

    /* KPI cards */

    .kpi-card {
        padding: 1.15rem 1.25rem;
        border: 1px solid rgba(128,128,128,0.20);
        border-radius: 14px;
        background: rgba(128,128,128,0.035);
        min-height: 125px;
    }

    .kpi-label {
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        opacity: 0.68;
        margin-bottom: 0.45rem;
    }

    .kpi-value {
        font-size: 2rem;
        font-weight: 750;
        line-height: 1.1;
    }

    .kpi-caption {
        margin-top: 0.5rem;
        font-size: 0.78rem;
        opacity: 0.60;
    }

    /* Status badges */

    .status-valid {
        display: inline-block;
        padding: 0.25rem 0.65rem;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 700;
        background: rgba(40, 167, 69, 0.12);
    }

    .status-warning {
        display: inline-block;
        padding: 0.25rem 0.65rem;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 700;
        background: rgba(255, 193, 7, 0.15);
    }

    .status-fail {
        display: inline-block;
        padding: 0.25rem 0.65rem;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 700;
        background: rgba(220, 53, 69, 0.12);
    }

    /* Section labels */

    .eyebrow {
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        opacity: 0.55;
        margin-bottom: 0.35rem;
    }

    .hero-title {
        font-size: 2.7rem;
        font-weight: 800;
        line-height: 1.05;
        margin-bottom: 0.3rem;
    }

    .hero-subtitle {
        font-size: 1rem;
        opacity: 0.62;
        margin-bottom: 1.8rem;
    }

    .info-box {
        padding: 1rem 1.15rem;
        border-radius: 12px;
        border: 1px solid rgba(128,128,128,0.18);
        background: rgba(128,128,128,0.035);
    }

    /* Footer */

    .footer {
        margin-top: 3rem;
        padding-top: 1.2rem;
        border-top: 1px solid rgba(128,128,128,0.18);
        text-align: center;
        font-size: 0.75rem;
        opacity: 0.5;
    }

    </style>
    """,
    unsafe_allow_html=True,
)


# ============================================================
# DATABASE
# ============================================================

@st.cache_resource
def get_connection():
    return duckdb.connect(
        str(DATABASE_PATH),
        read_only=True,
    )


connection = get_connection()


# ============================================================
# HELPERS
# ============================================================

def query(sql: str) -> pd.DataFrame:
    """Execute a DuckDB query and return a dataframe."""
    return connection.execute(sql).fetchdf()


def safe_query(sql: str) -> pd.DataFrame:
    """Execute query safely and return empty dataframe on failure."""
    try:
        return query(sql)
    except Exception:
        return pd.DataFrame()


def format_mw(value) -> str:
    if pd.isna(value):
        return "—"
    return f"{float(value) / 1000:,.1f} MW"


def format_number(value, decimals=0) -> str:
    if pd.isna(value):
        return "—"

    if decimals == 0:
        return f"{int(round(float(value))):,}"

    return f"{float(value):,.{decimals}f}"


def format_pct(value) -> str:
    if pd.isna(value):
        return "—"

    return f"{float(value):.2f}%"


def status_html(status: str) -> str:

    status = str(status).upper()

    if status == "VALID" or status == "PASS":
        return '<span class="status-valid">VALID</span>'

    if status == "WARNING":
        return '<span class="status-warning">WARNING</span>'

    return '<span class="status-fail">FAIL</span>'


def kpi_card(label, value, caption=""):
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-caption">{caption}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def page_header(eyebrow, title, subtitle):
    st.markdown(f'<div class="eyebrow">{eyebrow}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="hero-title">{title}</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="hero-subtitle">{subtitle}</div>',
        unsafe_allow_html=True,
    )


def latest_run_id():

    result = safe_query(
        """
        SELECT run_id
        FROM fact_quality_result
        ORDER BY executed_at DESC
        LIMIT 1
        """
    )

    if result.empty:
        return None

    return result.iloc[0]["run_id"]


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.markdown(
    """
    <div style="font-size:1.35rem;font-weight:800;">
        ⚡ Energy Data Quality
    </div>
    <div style="font-size:0.78rem;opacity:0.55;margin-top:0.2rem;">
        Portfolio Intelligence Platform
    </div>
    """,
    unsafe_allow_html=True,
)

st.sidebar.divider()

page = st.sidebar.radio(
    "PLATFORM",
    [
        "Overview",
        "Data Quality",
        "Sites",
        "Anomalies",
        "Analytics",
        "Data Catalog",
        "Methodology",
    ],
)

st.sidebar.divider()

latest_run = latest_run_id()

if latest_run:

    st.sidebar.caption("LATEST QUALITY RUN")
    st.sidebar.code(str(latest_run), language=None)

st.sidebar.caption("ENERGY DATA QUALITY")
st.sidebar.caption("Python • DuckDB • SQL • Streamlit • Plotly")


# ============================================================
# OVERVIEW
# ============================================================

if page == "Overview":

    page_header(
        "EXECUTIVE MONITORING",
        "Portfolio Overview",
        "Executive view of energy assets, data quality and portfolio health.",
    )

    portfolio_df = safe_query(
        """
        SELECT *
        FROM vw_portfolio_overview
        LIMIT 1
        """
    )

    quality_df = safe_query(
        """
        SELECT *
        FROM vw_quality_kpi
        LIMIT 1
        """
    )

    temporal_df = safe_query(
        """
        SELECT *
        FROM vw_temporal_coverage
        LIMIT 1
        """
    )

    if portfolio_df.empty or quality_df.empty:
        st.error(
            "Les données analytiques ne sont pas disponibles. "
            "Vérifiez que les vues DuckDB ont été initialisées."
        )
        st.stop()

    portfolio = portfolio_df.iloc[0]
    quality = quality_df.iloc[0]

    # --------------------------------------------------------
    # Executive KPIs
    # --------------------------------------------------------

    cols = st.columns(4)

    with cols[0]:
        kpi_card(
            "Total Sites",
            format_number(portfolio["total_sites"]),
            "Energy installations monitored",
        )

    with cols[1]:
        kpi_card(
            "DC Capacity",
            format_mw(portfolio["total_dc_capacity_kw"]),
            "Installed portfolio capacity",
        )

    with cols[2]:
        kpi_card(
            "Valid Sites",
            format_pct(quality["valid_site_rate_pct"]),
            f"{int(quality['valid_sites'])} sites validated",
        )

    with cols[3]:
        kpi_card(
            "Anomaly Rate",
            format_pct(quality["anomaly_rate_pct"]),
            f"{int(quality['warning_sites'])} site(s) requiring attention",
        )

    st.write("")

    # --------------------------------------------------------
    # Portfolio + quality
    # --------------------------------------------------------

    col1, col2 = st.columns([1.35, 1])

    with col1:

        st.subheader("Portfolio Intelligence")

        portfolio_metrics = pd.DataFrame(
            {
                "Metric": [
                    "DC Capacity",
                    "AC Capacity",
                    "Average DC Capacity",
                    "Average AC Capacity",
                    "Average AC/DC Ratio",
                    "Average Annual Yield",
                ],
                "Value": [
                    format_mw(portfolio["total_dc_capacity_kw"]),
                    format_mw(portfolio["total_ac_capacity_kw"]),
                    format_number(
                        portfolio["avg_dc_capacity_kw"],
                        0,
                    )
                    + " kW",
                    format_number(
                        portfolio["avg_ac_capacity_kw"],
                        0,
                    )
                    + " kW",
                    format_number(
                        portfolio["avg_ac_dc_ratio"],
                        4,
                    ),
                    format_number(
                        portfolio["avg_annual_yield"],
                        2,
                    ),
                ],
            }
        )

        st.dataframe(
            portfolio_metrics,
            use_container_width=True,
            hide_index=True,
        )

    with col2:

        st.subheader("Data Quality Health")

        health_df = pd.DataFrame(
            {
                "Status": [
                    "Valid",
                    "Warning",
                    "Rejected",
                ],
                "Sites": [
                    int(quality["valid_sites"]),
                    int(quality["warning_sites"]),
                    int(quality["rejected_sites"]),
                ],
            }
        )

        fig = px.pie(
            health_df,
            names="Status",
            values="Sites",
            hole=0.62,
        )

        fig.update_layout(
            height=300,
            margin=dict(l=10, r=10, t=10, b=10),
            legend_title_text="",
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    # --------------------------------------------------------
    # Capacity segmentation
    # --------------------------------------------------------

    st.divider()

    st.subheader("Portfolio Capacity Distribution")

    capacity = safe_query(
        """
        SELECT *
        FROM vw_capacity_segments
        ORDER BY
            CASE capacity_segment
                WHEN '< 1 MW' THEN 1
                WHEN '1 - 2 MW' THEN 2
                WHEN '2 - 3 MW' THEN 3
                WHEN '3 - 5 MW' THEN 4
                WHEN '>= 5 MW' THEN 5
                ELSE 99
            END
        """
    )

    if not capacity.empty:

        col1, col2 = st.columns(2)

        with col1:

            fig = px.bar(
                capacity,
                x="capacity_segment",
                y="site_count",
                text="site_count",
                labels={
                    "capacity_segment": "Capacity segment",
                    "site_count": "Sites",
                },
            )

            fig.update_traces(
                textposition="outside",
            )

            fig.update_layout(
                height=360,
                margin=dict(l=20, r=20, t=30, b=20),
                showlegend=False,
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
            )

        with col2:

            fig = px.bar(
                capacity,
                x="capacity_segment",
                y="total_dc_capacity_kw",
                text_auto=".2s",
                labels={
                    "capacity_segment": "Capacity segment",
                    "total_dc_capacity_kw": "DC capacity (kW)",
                },
            )

            fig.update_layout(
                height=360,
                margin=dict(l=20, r=20, t=30, b=20),
                showlegend=False,
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
            )

    # --------------------------------------------------------
    # Temporal coverage
    # --------------------------------------------------------

    if not temporal_df.empty:

        temporal = temporal_df.iloc[0]

        st.divider()

        st.subheader("Temporal Coverage")

        cols = st.columns(4)

        with cols[0]:
            kpi_card(
                "Average Coverage",
                f"{temporal['avg_coverage_days']:.1f} days",
            )

        with cols[1]:
            kpi_card(
                "Minimum Coverage",
                f"{temporal['min_coverage_days']:.1f} days",
            )

        with cols[2]:
            kpi_card(
                "Maximum Coverage",
                f"{temporal['max_coverage_days']:.0f} days",
            )

        with cols[3]:
            kpi_card(
                "Coverage Hours",
                format_number(
                    temporal["avg_coverage_hours"],
                    0,
                ),
            )


# ============================================================
# DATA QUALITY
# ============================================================

elif page == "Data Quality":

    page_header(
        "DATA GOVERNANCE",
        "Data Quality",
        "Rule-level monitoring of completeness, validity, consistency and uniqueness.",
    )

    if latest_run is None:
        st.warning("Aucun quality run disponible.")
        st.stop()

    quality_df = safe_query(
        f"""
        SELECT
            q.rule_id,
            r.name AS rule_name,
            r.dimension,
            r.severity,
            r.action,
            q.passed,
            q.failed,
            q.total,
            q.failure_rate_pct,
            q.status,
            q.executed_at
        FROM fact_quality_result q
        LEFT JOIN dim_quality_rule r
            ON q.rule_id = r.rule_id
        WHERE q.run_id = '{latest_run}'
        ORDER BY q.rule_id
        """
    )

    if quality_df.empty:
        st.warning("Aucun résultat de qualité trouvé.")
        st.stop()

    # --------------------------------------------------------
    # KPI
    # --------------------------------------------------------

    pass_rules = int(
        (quality_df["status"] == "PASS").sum()
    )

    warning_rules = int(
        (quality_df["status"] == "WARNING").sum()
    )

    fail_rules = int(
        (quality_df["status"] == "FAIL").sum()
    )

    total_failures = int(
        quality_df["failed"].sum()
    )

    cols = st.columns(4)

    with cols[0]:
        kpi_card(
            "Rules Executed",
            str(len(quality_df)),
            "Quality control framework",
        )

    with cols[1]:
        kpi_card(
            "Rules Passed",
            str(pass_rules),
            f"{pass_rules / len(quality_df) * 100:.1f}% of rules",
        )

    with cols[2]:
        kpi_card(
            "Warnings",
            str(warning_rules),
            "Rules requiring review",
        )

    with cols[3]:
        kpi_card(
            "Failed Checks",
            str(total_failures),
            f"{fail_rules} failing rule(s)",
        )

    st.write("")

    # --------------------------------------------------------
    # Rule performance
    # --------------------------------------------------------

    st.subheader("Quality Rule Performance")

    display_df = quality_df[
        [
            "rule_id",
            "rule_name",
            "dimension",
            "severity",
            "action",
            "passed",
            "failed",
            "failure_rate_pct",
            "status",
        ]
    ].copy()

    display_df.columns = [
        "Rule",
        "Rule Name",
        "Dimension",
        "Severity",
        "Action",
        "Passed",
        "Failed",
        "Failure Rate %",
        "Status",
    ]

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Failure Rate %": st.column_config.NumberColumn(
                format="%.2f%%"
            )
        },
    )

    st.divider()

    # --------------------------------------------------------
    # Failure rate chart
    # --------------------------------------------------------

    st.subheader("Failure Rate by Rule")

    chart_df = quality_df[
        [
            "rule_id",
            "rule_name",
            "failure_rate_pct",
            "status",
        ]
    ].copy()

    fig = px.bar(
        chart_df,
        x="rule_id",
        y="failure_rate_pct",
        hover_name="rule_name",
        hover_data=["status"],
        labels={
            "rule_id": "Quality rule",
            "failure_rate_pct": "Failure rate (%)",
        },
    )

    fig.update_layout(
        height=400,
        margin=dict(l=20, r=20, t=30, b=20),
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )

    # --------------------------------------------------------
    # Current issues
    # --------------------------------------------------------

    issues = quality_df[
        quality_df["status"] != "PASS"
    ].copy()

    if not issues.empty:

        st.divider()

        st.subheader("Current Quality Issues")

        for _, row in issues.iterrows():

            if row["status"] == "FAIL":

                st.error(
                    f"{row['rule_id']} — {row['rule_name']}  "
                    f"| {row['failed']} failure(s) "
                    f"| {row['failure_rate_pct']:.2f}%"
                )

            else:

                st.warning(
                    f"{row['rule_id']} — {row['rule_name']}  "
                    f"| {row['failed']} failure(s) "
                    f"| {row['failure_rate_pct']:.2f}%"
                )


# ============================================================
# SITES
# ============================================================

elif page == "Sites":

    page_header(
        "PORTFOLIO EXPLORER",
        "Site Explorer",
        "Explore individual installations, technical characteristics and quality status.",
    )

    sites = safe_query(
        """
        SELECT
            site_id,
            dc_capacity_kw,
            ac_capacity_kw,
            ac_dc_ratio,
            annual_yield,
            coverage_days,
            geo_quality_status,
            data_quality_status,
            begin_timestamp,
            end_timestamp
        FROM vw_site_quality
        ORDER BY site_id
        """
    )

    if sites.empty:
        st.error("Aucun site disponible.")
        st.stop()

    # --------------------------------------------------------
    # Filters
    # --------------------------------------------------------

    col1, col2, col3 = st.columns(3)

    with col1:

        search = st.text_input(
            "Search site",
            placeholder="e.g. ID139",
        )

    with col2:

        status_filter = st.selectbox(
            "Data quality status",
            ["ALL", "VALID", "WARNING", "REJECTED"],
        )

    with col3:

        geo_filter = st.selectbox(
            "Geographic status",
            ["ALL", "VALID", "MISSING"],
        )

    filtered = sites.copy()

    if search:

        filtered = filtered[
            filtered["site_id"]
            .str.contains(
                search.strip(),
                case=False,
                na=False,
            )
        ]

    if status_filter != "ALL":

        filtered = filtered[
            filtered["data_quality_status"]
            == status_filter
        ]

    if geo_filter != "ALL":

        filtered = filtered[
            filtered["geo_quality_status"]
            == geo_filter
        ]

    cols = st.columns(3)

    with cols[0]:
        kpi_card(
            "Sites Displayed",
            format_number(len(filtered)),
        )

    with cols[1]:
        kpi_card(
            "DC Capacity",
            format_mw(filtered["dc_capacity_kw"].sum())
            if not filtered.empty
            else "0.0 MW",
        )

    with cols[2]:
        warning_count = int(
            (
                filtered["data_quality_status"]
                != "VALID"
            ).sum()
        )

        kpi_card(
            "Attention Required",
            str(warning_count),
        )

    st.write("")

    # --------------------------------------------------------
    # Site table
    # --------------------------------------------------------

    display = filtered[
        [
            "site_id",
            "dc_capacity_kw",
            "ac_capacity_kw",
            "ac_dc_ratio",
            "annual_yield",
            "coverage_days",
            "geo_quality_status",
            "data_quality_status",
        ]
    ].copy()

    display.columns = [
        "Site ID",
        "DC Capacity (kW)",
        "AC Capacity (kW)",
        "AC/DC Ratio",
        "Annual Yield",
        "Coverage (days)",
        "Geo Status",
        "Data Quality",
    ]

    st.dataframe(
        display,
        use_container_width=True,
        hide_index=True,
        column_config={
            "DC Capacity (kW)": st.column_config.NumberColumn(
                format="%.0f"
            ),
            "AC Capacity (kW)": st.column_config.NumberColumn(
                format="%.0f"
            ),
            "AC/DC Ratio": st.column_config.NumberColumn(
                format="%.4f"
            ),
            "Annual Yield": st.column_config.NumberColumn(
                format="%.2f"
            ),
            "Coverage (days)": st.column_config.NumberColumn(
                format="%.1f"
            ),
        },
    )

    # --------------------------------------------------------
    # Site detail
    # --------------------------------------------------------

    if not filtered.empty:

        st.divider()

        selected_site = st.selectbox(
            "Open site profile",
            filtered["site_id"].tolist(),
        )

        site = filtered[
            filtered["site_id"] == selected_site
        ].iloc[0]

        st.subheader(f"Site Profile — {selected_site}")

        col1, col2 = st.columns([1, 1])

        with col1:

            st.markdown(
                f"""
                **Data Quality**

                Overall status: {site["data_quality_status"]}

                Geographic status: {site["geo_quality_status"]}
                """
            )

            metrics = pd.DataFrame(
                {
                    "Metric": [
                        "DC Capacity",
                        "AC Capacity",
                        "AC/DC Ratio",
                        "Annual Yield",
                        "Coverage",
                    ],
                    "Value": [
                        format_mw(site["dc_capacity_kw"]),
                        format_mw(site["ac_capacity_kw"]),
                        format_number(
                            site["ac_dc_ratio"],
                            4,
                        ),
                        format_number(
                            site["annual_yield"],
                            2,
                        ),
                        f"{site['coverage_days']:.1f} days",
                    ],
                }
            )

            st.dataframe(
                metrics,
                use_container_width=True,
                hide_index=True,
            )

        with col2:

            st.markdown("**Observation period**")

            st.write(
                f"Begin: `{site['begin_timestamp']}`"
            )

            st.write(
                f"End: `{site['end_timestamp']}`"
            )

            st.markdown(
                """
                **Quality interpretation**

                A site marked `WARNING` is retained in the
                analytical dataset but requires operational review.
                """
            )


# ============================================================
# ANOMALIES
# ============================================================

elif page == "Anomalies":

    page_header(
        "EXCEPTION MANAGEMENT",
        "Anomaly Center",
        "Prioritized view of data quality issues and technical anomalies.",
    )

    # --------------------------------------------------------
    # Latest quality issues
    # --------------------------------------------------------

    issues = safe_query(
        """
        WITH latest_run AS (
            SELECT run_id
            FROM fact_quality_result
            ORDER BY executed_at DESC
            LIMIT 1
        )
        SELECT
            q.run_id,
            q.rule_id,
            r.name AS rule_name,
            r.dimension,
            r.severity,
            r.action,
            q.status,
            q.failed,
            q.failure_rate_pct,
            q.executed_at
        FROM fact_quality_result q
        LEFT JOIN dim_quality_rule r
            ON q.rule_id = r.rule_id
        WHERE q.run_id = (
            SELECT run_id
            FROM latest_run
        )
          AND q.status != 'PASS'
        ORDER BY
            CASE q.status
                WHEN 'FAIL' THEN 1
                WHEN 'WARNING' THEN 2
                ELSE 3
            END,
            q.rule_id
        """
    )

    fail_count = int(
        (issues["status"] == "FAIL").sum()
    ) if not issues.empty else 0

    warning_count = int(
        (issues["status"] == "WARNING").sum()
    ) if not issues.empty else 0

    cols = st.columns(3)

    with cols[0]:
        kpi_card(
            "Active Issues",
            str(len(issues)),
        )

    with cols[1]:
        kpi_card(
            "Critical Failures",
            str(fail_count),
        )

    with cols[2]:
        kpi_card(
            "Warnings",
            str(warning_count),
        )

    if not issues.empty:

        st.write("")

        display = issues[
            [
                "rule_id",
                "rule_name",
                "dimension",
                "severity",
                "action",
                "status",
                "failed",
                "failure_rate_pct",
            ]
        ].copy()

        display.columns = [
            "Rule",
            "Rule Name",
            "Dimension",
            "Severity",
            "Action",
            "Status",
            "Failed",
            "Failure Rate %",
        ]

        st.dataframe(
            display,
            use_container_width=True,
            hide_index=True,
        )

    # --------------------------------------------------------
    # Sites requiring attention
    # --------------------------------------------------------

    st.divider()

    st.subheader("Sites Requiring Attention")

    warning_sites = safe_query(
        """
        SELECT
            site_id,
            dc_capacity_kw,
            ac_capacity_kw,
            ac_dc_ratio,
            annual_yield,
            coverage_days,
            geo_quality_status,
            data_quality_status
        FROM vw_site_quality
        WHERE data_quality_status != 'VALID'
        ORDER BY site_id
        """
    )

    if warning_sites.empty:

        st.success(
            "All sites currently meet the portfolio quality criteria."
        )

    else:

        st.dataframe(
            warning_sites,
            use_container_width=True,
            hide_index=True,
        )

    # --------------------------------------------------------
    # AC/DC anomaly layer
    # --------------------------------------------------------

    st.divider()

    st.subheader("Technical Ratio Anomalies")

    ratio_anomalies = safe_query(
        """
        SELECT
            site_id,
            dc_capacity_kw,
            ac_capacity_kw,
            ac_dc_ratio,
            annual_yield,
            coverage_days
        FROM vw_site_quality
        WHERE ac_dc_ratio > 1.20
        ORDER BY ac_dc_ratio DESC
        """
    )

    if not ratio_anomalies.empty:

        cols = st.columns(3)

        with cols[0]:
            kpi_card(
                "High Ratio Sites",
                str(len(ratio_anomalies)),
                "AC/DC ratio > 1.20",
            )

        with cols[1]:
            kpi_card(
                "Maximum Ratio",
                f"{ratio_anomalies['ac_dc_ratio'].max():.4f}",
            )

        with cols[2]:
            kpi_card(
                "Average Ratio",
                f"{ratio_anomalies['ac_dc_ratio'].mean():.4f}",
            )

        fig = px.scatter(
            ratio_anomalies,
            x="dc_capacity_kw",
            y="ac_capacity_kw",
            size="ac_dc_ratio",
            hover_name="site_id",
            hover_data=[
                "ac_dc_ratio",
                "annual_yield",
                "coverage_days",
            ],
            labels={
                "dc_capacity_kw": "DC Capacity (kW)",
                "ac_capacity_kw": "AC Capacity (kW)",
            },
        )

        fig.update_layout(
            height=500,
            margin=dict(l=20, r=20, t=30, b=20),
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )


# ============================================================
# ANALYTICS
# ============================================================

elif page == "Analytics":

    page_header(
        "BUSINESS INTELLIGENCE",
        "Portfolio Analytics",
        "Explore capacity structure, AC/DC ratios, yield and temporal coverage.",
    )

    sites = safe_query(
        """
        SELECT
            site_id,
            dc_capacity_kw,
            ac_capacity_kw,
            ac_dc_ratio,
            annual_yield,
            coverage_days,
            data_quality_status
        FROM vw_site_quality
        """
    )

    if sites.empty:
        st.error("Aucune donnée analytique disponible.")
        st.stop()

    # --------------------------------------------------------
    # Capacity
    # --------------------------------------------------------

    st.subheader("Capacity Analysis")

    col1, col2 = st.columns(2)

    with col1:

        fig = px.histogram(
            sites,
            x="dc_capacity_kw",
            nbins=25,
            labels={
                "dc_capacity_kw": "DC Capacity (kW)",
                "count": "Sites",
            },
        )

        fig.update_layout(
            height=400,
            margin=dict(l=20, r=20, t=30, b=20),
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    with col2:

        fig = px.scatter(
            sites,
            x="dc_capacity_kw",
            y="ac_capacity_kw",
            color="data_quality_status",
            hover_name="site_id",
            hover_data=[
                "ac_dc_ratio",
                "annual_yield",
            ],
            labels={
                "dc_capacity_kw": "DC Capacity (kW)",
                "ac_capacity_kw": "AC Capacity (kW)",
                "data_quality_status": "Quality",
            },
        )

        max_value = max(
            sites["dc_capacity_kw"].max(),
            sites["ac_capacity_kw"].max(),
        )

        fig.add_trace(
            go.Scatter(
                x=[0, max_value],
                y=[0, max_value],
                mode="lines",
                name="AC = DC reference",
            )
        )

        fig.update_layout(
            height=400,
            margin=dict(l=20, r=20, t=30, b=20),
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    # --------------------------------------------------------
    # Ratio
    # --------------------------------------------------------

    st.divider()

    st.subheader("AC / DC Ratio Distribution")

    col1, col2 = st.columns(2)

    with col1:

        fig = px.histogram(
            sites,
            x="ac_dc_ratio",
            nbins=25,
            labels={
                "ac_dc_ratio": "AC/DC Ratio",
                "count": "Sites",
            },
        )

        fig.update_layout(
            height=400,
            margin=dict(l=20, r=20, t=30, b=20),
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    with col2:

        ratio_stats = pd.DataFrame(
            {
                "Statistic": [
                    "Mean",
                    "Median",
                    "Std. Deviation",
                    "Q1",
                    "Q3",
                    "IQR",
                    "Minimum",
                    "Maximum",
                ],
                "Value": [
                    sites["ac_dc_ratio"].mean(),
                    sites["ac_dc_ratio"].median(),
                    sites["ac_dc_ratio"].std(),
                    sites["ac_dc_ratio"].quantile(0.25),
                    sites["ac_dc_ratio"].quantile(0.75),
                    (
                        sites["ac_dc_ratio"].quantile(0.75)
                        - sites["ac_dc_ratio"].quantile(0.25)
                    ),
                    sites["ac_dc_ratio"].min(),
                    sites["ac_dc_ratio"].max(),
                ],
            }
        )

        ratio_stats["Value"] = ratio_stats["Value"].round(4)

        st.dataframe(
            ratio_stats,
            use_container_width=True,
            hide_index=True,
        )

    # --------------------------------------------------------
    # Yield
    # --------------------------------------------------------

    st.divider()

    st.subheader("Annual Yield Analysis")

    capacity = safe_query(
        """
        SELECT *
        FROM vw_capacity_segments
        ORDER BY
            CASE capacity_segment
                WHEN '< 1 MW' THEN 1
                WHEN '1 - 2 MW' THEN 2
                WHEN '2 - 3 MW' THEN 3
                WHEN '3 - 5 MW' THEN 4
                WHEN '>= 5 MW' THEN 5
                ELSE 99
            END
        """
    )

    if not capacity.empty:

        fig = px.bar(
            capacity,
            x="capacity_segment",
            y="avg_annual_yield",
            text="avg_annual_yield",
            labels={
                "capacity_segment": "Capacity Segment",
                "avg_annual_yield": "Average Annual Yield",
            },
        )

        fig.update_traces(
            texttemplate="%{text:.2f}",
            textposition="outside",
        )

        fig.update_layout(
            height=420,
            margin=dict(l=20, r=20, t=30, b=20),
            showlegend=False,
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
        )

    # --------------------------------------------------------
    # Coverage
    # --------------------------------------------------------

    st.divider()

    st.subheader("Temporal Coverage Distribution")

    fig = px.histogram(
        sites,
        x="coverage_days",
        nbins=25,
        labels={
            "coverage_days": "Coverage (days)",
            "count": "Sites",
        },
    )

    fig.update_layout(
        height=400,
        margin=dict(l=20, r=20, t=30, b=20),
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )


# ============================================================
# DATA CATALOG
# ============================================================

elif page == "Data Catalog":

    page_header(
        "DATA GOVERNANCE",
        "Data Catalog",
        "Logical data model and responsibilities of the analytical layer.",
    )

    catalog = {
        "DIM_SITE": {
            "purpose": "Master reference table for energy installations.",
            "grain": "One row per energy site.",
            "key": "site_id",
            "fields": [
                "site_id",
                "dc_capacity_kw",
                "ac_capacity_kw",
                "ac_dc_ratio",
                "annual_yield",
                "coverage_hours",
                "coverage_days",
                "geo_quality_status",
                "data_quality_status",
                "begin_timestamp",
                "end_timestamp",
            ],
        },
        "DIM_QUALITY_RULE": {
            "purpose": "Quality rule registry and governance metadata.",
            "grain": "One row per quality rule.",
            "key": "rule_id",
            "fields": [
                "rule_id",
                "name",
                "dimension",
                "severity",
                "action",
                "description",
            ],
        },
        "FACT_QUALITY_RESULT": {
            "purpose": "Execution results of the data quality framework.",
            "grain": "One row per rule execution.",
            "key": "quality_result_id",
            "fields": [
                "quality_result_id",
                "run_id",
                "rule_id",
                "dataset",
                "passed",
                "failed",
                "total",
                "failure_rate_pct",
                "status",
                "executed_at",
            ],
        },
    }

    for table_name, metadata in catalog.items():

        with st.expander(
            f"{table_name} — {metadata['purpose']}",
            expanded=True,
        ):

            col1, col2 = st.columns(2)

            with col1:

                st.markdown(
                    f"**Grain:** {metadata['grain']}"
                )

                st.markdown(
                    f"**Primary Key:** `{metadata['key']}`"
                )

            with col2:

                st.markdown("**Columns**")

                for field in metadata["fields"]:

                    st.code(
                        field,
                        language=None,
                    )

    st.divider()

    st.subheader("Logical Architecture")

    st.code(
        """
RAW DATA
   │
   ▼
PROFILING
   │
   ▼
QUALITY RULES
   │
   ▼
TRANSFORMATION
   │
   ▼
VALIDATION
   │
   ▼
DUCKDB
   │
   ├── DIM_SITE
   ├── DIM_QUALITY_RULE
   └── FACT_QUALITY_RESULT
            │
            ▼
      ANALYTICS VIEWS
            │
            ▼
       STREAMLIT
        """,
        language="text",
    )


# ============================================================
# METHODOLOGY
# ============================================================

elif page == "Methodology":

    page_header(
        "GOVERNANCE & ENGINEERING",
        "Methodology",
        "Data quality lifecycle, business rules and engineering principles.",
    )

    st.subheader("Data Quality Lifecycle")

    st.code(
        """
                 ┌─────────────────┐
                 │    RAW DATA     │
                 └────────┬────────┘
                          │
                          ▼
                 ┌─────────────────┐
                 │    PROFILING    │
                 └────────┬────────┘
                          │
                          ▼
                 ┌─────────────────┐
                 │  QUALITY RULES  │
                 │      DQ001-014  │
                 └────────┬────────┘
                          │
                          ▼
                 ┌─────────────────┐
                 │ TRANSFORMATION  │
                 └────────┬────────┘
                          │
                          ▼
                 ┌─────────────────┐
                 │   VALIDATION    │
                 └────────┬────────┘
                          │
                          ▼
                 ┌─────────────────┐
                 │     DUCKDB      │
                 └────────┬────────┘
                          │
             ┌────────────┼────────────┐
             ▼            ▼            ▼
         QUALITY      ANALYTICS      DQ CHECKS
             │            │            │
             └────────────┼────────────┘
                          ▼
                 ┌─────────────────┐
                 │    STREAMLIT    │
                 └─────────────────┘
        """,
        language="text",
    )

    st.divider()

    st.subheader("Quality Policy")

    policy = pd.DataFrame(
        {
            "Severity": [
                "CRITICAL",
                "HIGH",
                "MEDIUM",
            ],
            "Typical Action": [
                "REJECT_ROW",
                "REJECT_ROW / REMOVE_COLUMN",
                "FLAG_ROW",
            ],
            "Objective": [
                "Protect analytical integrity",
                "Prevent structurally invalid data",
                "Surface issues without blocking analysis",
            ],
        }
    )

    st.dataframe(
        policy,
        use_container_width=True,
        hide_index=True,
    )

    st.divider()

    st.subheader("Engineering Principles")

    principles = [
        (
            "Reproducibility",
            "The complete data lifecycle is executable from the project source tree.",
        ),
        (
            "Data Lineage",
            "Raw, processed and rejected datasets are kept as distinct layers.",
        ),
        (
            "Quality by Design",
            "Quality rules are explicitly identified, categorized and persisted.",
        ),
        (
            "Separation of Concerns",
            "Profiling, quality, transformation, database and analytics are separated.",
        ),
        (
            "Validation",
            "Automated tests validate the transformed dataset and database layer.",
        ),
        (
            "Observability",
            "Quality results are persisted by execution run for traceability.",
        ),
    ]

    for title, description in principles:

        st.markdown(
            f"**{title}**  \n{description}"
        )

    st.divider()

    st.subheader("Technology Stack")

    stack = pd.DataFrame(
        {
            "Layer": [
                "Data Processing",
                "Quality",
                "Database",
                "Analytics",
                "Application",
                "Testing",
            ],
            "Technology": [
                "Python / Pandas",
                "Python + SQL",
                "DuckDB",
                "SQL + Plotly",
                "Streamlit",
                "Pytest",
            ],
        }
    )

    st.dataframe(
        stack,
        use_container_width=True,
        hide_index=True,
    )


# ============================================================
# FOOTER
# ============================================================

st.markdown(
    """
    <div class="footer">
        Energy Data Quality Platform
        &nbsp;•&nbsp;
        Portfolio Intelligence
        &nbsp;•&nbsp;
        Data Governance
        &nbsp;•&nbsp;
        Analytics
        <br>
        Python • DuckDB • SQL • Streamlit • Plotly
    </div>
    """,
    unsafe_allow_html=True,
)