import streamlit as st
import pandas as pd
from sqlalchemy import create_engine, text
from datetime import datetime, date, time, timedelta

# ==================================================
# CONFIGURATION
# ==================================================
st.set_page_config(
    page_title="Conveyor Planner AI",
    page_icon="⚙️",
    layout="wide"
)

st.title("⚙️ CONVEYOR PLANNER AI")
st.caption("Maintenance Planning & Reliability Monitoring System")

# ==================================================
# DATABASE CONNECTION
# ==================================================
@st.cache_resource
def get_engine():
    database_url = st.secrets["DATABASE_URL"]
    return create_engine(database_url, pool_pre_ping=True)

engine = get_engine()


def initialize_database():
    with engine.begin() as conn:
        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS assets (
                id SERIAL PRIMARY KEY,
                asset_code VARCHAR(50) UNIQUE NOT NULL,
                asset_name VARCHAR(150) NOT NULL,
                plant VARCHAR(100),
                location VARCHAR(100),
                criticality VARCHAR(30),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))

        conn.execute(text("""
            CREATE TABLE IF NOT EXISTS maintenance_activities (
                id SERIAL PRIMARY KEY,
                event_date DATE NOT NULL,
                asset_code VARCHAR(50) NOT NULL,
                location VARCHAR(100),
                plant VARCHAR(100),
                action TEXT,
                issue TEXT NOT NULL,
                category VARCHAR(20) NOT NULL,
                start_time TIME,
                finish_time TIME,
                duration_hours NUMERIC(10,2),
                remarks TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))


initialize_database()


def read_data(query, params=None):
    with engine.connect() as conn:
        return pd.read_sql(text(query), conn, params=params or {})


# ==================================================
# SIDEBAR
# ==================================================
menu = st.sidebar.radio(
    "MAIN MENU",
    [
        "Dashboard",
        "Master Data Unit",
        "Maintenance Activity Log",
        "BD Analysis",
        "WT Analysis",
        "Activity History"
    ]
)

st.sidebar.divider()
st.sidebar.caption("CONVEYOR PLANNER AI")
st.sidebar.caption("Database: Neon PostgreSQL")


# ==================================================
# DASHBOARD
# ==================================================
if menu == "Dashboard":
    st.header("Maintenance Performance Dashboard")

    df = read_data("""
