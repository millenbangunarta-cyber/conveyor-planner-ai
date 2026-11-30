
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
# DATABASE
# ==================================================

@st.cache_resource
def get_engine():
    return create_engine(
        st.secrets["DATABASE_URL"],
        pool_pre_ping=True
    )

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
        return pd.read_sql(
            text(query),
            conn,
            params=params or {}
        )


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
        SELECT * FROM maintenance_activities
        ORDER BY event_date DESC, id DESC
    """)

    assets = read_data("SELECT * FROM assets")

    if df.empty:
        bd = df
        wt = df
    else:
        bd = df[df["category"] == "BD"]
        wt = df[df["category"] == "WT"]

    total_bd = len(bd)
    total_wt = len(wt)

    bd_duration = (
        float(bd["duration_hours"].fillna(0).sum())
        if not bd.empty else 0
    )

    wt_duration = (
        float(wt["duration_hours"].fillna(0).sum())
        if not wt.empty else 0
    )

    st.subheader("Maintenance Summary")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Unit", len(assets))
    c2.metric("Total Breakdown", total_bd)
    c3.metric("Total Window Time", total_wt)
    c4.metric("Total Activity", len(df))

    st.divider()

    st.subheader("Maintenance Duration")

    c1, c2 = st.columns(2)

    c1.metric(
        "BD Duration",
        f"{bd_duration:.2f} Hours"
    )

    c2.metric(
        "WT Duration",
        f"{wt_duration:.2f} Hours"
    )

    st.divider()

    if not df.empty:

        st.subheader("BD vs WT")

        summary = pd.DataFrame({
            "Category": ["BD", "WT"],
            "Total": [total_bd, total_wt]
        })

        st.bar_chart(
            summary.set_index("Category")
        )

        st.subheader("Latest Maintenance Activities")

        st.dataframe(
            df.head(15),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("Belum ada data maintenance. Silakan input aktivitas pertama.")


# ==================================================
# MASTER DATA UNIT
# ==================================================

elif menu == "Master Data Unit":

    st.header("Master Data Unit")

    with st.form("asset_form"):

        st.subheader("Register New Unit")

        asset_code = st.text_input(
            "Kode Unit",
            placeholder="Contoh: BLC 01"
        )

        asset_name = st.text_input(
            "Nama Unit",
            placeholder="Belt Conveyor 01"
        )

        plant = st.text_input("Plant", placeholder="CPP")

        location = st.text_input(
            "Location",
            placeholder="Conveyor Area"
        )

        criticality = st.selectbox(
            "Criticality",
            ["High", "Medium", "Low"]
        )

        save_asset = st.form_submit_button("Simpan Unit")

        if save_asset:

            if not asset_code.strip() or not asset_name.strip():
                st.error("Kode unit dan nama unit wajib diisi.")

            else:
                try:
                    with engine.begin() as conn:

                        conn.execute(
                            text("""
                                INSERT INTO assets
                                (
                                    asset_code,
                                    asset_name,
                                    plant,
                                    location,
                                    criticality
                                )
                                VALUES
                                (
                                    :code,
                                    :name,
                                    :plant,
                                    :location,
                                    :criticality
                                )
                            """),
                            {
                                "code": asset_code.strip().upper(),
                                "name": asset_name.strip(),
                                "plant": plant.strip(),
                                "location": location.strip(),
                                "criticality": criticality
                            }
                        )

                    st.success("Unit berhasil disimpan.")
                    st.rerun()

                except Exception as e:
                    st.error("Gagal menyimpan. Kode unit mungkin sudah digunakan.")
                    st.caption(str(e))

    st.divider()

    st.subheader("Registered Units")

    assets = read_data("""
        SELECT * FROM assets
        ORDER BY asset_code
    """)

    if assets.empty:
        st.info("Belum ada unit terdaftar.")
    else:
        st.dataframe(
            assets,
            use_container_width=True,
            hide_index=True
        )


# ==================================================
# MAINTENANCE ACTIVITY LOG
# ==================================================

elif menu == "Maintenance Activity Log":

    st.header("Maintenance Activity Log")

    assets = read_data("""
        SELECT asset_code, asset_name, plant, location
        FROM assets
        ORDER BY asset_code
    """)

    if assets.empty:

        st.warning(
            "Silakan daftarkan unit terlebih dahulu pada Master Data Unit."
        )

    else:

        with st.form("activity_form"):

            st.subheader("Activity Information")

            event_date = st.date_input(
                "DATE",
                value=date.today()
            )

            asset_code = st.selectbox(
                "UNIT",
                assets["asset_code"].tolist()
            )

            selected_asset = assets[
                assets["asset_code"] == asset_code
            ].iloc[0]

            location = st.text_input(
                "LOCATION",
                value=selected_asset["location"] or ""
            )

            plant = st.text_input(
                "PLANT",
                value=selected_asset["plant"] or ""
            )

            category = st.selectbox(
                "MAINTENANCE CATEGORY",
                ["BD", "WT"],
                format_func=lambda x:
                    "BREAKDOWN (BD)" if x == "BD"
                    else "WINDOW TIME (WT)"
            )

            action = st.text_area(
                "ACTION",
                placeholder="Contoh: Reposisi alignment gear sprocket"
            )

            issue = st.text_input(
                "ISSUE",
                placeholder="Contoh: Chain Sprocket"
            )

            st.subheader("Maintenance Time")

            col1, col2 = st.columns(2)

            start_time = col1.time_input(
                "START",
                value=time(7, 0)
            )

            finish_time = col2.time_input(
                "FINISH",
                value=time(8, 0)
            )

            remarks = st.text_area("REMARK")

            save_activity = st.form_submit_button(
                "SIMPAN ACTIVITY"
            )

            if save_activity:

                if not issue.strip():
                    st.error("ISSUE wajib diisi.")

                else:

                    start_dt = datetime.combine(
                        event_date,
                        start_time
                    )

                    finish_dt = datetime.combine(
                        event_date,
                        finish_time
                    )

                    if finish_dt < start_dt:
                        finish_dt += timedelta(days=1)

                    duration = round(
                        (
                            finish_dt - start_dt
                        ).total_seconds() / 3600,
                        2
                    )

                    try:

                        with engine.begin() as conn:

                            conn.execute(
                                text("""
                                    INSERT INTO maintenance_activities
                                    (
                                        event_date,
                                        asset_code,
                                        location,
                                        plant,
                                        action,
                                        issue,
                                        category,
                                        start_time,
                                        finish_time,
                                        duration_hours,
                                        remarks
                                    )
                                    VALUES
                                    (
                                        :event_date,
                                        :asset_code,
                                        :location,
                                        :plant,
                                        :action,
                                        :issue,
                                        :category,
                                        :start_time,
                                        :finish_time,
                                        :duration,
                                        :remarks
                                    )
                                """),
                                {
                                    "event_date": event_date,
                                    "asset_code": asset_code,
                                    "location": location,
                                    "plant": plant,
                                    "action": action,
                                    "issue": issue.strip(),
                                    "category": category,
                                    "start_time": start_time,
                                    "finish_time": finish_time,
                                    "duration": duration,
                                    "remarks": remarks
                                }
                            )

                        st.success(
                            f"Activity {category} berhasil disimpan!"
                        )

                        st.rerun()

                    except Exception as e:

                        st.error("Gagal menyimpan activity.")
                        st.caption(str(e))


# ==================================================
# BREAKDOWN ANALYSIS
# ==================================================

elif menu == "BD Analysis":

    st.header("Breakdown Analysis")

    df = read_data("""
        SELECT *
        FROM maintenance_activities
        WHERE category = 'BD'
        ORDER BY event_date DESC
    """)

    if df.empty:

        st.info("Belum ada data Breakdown.")

    else:

        c1, c2 = st.columns(2)

        c1.metric("Total BD", len(df))

        c2.metric(
            "Total Downtime",
            f"{df['duration_hours'].fillna(0).sum():.2f} Hours"
        )

        st.subheader("Breakdown by Unit")

        unit_summary = (
            df.groupby("asset_code")
            .size()
            .reset_index(name="Total BD")
        )

        st.bar_chart(
            unit_summary.set_index("asset_code")
        )

        st.subheader("Breakdown by Issue")

        issue_summary = (
            df.groupby("issue")
            .size()
            .reset_index(name="Total")
            .sort_values("Total", ascending=False)
        )

        st.dataframe(
            issue_summary,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Breakdown Records")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )


# ==================================================
# WINDOW TIME ANALYSIS
# ==================================================

elif menu == "WT Analysis":

    st.header("Window Time Analysis")

    df = read_data("""
        SELECT *
        FROM maintenance_activities
        WHERE category = 'WT'
        ORDER BY event_date DESC
    """)

    if df.empty:

        st.info("Belum ada data Window Time.")

    else:

        c1, c2 = st.columns(2)

        c1.metric("Total WT Activity", len(df))

        c2.metric(
            "Total WT Duration",
            f"{df['duration_hours'].fillna(0).sum():.2f} Hours"
        )

        st.subheader("WT by Unit")

        unit_summary = (
            df.groupby("asset_code")
            .size()
            .reset_index(name="Total WT")
        )

        st.bar_chart(
            unit_summary.set_index("asset_code")
        )

        st.subheader("WT by Issue")

        issue_summary = (
            df.groupby("issue")
            .size()
            .reset_index(name="Total")
            .sort_values("Total", ascending=False)
        )

        st.dataframe(
            issue_summary,
            use_container_width=True,
            hide_index=True
        )

        st.subheader("Window Time Records")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )


# ==================================================
# ACTIVITY HISTORY
# ==================================================

elif menu == "Activity History":

    st.header("Maintenance Activity History")

    df = read_data("""
        SELECT *
        FROM maintenance_activities
        ORDER BY event_date DESC, id DESC
    """)

    if df.empty:

        st.info("Belum ada riwayat aktivitas.")

    else:

        categories = st.multiselect(
            "Filter Category",
            ["BD", "WT"],
            default=["BD", "WT"]
        )

        units = st.multiselect(
            "Filter Unit",
            sorted(df["asset_code"].dropna().unique().tolist())
        )

        filtered = df[df["category"].isin(categories)]

        if units:
            filtered = filtered[
                filtered["asset_code"].isin(units)
            ]

        st.metric(
            "Total Records",
            len(filtered)
        )

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

        csv = filtered.to_csv(index=False).encode("utf-8-sig")

        st.download_button(
            "Download Excel-Compatible CSV",
            data=csv,
            file_name="conveyor_maintenance_history.csv",
            mime="text/csv"
        )

</>
