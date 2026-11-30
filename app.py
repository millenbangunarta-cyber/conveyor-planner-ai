
import streamlit as st
import pandas as pd
from sqlalchemy import create_engine, text
from datetime import datetime

st.set_page_config(
    page_title="Conveyor Planner AI",
    page_icon="⚙️",
    layout="wide"
)

st.title("⚙️ CONVEYOR PLANNER AI")
st.caption("Maintenance Planning & Reliability Monitoring System")

# DATABASE CONNECTION
@st.cache_resource
def get_engine():
    database_url = st.secrets["DATABASE_URL"]
    return create_engine(database_url, pool_pre_ping=True)

engine = get_engine()

# CREATE DATABASE TABLES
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
            CREATE TABLE IF NOT EXISTS breakdowns (
                id SERIAL PRIMARY KEY,
                event_date DATE NOT NULL,
                asset_code VARCHAR(50) NOT NULL,
                issue TEXT NOT NULL,
                action TEXT,
                status VARCHAR(30),
                start_time TIME,
                finish_time TIME,
                duration_hours NUMERIC(10,2),
                remarks TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """))

initialize_database()

def read_data(query):
    with engine.connect() as conn:
        return pd.read_sql(text(query), conn)

# SIDEBAR MENU
menu = st.sidebar.radio(
    "MENU UTAMA",
    [
        "Dashboard",
        "Data Unit",
        "Breakdown Log"
    ]
)

# DASHBOARD
if menu == "Dashboard":
    st.header("Dashboard Maintenance")

    assets = read_data("SELECT * FROM assets ORDER BY id DESC")
    breakdowns = read_data(
        "SELECT * FROM breakdowns ORDER BY event_date DESC, id DESC"
    )

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Unit", len(assets))
    c2.metric("Total Breakdown", len(breakdowns))

    bd_count = 0
    if not breakdowns.empty:
        bd_count = int((breakdowns["status"] == "BD").sum())

    c3.metric("Status BD", bd_count)

    st.subheader("Riwayat Breakdown Terbaru")
    if breakdowns.empty:
        st.info("Belum ada data breakdown.")
    else:
        st.dataframe(
            breakdowns,
            use_container_width=True,
            hide_index=True
        )

# DATA UNIT
elif menu == "Data Unit":
    st.header("Master Data Unit")

    with st.form("asset_form"):
        st.subheader("Tambah Unit Baru")

        asset_code = st.text_input("Kode Unit", placeholder="Contoh: BLC 01")
        asset_name = st.text_input("Nama Unit", placeholder="Contoh: Belt Conveyor 01")
        plant = st.text_input("Plant", placeholder="Contoh: CPP")
        location = st.text_input("Lokasi")
        criticality = st.selectbox(
            "Criticality",
            ["High", "Medium", "Low"]
        )

        submitted = st.form_submit_button("Simpan Unit")

        if submitted:
            if not asset_code.strip() or not asset_name.strip():
                st.error("Kode unit dan nama unit wajib diisi.")
            else:
                try:
                    with engine.begin() as conn:
                        conn.execute(
                            text("""
                                INSERT INTO assets
                                (asset_code, asset_name, plant, location, criticality)
                                VALUES
                                (:code, :name, :plant, :location, :criticality)
                            """),
                            {
                                "code": asset_code.strip().upper(),
                                "name": asset_name.strip(),
                                "plant": plant.strip(),
                                "location": location.strip(),
                                "criticality": criticality
                            }
                        )
                    st.success("Data unit berhasil disimpan.")
                    st.rerun()
                except Exception as e:
                    st.error("Gagal menyimpan. Pastikan kode unit belum digunakan.")
                    st.caption(str(e))

    st.divider()
    st.subheader("Daftar Unit")

    assets = read_data("SELECT * FROM assets ORDER BY id DESC")

    if assets.empty:
        st.info("Belum ada unit yang terdaftar.")
    else:
        st.dataframe(assets, use_container_width=True, hide_index=True)

# BREAKDOWN LOG
elif menu == "Breakdown Log":
    st.header("Breakdown & Maintenance Log")

    assets = read_data(
        "SELECT asset_code, asset_name FROM assets ORDER BY asset_code"
    )

    if assets.empty:
        st.warning("Tambahkan data unit terlebih dahulu pada menu Data Unit.")
    else:
        asset_options = assets["asset_code"].tolist()

        with st.form("breakdown_form"):
            st.subheader("Input Breakdown")

            event_date = st.date_input("Tanggal Breakdown")
            asset_code = st.selectbox("Pilih Unit", asset_options)
            issue = st.text_input("Problem / Issue")
            action = st.text_area("Tindakan Maintenance")
            status = st.selectbox("Status", ["BD", "Selesai"])

            col1, col2 = st.columns(2)
            start_time = col1.time_input("Jam Mulai")
            finish_time = col2.time_input("Jam Selesai")

            remarks = st.text_area("Remark")

            submitted = st.form_submit_button("Simpan Breakdown")

            if submitted:
                if not issue.strip():
                    st.error("Problem / Issue wajib diisi.")
                else:
                    start_dt = datetime.combine(event_date, start_time)
                    finish_dt = datetime.combine(event_date, finish_time)

                    if finish_dt < start_dt:
                        from datetime import timedelta
                        finish_dt += timedelta(days=1)

                    duration = round(
                        (finish_dt - start_dt).total_seconds() / 3600, 2
                    )

                    try:
                        with engine.begin() as conn:
                            conn.execute(
                                text("""
                                    INSERT INTO breakdowns
                                    (
                                        event_date, asset_code, issue,
                                        action, status, start_time,
                                        finish_time, duration_hours, remarks
                                    )
                                    VALUES
                                    (
                                        :date, :code, :issue,
                                        :action, :status, :start,
                                        :finish, :duration, :remarks
                                    )
                                """),
                                {
                                    "date": event_date,
                                    "code": asset_code,
                                    "issue": issue.strip(),
                                    "action": action.strip(),
                                    "status": status,
                                    "start": start_time,
                                    "finish": finish_time,
                                    "duration": duration,
                                    "remarks": remarks.strip()
                                }
                            )
                        st.success("Breakdown berhasil disimpan ke database.")
                        st.rerun()
                    except Exception as e:
                        st.error("Gagal menyimpan breakdown.")
                        st.caption(str(e))

    st.divider()
    st.subheader("Riwayat Breakdown")

    breakdowns = read_data(
        "SELECT * FROM breakdowns ORDER BY event_date DESC, id DESC"
    )

    if breakdowns.empty:
        st.info("Belum ada riwayat breakdown.")
    else:
        st.dataframe(
            breakdowns,
            use_container_width=True,
            hide_index=True
        )

st.sidebar.divider()
st.sidebar.caption("Conveyor Planner AI | Database: Neon PostgreSQL")
