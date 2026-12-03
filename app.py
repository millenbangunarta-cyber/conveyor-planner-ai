import base64
from pathlib import Path
from datetime import date, datetime, time, timedelta

import pandas as pd
import plotly.express as px
import sqlalchemy as sa
from sqlalchemy import text
import streamlit as st

# =========================================================
# CONFIGURATION
# =========================================================

BASE_DIR = Path(__file__).resolve().parent
LOGO_PATH = BASE_DIR / "logo.png"
HEADER_BG_PATH = BASE_DIR / "header_bg.jpg"

st.set_page_config(
    page_title="PT EQUALINDO MAKMUR ALAM SEJAHTERA",
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else "⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)


def _img_to_b64(path: Path) -> str:
    if not path.exists():
        return ""
    return base64.b64encode(path.read_bytes()).decode("utf-8")


logo_b64 = _img_to_b64(LOGO_PATH)
bg_b64 = _img_to_b64(HEADER_BG_PATH)

hero_bg_css = (
    f'linear-gradient(100deg, rgba(7,19,32,.84), rgba(11,48,63,.76)), '
    f'url("data:image/jpeg;base64,{bg_b64}") center/cover'
    if bg_b64
    else "linear-gradient(105deg, #071320 0%, #0c2f3f 100%)"
)

# =========================================================
# CUSTOM STYLE — INDUSTRIAL CONTROL ROOM
# =========================================================

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {{
    --ink: #0f2233;
    --navy: #0b1726;
    --navy-2: #122a3e;
    --teal: #12b8a6;
    --teal-dark: #0b877f;
    --lime: #c6f36b;
    --muted: #64788b;
    --paper: #f1f5f8;
    --surface: #ffffff;
    --line: #dfe8f0;
}}

html, body, [class*="css"] {{
    font-family: 'DM Sans', sans-serif;
}}

.stApp {{
    background: var(--paper);
    color: var(--ink);
}}

.block-container {{
    max-width: 1580px;
    padding-top: 1.25rem;
    padding-bottom: 2.5rem;
}}

[data-testid="stHeader"] {{
    background: transparent;
}}

[data-testid="stToolbar"] {{
    right: 1.5rem;
}}

/* Sidebar */
[data-testid="stSidebar"] {{
    background:
        radial-gradient(circle at 15% 0%, rgba(22, 199, 178, 0.18) 0%, transparent 38%),
        linear-gradient(168deg, #091422 0%, #0f2639 58%, #0a1928 100%);
    border-right: 1px solid rgba(255, 255, 255, 0.08);
}}

[data-testid="stSidebar"] > div:first-child {{
    padding: 1.1rem 0.9rem 1rem;
}}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] span,
[data-testid="stSidebar"] label {{
    color: #dce8f0 !important;
}}

[data-testid="stSidebar"] [data-testid="stRadio"] > label {{
    color: #829eb0 !important;
    font-size: 0.68rem;
    font-weight: 800;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    margin: 0.75rem 0 0.5rem;
}}

[data-testid="stSidebar"] [role="radiogroup"] {{
    gap: 0.25rem;
}}

[data-testid="stSidebar"] [role="radiogroup"] > label {{
    background: rgba(255, 255, 255, 0.02);
    border: 1px solid transparent;
    border-radius: 10px;
    padding: 0.52rem 0.72rem;
    transition: all 0.16s ease;
}}

[data-testid="stSidebar"] [role="radiogroup"] > label:hover {{
    background: rgba(22, 199, 178, 0.11);
    border-color: rgba(22, 199, 178, 0.25);
}}

[data-testid="stSidebar"] [role="radiogroup"] > label:has(input:checked) {{
    background: linear-gradient(95deg, rgba(22, 199, 178, 0.22), rgba(22, 199, 178, 0.06));
    border: 1px solid rgba(22, 199, 178, 0.42);
}}

[data-testid="stSidebar"] [role="radiogroup"] > label p {{
    font-weight: 600;
    font-size: 0.87rem;
}}

[data-testid="stSidebar"] hr {{
    border-color: rgba(255, 255, 255, 0.12);
}}

/* Hero Banner */
.header-banner {{
    position: relative;
    overflow: hidden;
    background: {hero_bg_css};
    min-height: 196px;
    border-radius: 20px;
    padding: 26px 32px;
    display: flex;
    align-items: center;
    gap: 24px;
    box-shadow: 0 16px 38px rgba(10, 26, 44, 0.14);
    border: 1px solid rgba(255, 255, 255, 0.12);
}}

.header-banner::after {{
    content: "";
    position: absolute;
    width: 320px;
    height: 320px;
    right: -75px;
    top: -170px;
    border: 1px solid rgba(22, 199, 178, 0.26);
    border-radius: 50%;
    box-shadow: 0 0 0 28px rgba(22, 199, 178, 0.03), 0 0 0 58px rgba(22, 199, 178, 0.02);
    pointer-events: none;
}}

.header-banner img {{
    width: 108px;
    height: 108px;
    object-fit: contain;
    position: relative;
    z-index: 1;
    filter: drop-shadow(0 8px 16px rgba(0, 0, 0, 0.28));
}}

.header-text {{
    position: relative;
    z-index: 1;
}}

.header-kicker {{
    color: var(--lime);
    font-size: 0.68rem;
    font-weight: 800;
    letter-spacing: 0.2em;
    margin-bottom: 0.45rem;
}}

.header-text h1 {{
    color: #ffffff !important;
    font-family: 'Space Grotesk', sans-serif;
    font-size: clamp(1.65rem, 2.8vw, 2.35rem);
    font-weight: 700;
    letter-spacing: -0.03em;
    line-height: 1.08;
    margin: 0;
}}

.header-text p {{
    color: #c2d4df;
    font-size: 0.82rem;
    letter-spacing: 0.12em;
    margin: 0.55rem 0 0;
}}

/* Headings & Cards */
h1, h2, h3 {{
    font-family: 'Space Grotesk', sans-serif;
    letter-spacing: -0.025em;
    color: #12283c;
}}

h2 {{
    font-size: 1.5rem !important;
    margin-top: 0.4rem !important;
}}

h3 {{
    font-size: 1.1rem !important;
}}

[data-testid="stMetric"] {{
    background: var(--surface);
    padding: 16px 18px;
    border: 1px solid var(--line);
    border-radius: 14px;
    box-shadow: 0 4px 16px rgba(18, 40, 60, 0.04);
}}

[data-testid="stMetricLabel"] {{
    color: var(--muted) !important;
    font-size: 0.76rem !important;
    font-weight: 700 !important;
}}

[data-testid="stMetricValue"] {{
    color: #10283b !important;
    font-family: 'Space Grotesk', sans-serif;
}}

.kpi {{
    background: var(--surface);
    padding: 18px 20px;
    border-radius: 14px;
    border: 1px solid var(--line);
    border-left: 4px solid var(--teal);
    box-shadow: 0 5px 18px rgba(18, 40, 60, 0.045);
}}

.kpi-label {{
    color: var(--muted);
    font-size: 11.5px;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
}}

.kpi-value {{
    color: #10283b;
    font-family: 'Space Grotesk', sans-serif;
    font-size: 28px;
    font-weight: 700;
    margin-top: 4px;
    line-height: 1.15;
}}

[data-testid="stExpander"] {{
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 14px;
}}

[data-testid="stTabs"] [data-baseweb="tab-list"] {{
    gap: 0.35rem;
    border-bottom: 1px solid var(--line);
}}

[data-testid="stTabs"] button[role="tab"] {{
    border-radius: 9px 9px 0 0;
    font-weight: 700;
    color: #627789;
}}

[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {{
    color: var(--teal-dark);
    border-bottom: 3px solid var(--teal);
}}

[data-testid="stDataFrame"], [data-testid="stTable"] {{
    border: 1px solid var(--line);
    border-radius: 12px;
    overflow: hidden;
    background: var(--surface);
}}

.stTextInput input, .stTextArea textarea, .stNumberInput input, .stDateInput input, .stTimeInput input {{
    border-radius: 10px !important;
    background: var(--surface) !important;
    border-color: #d7e2eb !important;
}}

[data-baseweb="select"] > div {{
    border-radius: 10px !important;
    border-color: #d7e2eb !important;
    background: var(--surface) !important;
}}

.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {{
    border-radius: 10px;
    border: 1px solid var(--teal-dark);
    font-weight: 700;
    background: linear-gradient(110deg, #0d9488, #14b8a6);
    color: #ffffff;
    box-shadow: 0 5px 14px rgba(13, 148, 136, 0.16);
    transition: transform 0.15s ease, box-shadow 0.15s ease;
}}

.stButton > button:hover, .stFormSubmitButton > button:hover, .stDownloadButton > button:hover {{
    transform: translateY(-1px);
    border-color: var(--teal-dark);
    color: #ffffff;
    box-shadow: 0 8px 18px rgba(13, 148, 136, 0.24);
}}

.stAlert {{
    border-radius: 12px;
}}

hr {{
    border-color: var(--line);
}}

footer {{
    visibility: hidden;
}}

@media (max-width: 760px) {{
    .block-container {{
        padding-left: 1rem;
        padding-right: 1rem;
    }}
    .header-banner {{
        min-height: 150px;
        padding: 18px;
        gap: 14px;
        border-radius: 16px;
    }}
    .header-banner img {{
        width: 72px;
        height: 72px;
    }}
    .header-text p {{
        font-size: 0.68rem;
    }}
}}
</style>
""", unsafe_allow_html=True)

# =========================================================
# DATABASE CONNECTION (TIDAK DIUBAH)
# =========================================================

@st.cache_resource
def get_engine():
    database_url = st.secrets.get("DATABASE_URL")

    if not database_url:
        st.error("DATABASE_URL belum diatur pada Streamlit Secrets.")
        st.stop()

    return sa.create_engine(
        database_url,
        pool_pre_ping=True,
        pool_recycle=300
    )


engine = get_engine()


def run_sql(query, params=None):
    with engine.begin() as conn:
        return conn.execute(text(query), params or {})


def read_sql(query, params=None):
    with engine.connect() as conn:
        return pd.read_sql_query(text(query), conn, params=params or {})


# =========================================================
# DATABASE INITIALIZATION (TIDAK DIUBAH)
# =========================================================

def initialize_database():

    statements = [

        """
        CREATE SEQUENCE IF NOT EXISTS plant_master_id_seq_fix
        """,

        """
        CREATE TABLE IF NOT EXISTS plant_master (
            id INTEGER PRIMARY KEY DEFAULT nextval('plant_master_id_seq_fix'),
            plant_name VARCHAR(100) UNIQUE NOT NULL,
            active BOOLEAN DEFAULT TRUE
        )
        """,

        """
        ALTER SEQUENCE plant_master_id_seq_fix OWNED BY plant_master.id
        """,

        """
        CREATE TABLE IF NOT EXISTS unit_master (
            id SERIAL PRIMARY KEY,
            plant_id INTEGER REFERENCES plant_master(id),
            unit_name VARCHAR(150) NOT NULL,
            active BOOLEAN DEFAULT TRUE,
            UNIQUE (plant_id, unit_name)
        )
        """,

        """
        CREATE TABLE IF NOT EXISTS section_master (
            id SERIAL PRIMARY KEY,
            unit_id INTEGER REFERENCES unit_master(id),
            section_name VARCHAR(150) NOT NULL,
            active BOOLEAN DEFAULT TRUE,
            UNIQUE (unit_id, section_name)
        )
        """,

        """
        CREATE TABLE IF NOT EXISTS equipment_master (
            id SERIAL PRIMARY KEY,
            unit_id INTEGER REFERENCES unit_master(id),
            section_id INTEGER REFERENCES section_master(id),
            equipment_code VARCHAR(100) UNIQUE NOT NULL,
            equipment_name VARCHAR(200) NOT NULL,
            active BOOLEAN DEFAULT TRUE
        )
        """,

        """
        ALTER TABLE equipment_master
        ADD COLUMN IF NOT EXISTS unit_id INTEGER REFERENCES unit_master(id)
        """,

        """
        UPDATE equipment_master e
        SET unit_id = s.unit_id
        FROM section_master s
        WHERE e.section_id = s.id AND e.unit_id IS NULL
        """,

        """
        CREATE TABLE IF NOT EXISTS assets (
            asset_code VARCHAR(100) PRIMARY KEY,
            asset_name VARCHAR(200),
            plant VARCHAR(100),
            location VARCHAR(200),
            criticality VARCHAR(50),
            manufacturer VARCHAR(150),
            model VARCHAR(150),
            installation_date DATE,
            status VARCHAR(50) DEFAULT 'Active'
        )
        """,

        """
        ALTER TABLE assets
        ADD COLUMN IF NOT EXISTS manufacturer VARCHAR(150)
        """,

        """
        ALTER TABLE assets
        ADD COLUMN IF NOT EXISTS model VARCHAR(150)
        """,

        """
        ALTER TABLE assets
        ADD COLUMN IF NOT EXISTS installation_date DATE
        """,

        """
        ALTER TABLE assets
        ADD COLUMN IF NOT EXISTS status VARCHAR(50) DEFAULT 'Active'
        """,

        """
        CREATE TABLE IF NOT EXISTS maintenance_activities (
            id SERIAL PRIMARY KEY,
            event_date DATE,
            asset_code VARCHAR(100),
            location VARCHAR(200),
            plant VARCHAR(100),
            action TEXT,
            issue VARCHAR(200),
            category VARCHAR(20),
            start_time TIME,
            finish_time TIME,
            duration_hours NUMERIC(12,2),
            remarks TEXT,
            failure_mode VARCHAR(200),
            downtime_hours NUMERIC(12,2),
            technician VARCHAR(150)
        )
        """,

        """
        ALTER TABLE maintenance_activities
        ADD COLUMN IF NOT EXISTS unit_name VARCHAR(150)
        """,

        """
        ALTER TABLE maintenance_activities
        ADD COLUMN IF NOT EXISTS section_name VARCHAR(150)
        """,

        """
        ALTER TABLE maintenance_activities
        ADD COLUMN IF NOT EXISTS failure_mode VARCHAR(200)
        """,

        """
        ALTER TABLE maintenance_activities
        ADD COLUMN IF NOT EXISTS downtime_hours NUMERIC(12,2)
        """,

        """
        ALTER TABLE maintenance_activities
        ADD COLUMN IF NOT EXISTS technician VARCHAR(150)
        """,

        """
        CREATE TABLE IF NOT EXISTS work_orders (
            id SERIAL PRIMARY KEY,
            wo_number VARCHAR(50) UNIQUE,
            created_date DATE,
            due_date DATE,
            asset_code VARCHAR(100),
            wo_type VARCHAR(50),
            priority VARCHAR(30),
            description TEXT,
            assigned_to VARCHAR(150),
            status VARCHAR(50) DEFAULT 'Open',
            completion_date DATE,
            remarks TEXT
        )
        """,

        """
        CREATE TABLE IF NOT EXISTS pm_plans (
            id SERIAL PRIMARY KEY,
            pm_code VARCHAR(50) UNIQUE,
            asset_code VARCHAR(100),
            task TEXT,
            interval_days INTEGER,
            last_done DATE,
            next_due DATE,
            pic VARCHAR(150),
            checklist TEXT,
            status VARCHAR(50) DEFAULT 'Active'
        )
        """,

        """
        CREATE TABLE IF NOT EXISTS spare_parts (
            id SERIAL PRIMARY KEY,
            part_code VARCHAR(100) UNIQUE,
            part_name VARCHAR(200),
            unit VARCHAR(30),
            stock NUMERIC(12,2) DEFAULT 0,
            min_stock NUMERIC(12,2) DEFAULT 0,
            storage_location VARCHAR(150)
        )
        """,

        """
        CREATE TABLE IF NOT EXISTS stock_transactions (
            id SERIAL PRIMARY KEY,
            transaction_date DATE,
            part_code VARCHAR(100),
            transaction_type VARCHAR(10),
            quantity NUMERIC(12,2),
            reference VARCHAR(200),
            remarks TEXT
        )
        """
    ]

    with engine.begin() as conn:
        for statement in statements:
            conn.execute(text(statement))

        for plant_name in ["BLC", "CPP"]:
            conn.execute(text("""
                INSERT INTO plant_master (plant_name)
                VALUES (:name) ON CONFLICT (plant_name) DO NOTHING
            """), {"name": plant_name})

        defaults = {
            "BLC": ["BLC 01", "BLC 02"],
            "CPP": ["CPP BANGLADESH", "CPP JEPANG KECIL", "CPP JEPANG BESAR"]
        }
        for plant_name, units in defaults.items():
            plant_row = conn.execute(text(
                "SELECT id FROM plant_master WHERE plant_name=:name"
            ), {"name": plant_name}).first()
            if plant_row:
                for unit_name in units:
                    conn.execute(text("""
                        INSERT INTO unit_master (plant_id, unit_name)
                        VALUES (:plant_id, :unit_name)
                        ON CONFLICT (plant_id, unit_name) DO NOTHING
                    """), {"plant_id": plant_row[0], "unit_name": unit_name})


try:
    initialize_database()
except Exception as e:
    st.error(f"Gagal menyiapkan database: {e}")
    st.stop()


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def get_assets():
    return read_sql("""
        SELECT asset_code, asset_name, plant, location,
               criticality, manufacturer, model,
               installation_date, status
        FROM assets
        ORDER BY asset_code
    """)


def get_asset_codes():
    df = get_assets()
    if df.empty:
        return []
    return df["asset_code"].dropna().astype(str).tolist()


def calculate_duration(start, finish):
    start_dt = datetime.combine(date.today(), start)
    finish_dt = datetime.combine(date.today(), finish)
    if finish_dt < start_dt:
        finish_dt += timedelta(days=1)
    return round((finish_dt - start_dt).total_seconds() / 3600, 2)


def make_wo_number():
    return "WO-" + datetime.now().strftime("%Y%m%d%H%M%S")


def show_kpi(label, value, color="#12b8a6"):
    st.markdown(f"""
    <div class="kpi" style="border-left-color:{color}">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================

st.sidebar.markdown("""
<div style="padding:4px 6px 10px; text-align:center;">
  <div style="display:inline-block;padding:6px 12px;border:1px solid rgba(22,199,178,.36);border-radius:30px;
              color:#9debe1;font-size:10px;font-weight:800;letter-spacing:2px;margin-bottom:10px;">
    EMAS · OPERATIONS
  </div>
</div>
""", unsafe_allow_html=True)

if LOGO_PATH.exists():
    st.sidebar.image(str(LOGO_PATH), use_container_width=True)

st.sidebar.markdown(
    "<div style='text-align:center;margin:10px 0 2px;font-family:Space Grotesk,sans-serif;"
    "font-size:17px;font-weight:700;letter-spacing:-.3px;color:#ffffff;'>FIXED PLANT</div>"
    "<div style='text-align:center;color:#93b0c0;font-size:10px;letter-spacing:2px;font-weight:700;'>MONITORING SYSTEM</div>",
    unsafe_allow_html=True
)

st.sidebar.markdown(
    "<div style='margin:16px 4px 10px;padding:10px 12px;border-radius:10px;"
    "background:rgba(255,255,255,.05);border:1px solid rgba(255,255,255,.08);'>"
    "<div style='font-size:9px;color:#8aa8b8;letter-spacing:1.5px;font-weight:800;'>SYSTEM STATUS</div>"
    "<div style='margin-top:4px;color:#c6f36b;font-size:12px;font-weight:700;'>● ONLINE / CMMS ACTIVE</div>"
    "</div>",
    unsafe_allow_html=True
)

menu = st.sidebar.radio(
    "WORKSPACE",
    [
        "Executive Dashboard",
        "Plant Configuration",
        "Asset Register",
        "Maintenance Activity Log",
        "Maintenance Planner",
        "Work Order Management",
        "Preventive Maintenance",
        "Reliability Analysis",
        "Spare Parts & Inventory",
        "AI Maintenance Assistant",
        "Reports & Export"
    ]
)

st.sidebar.markdown(
    "<div style='margin:20px 5px 0;padding-top:12px;border-top:1px solid rgba(255,255,255,.12);'>"
    "<div style='color:#92acb9;font-size:10px;font-weight:700;letter-spacing:1px;'>FIXED PLANT MONITORING</div>"
    "<div style='color:#6b8899;font-size:10px;margin-top:3px;'>v4.0 · PT. Equalindo Makmur Alam Sejahtera</div>"
    "</div>",
    unsafe_allow_html=True
)

# =========================================================
# HERO HEADER
# =========================================================

logo_html = (
    f'<img src="data:image/png;base64,{logo_b64}" alt="EMAS logo">'
    if logo_b64
    else ""
)

st.markdown(f"""
<div class="header-banner">
    {logo_html}
    <div class="header-text">
        <div class="header-kicker">MAINTENANCE INTELLIGENCE PLATFORM · v4.0</div>
        <h1>FIXED PLANT<br>MONITORING</h1>
        <p>CRUSHING PLANT &nbsp;/&nbsp; BARGE LOADING CONVEYOR</p>
    </div>
</div>
""", unsafe_allow_html=True)

st.write("")

# =========================================================
# 1. EXECUTIVE DASHBOARD
# =========================================================

if menu == "Executive Dashboard":
    st.markdown("## 📊 Executive Dashboard")

    activities = read_sql("SELECT * FROM maintenance_activities ORDER BY event_date DESC")
    assets = get_assets()
    wo = read_sql("SELECT * FROM work_orders")
    pm = read_sql("SELECT * FROM pm_plans")
    parts = read_sql("SELECT * FROM spare_parts")

    total_assets = len(assets)
    total_bd = int((activities["category"].astype(str).str.upper() == "BD").sum()) if not activities.empty else 0
    total_wt = int((activities["category"].astype(str).str.upper() == "WT").sum()) if not activities.empty else 0
    total_wo_open = (
        int(wo["status"].astype(str).str.lower().isin(["open", "in progress", "pending"]).sum())
        if not wo.empty else 0
    )
    total_pm_due = 0
    if not pm.empty:
        today_ts = pd.Timestamp(date.today())
        due_col = pd.to_datetime(pm["next_due"], errors="coerce")
        total_pm_due = int(((due_col <= today_ts) & (pm["status"].astype(str).str.lower() == "active")).sum())
    low_stock = int((parts["stock"] <= parts["min_stock"]).sum()) if not parts.empty else 0

    row1 = st.columns(3)
    with row1[0]:
        show_kpi("TOTAL ASSETS", total_assets, "#12b8a6")
    with row1[1]:
        show_kpi("BREAKDOWN (BD)", total_bd, "#ef4444")
    with row1[2]:
        show_kpi("WORK TIME (WT)", total_wt, "#0284c7")

    st.write("")
    row2 = st.columns(3)
    with row2[0]:
        show_kpi("OPEN WORK ORDERS", total_wo_open, "#f59e0b")
    with row2[1]:
        show_kpi("PM DUE", total_pm_due, "#8b5cf6")
    with row2[2]:
        show_kpi("LOW STOCK ITEMS", low_stock, "#ec4899")

    st.divider()
    left, right = st.columns(2)

    with left:
        st.markdown("### BD vs WT")
        if not activities.empty and "category" in activities:
            chart_df = (
                activities["category"].astype(str).str.upper()
                .value_counts().rename_axis("Category").reset_index(name="Total")
            )
            fig = px.pie(chart_df, names="Category", values="Total", hole=0.45, title="Maintenance Activity Distribution")
            fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Belum ada data activity.")

    with right:
        st.markdown("### Breakdown per Plant")
        if not activities.empty:
            bd_df = activities[activities["category"].astype(str).str.upper() == "BD"]
            if not bd_df.empty:
                plant_df = bd_df.groupby("plant").size().reset_index(name="Total BD")
                fig = px.bar(plant_df, x="plant", y="Total BD", color="plant", title="Breakdown berdasarkan Plant")
                fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Belum ada data BD.")
        else:
            st.info("Belum ada data activity.")

    st.markdown("### Recent Maintenance Activities")
    if not activities.empty:
        st.dataframe(activities.head(10), use_container_width=True)
    else:
        st.info("Belum ada aktivitas maintenance.")

# =========================================================
# 2. PLANT / UNIT / EQUIPMENT CONFIGURATION
# =========================================================

elif menu == "Plant Configuration":
    st.markdown("## 🏭 Plant & Equipment Configuration")
    st.caption("Kelola master Plant, Unit, dan Equipment untuk pilihan dropdown operasional.")

    tab_plant, tab_unit, tab_equipment, tab_database = st.tabs([
        "Plant", "Unit", "Equipment", "Database"
    ])

    with tab_plant:
        st.markdown("### Tambah Plant")
        with st.form("master_plant_form"):
            new_plant = st.text_input("Nama Plant", placeholder="Contoh: CPP atau BLC")
            save_plant = st.form_submit_button("Simpan Plant", use_container_width=True)
        if save_plant and new_plant.strip():
            try:
                run_sql(
                    "INSERT INTO plant_master (plant_name) VALUES (:name) ON CONFLICT (plant_name) DO NOTHING",
                    {"name": new_plant.strip().upper()}
                )
                st.success("Plant berhasil disimpan / sudah terdaftar.")
                st.rerun()
            except Exception as e:
                st.error(f"Gagal menyimpan plant: {e}")
        st.dataframe(read_sql("SELECT id, plant_name, active FROM plant_master ORDER BY plant_name"), use_container_width=True)

    with tab_unit:
        plants = read_sql("SELECT id, plant_name FROM plant_master WHERE active=TRUE ORDER BY plant_name")
        if plants.empty:
            st.info("Tambahkan plant terlebih dahulu.")
        else:
            plant_map = dict(zip(plants["plant_name"], plants["id"]))
            with st.form("master_unit_form"):
                chosen_plant = st.selectbox("Plant", list(plant_map.keys()))
                new_unit = st.text_input("Nama Unit", placeholder="Contoh: BLC 01 atau CPP BANGLADESH")
                save_unit = st.form_submit_button("Simpan Unit", use_container_width=True)
            if save_unit and new_unit.strip():
                try:
                    run_sql(
                        "INSERT INTO unit_master (plant_id, unit_name) VALUES (:pid, :name) ON CONFLICT (plant_id, unit_name) DO NOTHING",
                        {"pid": plant_map[chosen_plant], "name": new_unit.strip().upper()}
                    )
                    st.success("Unit berhasil disimpan / sudah terdaftar.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal menyimpan unit: {e}")
        st.dataframe(
            read_sql("SELECT p.plant_name, u.unit_name, u.active FROM unit_master u JOIN plant_master p ON p.id=u.plant_id ORDER BY p.plant_name, u.unit_name"),
            use_container_width=True
        )

    with tab_equipment:
        units = read_sql("SELECT u.id, p.plant_name, u.unit_name FROM unit_master u JOIN plant_master p ON p.id=u.plant_id WHERE u.active=TRUE AND p.active=TRUE ORDER BY p.plant_name, u.unit_name")
        if units.empty:
            st.info("Tambahkan unit terlebih dahulu.")
        else:
            unit_labels = [f"{r.plant_name} | {r.unit_name}" for r in units.itertuples()]
            unit_map = dict(zip(unit_labels, units["id"]))
            with st.form("master_equipment_form"):
                chosen_unit = st.selectbox("Unit", unit_labels)
                equipment_code = st.text_input("Equipment Code", placeholder="Contoh: PC-001")
                equipment_name = st.text_input("Equipment Name", placeholder="Contoh: Primary Crusher 01")
                save_equipment = st.form_submit_button("Simpan Equipment", use_container_width=True)
            if save_equipment:
                if equipment_code.strip() and equipment_name.strip():
                    try:
                        run_sql(
                            "INSERT INTO equipment_master (unit_id, equipment_code, equipment_name) VALUES (:uid, :code, :name) "
                            "ON CONFLICT (equipment_code) DO UPDATE SET unit_id=EXCLUDED.unit_id, equipment_name=EXCLUDED.equipment_name, active=TRUE",
                            {"uid": unit_map[chosen_unit], "code": equipment_code.strip().upper(), "name": equipment_name.strip()}
                        )
                        st.success("Equipment berhasil disimpan.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Gagal menyimpan equipment: {e}")
                else:
                    st.error("Equipment Code dan Equipment Name wajib diisi.")
        st.dataframe(
            read_sql("SELECT p.plant_name, u.unit_name, e.equipment_code, e.equipment_name, e.active FROM equipment_master e JOIN unit_master u ON u.id=e.unit_id JOIN plant_master p ON p.id=u.plant_id ORDER BY p.plant_name, u.unit_name, e.equipment_code"),
            use_container_width=True
        )

    with tab_database:
        st.markdown("### Ringkasan Master Data")
        m_cols = st.columns(3)
        for idx, (label, query) in enumerate([
            ("Total Plant", "SELECT COUNT(*) AS n FROM plant_master WHERE active=TRUE"),
            ("Total Unit", "SELECT COUNT(*) AS n FROM unit_master WHERE active=TRUE"),
            ("Total Equipment", "SELECT COUNT(*) AS n FROM equipment_master WHERE active=TRUE AND unit_id IS NOT NULL")
        ]):
            with m_cols[idx]:
                show_kpi(label, int(read_sql(query).iloc[0]["n"]))
        st.write("")
        st.info("Struktur master data: Plant → Unit → Equipment. Data lama aman dan tidak dihapus.")

# =========================================================
# 3. ASSET REGISTER
# =========================================================

elif menu == "Asset Register":
    st.markdown("## 🏭 Asset Register")

    with st.expander("➕ Tambah Asset Baru", expanded=True):
        with st.form("asset_form"):
            c1, c2 = st.columns(2)
            asset_code = c1.text_input("Asset Code *")
            asset_name_input = c2.text_input("Asset Name *")

            c3, c4 = st.columns(2)
            plant = c3.selectbox("Plant", ["CPP", "BLC", "Crushing Plant", "Conveyor Plant", "Other"])
            location = c4.text_input("Location")

            c5, c6 = st.columns(2)
            criticality = c5.selectbox("Criticality", ["Critical", "High", "Medium", "Low"])
            status = c6.selectbox("Status", ["Active", "Standby", "Under Repair", "Retired"])

            c7, c8 = st.columns(2)
            manufacturer = c7.text_input("Manufacturer")
            model = c8.text_input("Model")

            installation_date = st.date_input("Installation Date", value=None)
            save_asset = st.form_submit_button("💾 Save Asset", use_container_width=True)

        if save_asset:
            if not asset_code.strip() or not asset_name_input.strip():
                st.error("Asset Code dan Asset Name wajib diisi.")
            else:
                try:
                    run_sql("""
                        INSERT INTO assets (
                            asset_code, asset_name, plant, location,
                            criticality, manufacturer, model,
                            installation_date, status
                        )
                        VALUES (
                            :code, :name, :plant, :location,
                            :criticality, :manufacturer, :model,
                            :installation_date, :status
                        )
                        ON CONFLICT (asset_code) DO UPDATE SET
                            asset_name = EXCLUDED.asset_name,
                            plant = EXCLUDED.plant,
                            location = EXCLUDED.location,
                            criticality = EXCLUDED.criticality,
                            manufacturer = EXCLUDED.manufacturer,
                            model = EXCLUDED.model,
                            installation_date = EXCLUDED.installation_date,
                            status = EXCLUDED.status
                    """, {
                        "code": asset_code.strip().upper(),
                        "name": asset_name_input.strip(),
                        "plant": plant,
                        "location": location.strip(),
                        "criticality": criticality,
                        "manufacturer": manufacturer.strip(),
                        "model": model.strip(),
                        "installation_date": installation_date,
                        "status": status
                    })
                    st.success("Asset berhasil disimpan.")
                    st.rerun()
                except Exception as e:
                    st.error(f"Gagal menyimpan asset: {e}")

    st.markdown("### Daftar Asset Terdaftar")
    assets_df = get_assets()
    if not assets_df.empty:
        st.dataframe(assets_df, use_container_width=True)
    else:
        st.info("Belum ada asset terdaftar.")

# =========================================================
# 4. MAINTENANCE ACTIVITY LOG
# =========================================================

elif menu == "Maintenance Activity Log":
    st.markdown("## 🛠️ Maintenance Activity Log")

    plants_df = read_sql("SELECT id, plant_name FROM plant_master WHERE active=TRUE ORDER BY plant_name")
    plant_options = plants_df["plant_name"].tolist() if not plants_df.empty else ["CPP", "BLC"]
    selected_plant = st.selectbox("Pilih Plant", plant_options)

    units_df = read_sql("""
        SELECT u.id, u.unit_name
        FROM unit_master u
        JOIN plant_master p ON p.id = u.plant_id
        WHERE p.plant_name = :plant AND u.active = TRUE
        ORDER BY u.unit_name
    """, {"plant": selected_plant})
    unit_options = units_df["unit_name"].tolist() if not units_df.empty else ["-"]
    selected_unit = st.selectbox("Pilih Unit", unit_options)

    eq_df = read_sql("""
        SELECT e.equipment_code, e.equipment_name
        FROM equipment_master e
        JOIN unit_master u ON u.id = e.unit_id
        JOIN plant_master p ON p.id = u.plant_id
        WHERE p.plant_name = :plant AND u.unit_name = :unit AND e.active = TRUE
        ORDER BY e.equipment_code
    """, {"plant": selected_plant, "unit": selected_unit})

    eq_choices = [f"{r.equipment_code} - {r.equipment_name}" for r in eq_df.itertuples()]
    asset_codes = get_asset_codes()
    all_choices = eq_choices + [c for c in asset_codes if not any(c == x.split(" - ")[0] for x in eq_choices)]

    with st.form("activity_form"):
        c1, c2, c3 = st.columns(3)
        event_date = c1.date_input("Tanggal Kejadian", value=date.today())
        category = c2.selectbox("Kategori", ["BD", "WT", "PM", "CM"])
        technician = c3.text_input("Teknisi / PIC")

        c4, c5 = st.columns(2)
        chosen_eq = c4.selectbox("Equipment / Asset", ["-- Manual --"] + all_choices)
        manual_code = c5.text_input("Kode Asset Manual (jika tidak ada di daftar)")

        c6, c7 = st.columns(2)
        start_time = c6.time_input("Jam Mulai", value=time(7, 0))
        finish_time = c7.time_input("Jam Selesai", value=time(8, 0))

        issue = st.text_input("Issue / Gangguan")
        failure_mode = st.text_input("Failure Mode")
        action = st.text_area("Tindakan Perbaikan / Aktivitas")
        remarks = st.text_area("Remarks / Catatan")
        submitted = st.form_submit_button("💾 Simpan Activity", use_container_width=True)

    if submitted:
        asset_code_val = manual_code.strip().upper()
        if chosen_eq != "-- Manual --":
            asset_code_val = chosen_eq.split(" - ")[0].strip()

        duration = calculate_duration(start_time, finish_time)
        downtime = duration if category == "BD" else 0.0

        try:
            run_sql("""
                INSERT INTO maintenance_activities (
                    event_date, asset_code, location, plant,
                    unit_name, action, issue, category,
                    start_time, finish_time, duration_hours,
                    remarks, failure_mode, downtime_hours, technician
                )
                VALUES (
                    :event_date, :asset_code, :location, :plant,
                    :unit_name, :action, :issue, :category,
                    :start_time, :finish_time, :duration_hours,
                    :remarks, :failure_mode, :downtime_hours, :technician
                )
            """, {
                "event_date": event_date,
                "asset_code": asset_code_val,
                "location": selected_unit,
                "plant": selected_plant,
                "unit_name": selected_unit,
                "action": action.strip(),
                "issue": issue.strip(),
                "category": category,
                "start_time": start_time,
                "finish_time": finish_time,
                "duration_hours": duration,
                "remarks": remarks.strip(),
                "failure_mode": failure_mode.strip(),
                "downtime_hours": downtime,
                "technician": technician.strip()
            })
            st.success(f"Activity tersimpan (Durasi: {duration} jam).")
            st.rerun()
        except Exception as e:
            st.error(f"Gagal menyimpan activity: {e}")

    st.markdown("### Riwayat Maintenance Activity")
    st.dataframe(
        read_sql("SELECT * FROM maintenance_activities ORDER BY event_date DESC, id DESC LIMIT 100"),
        use_container_width=True
    )

# =========================================================
# 5–11. MODULES LANJUTAN
# =========================================================

elif menu == "Maintenance Planner":
    st.markdown("## 📅 Maintenance Planner")
    act_df = read_sql("SELECT event_date, plant, unit_name, asset_code, category, issue, duration_hours, downtime_hours, technician FROM maintenance_activities ORDER BY event_date DESC")
    if not act_df.empty:
        c1, c2 = st.columns(2)
        f_plant = c1.multiselect("Filter Plant", sorted(act_df["plant"].dropna().unique().tolist()))
        f_cat = c2.multiselect("Filter Kategori", sorted(act_df["category"].dropna().unique().tolist()))
        filtered = act_df.copy()
        if f_plant:
            filtered = filtered[filtered["plant"].isin(f_plant)]
        if f_cat:
            filtered = filtered[filtered["category"].isin(f_cat)]
        st.dataframe(filtered, use_container_width=True)
    else:
        st.info("Belum ada data activity.")

elif menu == "Work Order Management":
    st.markdown("## 📋 Work Order Management")
    asset_codes = get_asset_codes()
    with st.form("wo_form"):
        c1, c2, c3 = st.columns(3)
        created_date = c1.date_input("Created Date", value=date.today())
        due_date = c2.date_input("Due Date", value=date.today() + timedelta(days=3))
        priority = c3.selectbox("Priority", ["Critical", "High", "Medium", "Low"])

        c4, c5, c6 = st.columns(3)
        wo_asset = c4.selectbox("Asset Code", [""] + asset_codes)
        wo_type = c5.selectbox("WO Type", ["Corrective", "Preventive", "Inspection", "Shutdown"])
        assigned_to = c6.text_input("Assigned To")

        description = st.text_area("Work Order Description")
        remarks = st.text_input("Remarks")
        save_wo = st.form_submit_button("Buat Work Order", use_container_width=True)

    if save_wo:
        wo_num = make_wo_number()
        try:
            run_sql("""
                INSERT INTO work_orders (
                    wo_number, created_date, due_date, asset_code,
                    wo_type, priority, description, assigned_to, status, remarks
                )
                VALUES (
                    :wo_number, :created_date, :due_date, :asset_code,
                    :wo_type, :priority, :description, :assigned_to, 'Open', :remarks
                )
            """, {
                "wo_number": wo_num,
                "created_date": created_date,
                "due_date": due_date,
                "asset_code": wo_asset,
                "wo_type": wo_type,
                "priority": priority,
                "description": description.strip(),
                "assigned_to": assigned_to.strip(),
                "remarks": remarks.strip()
            })
            st.success(f"Work Order {wo_num} berhasil dibuat.")
            st.rerun()
        except Exception as e:
            st.error(f"Gagal membuat Work Order: {e}")

    st.dataframe(read_sql("SELECT * FROM work_orders ORDER BY id DESC"), use_container_width=True)

elif menu == "Preventive Maintenance":
    st.markdown("## 🔄 Preventive Maintenance")
    asset_codes = get_asset_codes()
    with st.form("pm_form"):
        c1, c2, c3 = st.columns(3)
        pm_code = c1.text_input("PM Code", placeholder="PM-BLC1-001")
        pm_asset = c2.selectbox("Asset Code", [""] + asset_codes)
        interval_days = c3.number_input("Interval (Hari)", min_value=1, value=30)

        c4, c5 = st.columns(2)
        last_done = c4.date_input("Last Done", value=date.today())
        pic = c5.text_input("PIC")

        task = st.text_area("PM Task")
        checklist = st.text_area("Checklist")
        save_pm = st.form_submit_button("Simpan PM Plan", use_container_width=True)

    if save_pm and pm_code.strip():
        next_due = last_done + timedelta(days=int(interval_days))
        try:
            run_sql("""
                INSERT INTO pm_plans (
                    pm_code, asset_code, task, interval_days,
                    last_done, next_due, pic, checklist, status
                )
                VALUES (
                    :pm_code, :asset_code, :task, :interval_days,
                    :last_done, :next_due, :pic, :checklist, 'Active'
                )
                ON CONFLICT (pm_code) DO UPDATE SET
                    asset_code = EXCLUDED.asset_code,
                    task = EXCLUDED.task,
                    interval_days = EXCLUDED.interval_days,
                    last_done = EXCLUDED.last_done,
                    next_due = EXCLUDED.next_due,
                    pic = EXCLUDED.pic,
                    checklist = EXCLUDED.checklist
            """, {
                "pm_code": pm_code.strip().upper(),
                "asset_code": pm_asset,
                "task": task.strip(),
                "interval_days": int(interval_days),
                "last_done": last_done,
                "next_due": next_due,
                "pic": pic.strip(),
                "checklist": checklist.strip()
            })
            st.success("PM Plan berhasil disimpan.")
            st.rerun()
        except Exception as e:
            st.error(f"Gagal menyimpan PM Plan: {e}")

    st.dataframe(read_sql("SELECT * FROM pm_plans ORDER BY next_due ASC"), use_container_width=True)

elif menu == "Reliability Analysis":
    st.markdown("## 📈 Reliability Analysis (BD & Downtime)")
    bd_df = read_sql("""
        SELECT event_date, plant, unit_name, asset_code, issue, failure_mode,
               COALESCE(downtime_hours, duration_hours, 0) AS downtime_h
        FROM maintenance_activities
        WHERE UPPER(category) = 'BD'
        ORDER BY event_date DESC
    """)
    if not bd_df.empty:
        total_bd_events = len(bd_df)
        total_dt = float(pd.to_numeric(bd_df["downtime_h"], errors="coerce").fillna(0).sum())
        mttr = round(total_dt / total_bd_events, 2) if total_bd_events else 0.0

        c1, c2, c3 = st.columns(3)
        with c1:
            show_kpi("TOTAL BREAKDOWN EVENTS", total_bd_events, "#ef4444")
        with c2:
            show_kpi("TOTAL DOWNTIME (HRS)", round(total_dt, 2), "#f59e0b")
        with c3:
            show_kpi("MTTR (HRS)", mttr, "#0284c7")

        st.write("")
        by_asset = (
            bd_df.groupby("asset_code", dropna=False)["downtime_h"]
            .sum().reset_index().sort_values("downtime_h", ascending=False)
        )
        fig = px.bar(by_asset.head(15), x="asset_code", y="downtime_h", title="Top Downtime by Asset Code (Hours)")
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(bd_df, use_container_width=True)
    else:
        st.info("Belum ada catatan Breakdown (BD).")

elif menu == "Spare Parts & Inventory":
    st.markdown("## 📦 Spare Parts & Inventory")
    with st.form("part_form"):
        c1, c2, c3 = st.columns(3)
        part_code = c1.text_input("Part Code")
        part_name = c2.text_input("Part Name")
        unit_measure = c3.text_input("Unit (pcs, kg, set)", value="pcs")

        c4, c5, c6 = st.columns(3)
        stock = c4.number_input("Current Stock", min_value=0.0, step=1.0)
        min_stock = c5.number_input("Min Stock", min_value=0.0, step=1.0)
        storage_loc = c6.text_input("Storage Location")
        save_part = st.form_submit_button("Simpan Spare Part", use_container_width=True)

    if save_part and part_code.strip() and part_name.strip():
        try:
            run_sql("""
                INSERT INTO spare_parts (part_code, part_name, unit, stock, min_stock, storage_location)
                VALUES (:code, :name, :unit, :stock, :min_stock, :loc)
                ON CONFLICT (part_code) DO UPDATE SET
                    part_name = EXCLUDED.part_name,
                    unit = EXCLUDED.unit,
                    stock = EXCLUDED.stock,
                    min_stock = EXCLUDED.min_stock,
                    storage_location = EXCLUDED.storage_location
            """, {
                "code": part_code.strip().upper(),
                "name": part_name.strip(),
                "unit": unit_measure.strip() or "pcs",
                "stock": float(stock),
                "min_stock": float(min_stock),
                "loc": storage_loc.strip()
            })
            st.success("Spare part tersimpan.")
            st.rerun()
        except Exception as e:
            st.error(f"Gagal menyimpan spare part: {e}")

    st.dataframe(read_sql("SELECT * FROM spare_parts ORDER BY part_code"), use_container_width=True)

elif menu == "AI Maintenance Assistant":
    st.markdown("## 🤖 AI Maintenance Assistant")
    st.caption("Ringkasan kondisi aktual dari database tanpa mengubah data.")

    bd_recent = read_sql("""
        SELECT event_date, plant, unit_name, asset_code, issue, failure_mode, downtime_hours
        FROM maintenance_activities
        WHERE UPPER(category) = 'BD'
        ORDER BY event_date DESC, id DESC
        LIMIT 10
    """)
    low_parts = read_sql("SELECT part_code, part_name, stock, min_stock FROM spare_parts WHERE stock <= min_stock")

    if not bd_recent.empty:
        top_issues = bd_recent["issue"].dropna().astype(str).value_counts().head(3).to_dict()
        st.write("**Isu BD terbaru terbanyak:**", top_issues if top_issues else "Belum terklasifikasi")
    else:
        st.write("**Isu BD terbaru:** Tidak ada breakdown tercatat.")

    if not low_parts.empty:
        st.warning(f"Terdapat {len(low_parts)} item spare part pada atau di bawah batas minimum stok.")
        st.dataframe(low_parts, use_container_width=True)
    else:
        st.success("Seluruh item spare part berada di atas minimum stok.")

elif menu == "Reports & Export":
    st.markdown("## 📥 Reports & Export")
    table_choice = st.selectbox(
        "Pilih Tabel",
        ["maintenance_activities", "assets", "work_orders", "pm_plans", "spare_parts", "equipment_master"]
    )
    export_df = read_sql(f"SELECT * FROM {table_choice} ORDER BY 1 DESC")
    st.dataframe(export_df, use_container_width=True)
    if not export_df.empty:
        csv_data = export_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label=f"Download {table_choice}.csv",
            data=csv_data,
            file_name=f"{table_choice}_{date.today()}.csv",
            mime="text/csv",
            use_container_width=True
        )
