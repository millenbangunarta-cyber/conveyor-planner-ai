
import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine, text
from datetime import datetime, date, time, timedelta

# =====================================================
# PAGE CONFIG
# =====================================================
st.set_page_config(
    page_title="PT Equalindo Makmur Alam Sejahtera",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# CUSTOM INTERFACE
# =====================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #f1f5fa;
}

.block-container {
    padding-top: 1.5rem;
    max-width: 1500px;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg,#101d35,#1b3b65);
}

[data-testid="stSidebar"] * {
    color: white !important;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background: rgba(255,255,255,.07);
    border-radius: 10px;
    padding: 10px;
    margin: 4px 0;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: rgba(30,144,255,.35);
}

.hero {
    background: linear-gradient(110deg,#132744,#20578f,#1686c9);
    padding: 28px;
    border-radius: 18px;
    color: white;
    margin-bottom: 24px;
    box-shadow: 0 8px 25px rgba(20,60,100,.15);
}

.hero h1 {
    color: white !important;
    font-size: 30px;
    font-weight: 800;
    margin: 0;
}

.hero p {
    color: #d9eaff;
    margin: 8px 0 0 0;
}

.eyebrow {
    color: #8ccaff;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 2px;
    margin-bottom: 8px;
}

.kpi {
    background: white;
    border: 1px solid #e3eaf3;
    border-radius: 15px;
    padding: 18px;
    min-height: 120px;
    box-shadow: 0 5px 16px rgba(20,40,70,.05);
}

.kpi-label {
    color: #73829a;
    font-size: 12px;
    font-weight: 700;
}

.kpi-value {
    color: #172b4d;
    font-size: 29px;
    font-weight: 800;
    margin-top: 10px;
}

.kpi-note {
    color: #95a2b3;
    font-size: 11px;
    margin-top: 5px;
}

.section-label {
    color: #61738d;
    font-size: 11px;
    font-weight: 800;
    letter-spacing: 1.5px;
    margin: 12px 0;
}

div[data-testid="stForm"] {
    background: white;
    border: 1px solid #e3eaf3;
    border-radius: 15px;
    padding: 20px;
}

[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e3eaf3;
    border-radius: 13px;
    padding: 14px;
}

.stButton button,
.stFormSubmitButton button,
.stDownloadButton button {
    border-radius: 10px;
    font-weight: 700;
    min-height: 42px;
}

.stFormSubmitButton button {
    background: linear-gradient(100deg,#1769aa,#258fe0);
    color: white;
    border: none;
}

[data-testid="stDataFrame"] {
    border-radius: 12px;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# REUSABLE FUNCTIONS
# =====================================================
def hero(title, subtitle, label="CONVEYOR PLANNER AI"):
    st.markdown(f"""
    <div class="hero">
        <div class="eyebrow">{label}</div>
        <h1>{title}</h1>
        <p>{subtitle}</p>
    </div>
    """, unsafe_allow_html=True)


def section(title):
    st.markdown(
        f'<div class="section-label">{title}</div>',
        unsafe_allow_html=True
    )


def kpi(label, value, note, icon, color):
    st.markdown(f"""
    <div class="kpi">
        <div style="display:flex;justify-content:space-between">
            <span class="kpi-label">{label}</span>
            <span style="font-size:23px;color:{color}">{icon}</span>
        </div>
        <div class="kpi-value">{value}</div>
        <div class="kpi-note">{note}</div>
    </div>
    """, unsafe_allow_html=True)


def safe_text(value):
    if pd.isna(value):
        return ""
    return str(value)


def hours(value):
    return f"{float(value or 0):,.2f} Hours"


# =====================================================
# DATABASE CONNECTION
# =====================================================
@st.cache_resource
def get_engine():
    database_url = st.secrets["DATABASE_URL"]
    return create_engine(
        database_url,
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


# =====================================================
# SIDEBAR
# =====================================================
with st.sidebar:

    st.markdown("""
    <div style="padding:10px 5px 20px 5px">
        <div style="font-size:35px">⚙️</div>
        <div style="font-size:20px;font-weight:800">
            CONVEYOR
        </div>
        <div style="font-size:20px;font-weight:800;color:#62b5ff">
            PLANNER AI
        </div>
        <div style="font-size:10px;letter-spacing:1px">
            MAINTENANCE MANAGEMENT SYSTEM
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    menu = st.radio(
        "MAIN MENU",
        [
            "📊 Dashboard",
            "🏭 Master Data Unit",
            "📝 Maintenance Activity",
            "🔴 BD Analysis",
            "🟠 WT Analysis",
            "📚 Activity History"
        ],
        label_visibility="visible"
    )

    st.divider()

    st.caption("🟢 Neon PostgreSQL")
    st.caption("🌐 Web-based system")
    st.caption("VERSION 2.0")


# =====================================================
# DASHBOARD
# =====================================================
if menu == "📊 Dashboard":

    hero(
        "Maintenance Dashboard",
        "Monitoring performa maintenance conveyor dan crushing plant."
    )

    df = read_data("""
        SELECT *
        FROM maintenance_activities
        ORDER BY event_date DESC, id DESC
    """)

    assets = read_data("""
        SELECT * FROM assets
        ORDER BY asset_code
    """)

    if not df.empty:
        bd = df[df["category"] == "BD"]
        wt = df[df["category"] == "WT"]
    else:
        bd = df.copy()
        wt = df.copy()

    total_bd = len(bd)
    total_wt = len(wt)

    bd_hours = (
        bd["duration_hours"].fillna(0).sum()
        if not bd.empty else 0
    )

    wt_hours = (
        wt["duration_hours"].fillna(0).sum()
        if not wt.empty else 0
    )

    section("KEY PERFORMANCE INDICATORS")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        kpi(
            "TOTAL UNIT",
            len(assets),
            "Registered equipment",
            "🏭",
            "#2589d8"
        )

    with c2:
        kpi(
            "BREAKDOWN",
            total_bd,
            "Total BD records",
            "🔴",
            "#e05252"
        )

    with c3:
        kpi(
            "WINDOW TIME",
            total_wt,
            "Total WT records",
            "🟠",
            "#e99a32"
        )

    with c4:
        kpi(
            "TOTAL ACTIVITY",
            len(df),
            "All maintenance records",
            "📋",
            "#269b78"
        )

    st.write("")

    section("MAINTENANCE DURATION")

    c1, c2 = st.columns(2)

    with c1:
        kpi(
            "BD ACTIVITY DURATION",
            hours(bd_hours),
            "Accumulated BD activity duration",
            "⏱️",
            "#e05252"
        )

    with c2:
        kpi(
            "WT ACTIVITY DURATION",
            hours(wt_hours),
            "Accumulated WT activity duration",
            "🛠️",
            "#e99a32"
        )

    st.write("")

    if not df.empty:

        left, right = st.columns(2)

        with left:

            section("BREAKDOWN VS WINDOW TIME")

            chart = pd.DataFrame({
                "Category": ["Breakdown", "Window Time"],
                "Total": [total_bd, total_wt]
            })

            fig = px.pie(
                chart,
                names="Category",
                values="Total",
                hole=0.55,
                color="Category",
                color_discrete_map={
                    "Breakdown": "#e05252",
                    "Window Time": "#e99a32"
                }
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with right:

            section("MAINTENANCE TREND")

            trend = df.copy()
            trend["event_date"] = pd.to_datetime(
                trend["event_date"]
            )

            trend["Tanggal"] = trend["event_date"].dt.date

            trend = (
                trend.groupby(["Tanggal", "category"])
                .size()
                .reset_index(name="Total")
            )

            fig = px.bar(
                trend,
                x="Tanggal",
                y="Total",
                color="category",
                barmode="group",
                color_discrete_map={
                    "BD": "#e05252",
                    "WT": "#e99a32"
                }
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        section("LATEST MAINTENANCE ACTIVITIES")

        st.dataframe(
            df.head(10),
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "Belum ada data maintenance. "
            "Silakan daftarkan unit dan input aktivitas pertama."
        )


# =====================================================
# MASTER DATA UNIT
# =====================================================
elif menu == "🏭 Master Data Unit":

    hero(
        "Master Data Unit",
        "Registrasi dan pengelolaan equipment."
    )

    left, right = st.columns([1, 1.4])

    with left:

        section("REGISTER NEW EQUIPMENT")

        with st.form("asset_form"):

            asset_code = st.text_input(
                "KODE UNIT",
                placeholder="BLC 01"
            )

            asset_name = st.text_input(
                "NAMA UNIT",
                placeholder="Belt Conveyor 01"
            )

            plant = st.text_input(
                "PLANT",
                placeholder="CPP"
            )

            location = st.text_input(
                "LOCATION",
                placeholder="Conveyor Area"
            )

            criticality = st.selectbox(
                "CRITICALITY",
                ["High", "Medium", "Low"]
            )

            save_asset = st.form_submit_button(
                "➕ SIMPAN UNIT",
                type="primary",
                use_container_width=True
            )

            if save_asset:

                if not asset_code.strip() or not asset_name.strip():

                    st.error(
                        "Kode unit dan nama unit wajib diisi."
                    )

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

                        st.error(
                            "Gagal menyimpan. "
                            "Kode unit mungkin sudah digunakan."
                        )

                        st.caption(str(e))

    with right:

        section("EQUIPMENT REGISTER")

        assets = read_data("""
            SELECT *
            FROM assets
            ORDER BY asset_code
        """)

        if assets.empty:

            st.info("Belum ada unit terdaftar.")

        else:

            c1, c2 = st.columns(2)

            c1.metric("TOTAL UNIT", len(assets))

            c2.metric(
                "HIGH CRITICALITY",
                int((assets["criticality"] == "High").sum())
            )

            st.dataframe(
                assets[
                    [
                        "asset_code",
                        "asset_name",
                        "plant",
                        "location",
                        "criticality"
                    ]
                ],
                use_container_width=True,
                hide_index=True
            )


# =====================================================
# MAINTENANCE ACTIVITY
# =====================================================
elif menu == "📝 Maintenance Activity":

    hero(
        "Maintenance Activity Log",
        "Pencatatan pekerjaan Breakdown dan Window Time."
    )

    assets = read_data("""
        SELECT asset_code, asset_name, plant, location
        FROM assets
        ORDER BY asset_code
    """)

    if assets.empty:

        st.warning(
            "Daftarkan unit terlebih dahulu pada Master Data Unit."
        )

    else:

        st.markdown(
            "🔴 **BD:** Gangguan atau kerusakan tidak terencana  "
            " |  🟠 **WT:** Pekerjaan dalam jadwal window maintenance"
        )

        with st.form("activity_form"):

            section("01 / ACTIVITY INFORMATION")

            c1, c2, c3 = st.columns(3)

            event_date = c1.date_input(
                "DATE",
                value=date.today()
            )

            asset_code = c2.selectbox(
                "UNIT",
                assets["asset_code"].tolist()
            )

            category = c3.selectbox(
                "CATEGORY",
                ["BD", "WT"],
                format_func=lambda x:
                    "🔴 BREAKDOWN (BD)"
                    if x == "BD"
                    else "🟠 WINDOW TIME (WT)"
            )

            selected_asset = assets[
                assets["asset_code"] == asset_code
            ].iloc[0]

            c1, c2 = st.columns(2)

            location = c1.text_input(
                "LOCATION",
                value=safe_text(selected_asset["location"])
            )

            plant = c2.text_input(
                "PLANT",
                value=safe_text(selected_asset["plant"])
            )

            action = st.text_area(
                "ACTION / PEKERJAAN",
                placeholder="Contoh: Reposisi alignment gear sprocket"
            )

            issue = st.text_input(
                "ISSUE / COMPONENT",
                placeholder="Contoh: Chain Sprocket"
            )

            st.divider()

            section("02 / MAINTENANCE TIME")

            c1, c2 = st.columns(2)

            start_time = c1.time_input(
                "START",
                value=time(7, 0)
            )

            finish_time = c2.time_input(
                "FINISH",
                value=time(8, 0)
            )

            remarks = st.text_area(
                "REMARK"
            )

            save_activity = st.form_submit_button(
                "💾 SIMPAN ACTIVITY",
                type="primary",
                use_container_width=True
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
                        (finish_dt - start_dt).total_seconds() / 3600,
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
                            f"Activity {category} berhasil disimpan."
                        )

                        st.rerun()

                    except Exception as e:

                        st.error("Gagal menyimpan activity.")
                        st.caption(str(e))


# =====================================================
# BREAKDOWN ANALYSIS
# =====================================================
elif menu == "🔴 BD Analysis":

    hero(
        "Breakdown Analysis",
        "Analisis gangguan berdasarkan unit dan jenis kerusakan.",
        "RELIABILITY MONITORING"
    )

    df = read_data("""
        SELECT *
        FROM maintenance_activities
        WHERE category = 'BD'
        ORDER BY event_date DESC
    """)

    if df.empty:

        st.info("Belum ada data Breakdown.")

    else:

        c1, c2, c3 = st.columns(3)

        with c1:
            kpi(
                "TOTAL BD",
                len(df),
                "Breakdown records",
                "🔴",
                "#e05252"
            )

        with c2:
            kpi(
                "ACTIVITY DURATION",
                hours(df["duration_hours"].fillna(0).sum()),
                "Durasi aktivitas BD",
                "⏱️",
                "#d47b32"
            )

        with c3:
            kpi(
                "AFFECTED UNIT",
                df["asset_code"].nunique(),
                "Unit terdampak",
                "🏭",
                "#2589d8"
            )

        left, right = st.columns(2)

        with left:

            section("BREAKDOWN BY UNIT")

            unit_summary = (
                df.groupby("asset_code")
                .size()
                .reset_index(name="Total BD")
                .sort_values("Total BD", ascending=False)
            )

            fig = px.bar(
                unit_summary,
                x="asset_code",
                y="Total BD",
                color="Total BD",
                color_continuous_scale=["#ffcaca", "#d94343"]
            )

            fig.update_layout(
                coloraxis_showscale=False
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with right:

            section("BREAKDOWN BY ISSUE")

            issue_summary = (
                df.groupby("issue")
                .size()
                .reset_index(name="Total")
                .sort_values("Total", ascending=True)
            )

            fig = px.bar(
                issue_summary,
                x="Total",
                y="issue",
                orientation="h",
                color="Total",
                color_continuous_scale=["#ffcaca", "#d94343"]
            )

            fig.update_layout(
                coloraxis_showscale=False,
                yaxis_title=""
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        section("BREAKDOWN RECORDS")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Catatan: Durasi di atas adalah durasi aktivitas "
            "berdasarkan START-FINISH, bukan otomatis downtime produksi."
        )


# =====================================================
# WINDOW TIME ANALYSIS
# =====================================================
elif menu == "🟠 WT Analysis":

    hero(
        "Window Time Analysis",
        "Monitoring pekerjaan maintenance dalam waktu window.",
        "PLANNED MAINTENANCE"
    )

    df = read_data("""
        SELECT *
        FROM maintenance_activities
        WHERE category = 'WT'
        ORDER BY event_date DESC
    """)

    if df.empty:

        st.info("Belum ada data Window Time.")

    else:

        c1, c2, c3 = st.columns(3)

        with c1:
            kpi(
                "TOTAL WT",
                len(df),
                "WT activity records",
                "🟠",
                "#e99a32"
            )

        with c2:
            kpi(
                "WT DURATION",
                hours(df["duration_hours"].fillna(0).sum()),
                "Total durasi aktivitas",
                "⏱️",
                "#2589d8"
            )

        with c3:
            kpi(
                "INVOLVED UNIT",
                df["asset_code"].nunique(),
                "Unit terlibat",
                "🏭",
                "#269b78"
            )

        left, right = st.columns(2)

        with left:

            section("WINDOW TIME BY UNIT")

            unit_summary = (
                df.groupby("asset_code")
                .size()
                .reset_index(name="Total WT")
                .sort_values("Total WT", ascending=False)
            )

            fig = px.bar(
                unit_summary,
                x="asset_code",
                y="Total WT",
                color="Total WT",
                color_continuous_scale=["#ffe5bd", "#e99a32"]
            )

            fig.update_layout(
                coloraxis_showscale=False
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        with right:

            section("WINDOW TIME BY ISSUE")

            issue_summary = (
                df.groupby("issue")
                .size()
                .reset_index(name="Total")
                .sort_values("Total", ascending=True)
            )

            fig = px.bar(
                issue_summary,
                x="Total",
                y="issue",
                orientation="h",
                color="Total",
                color_continuous_scale=["#ffe5bd", "#e99a32"]
            )

            fig.update_layout(
                coloraxis_showscale=False,
                yaxis_title=""
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        section("WINDOW TIME RECORDS")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )


# =====================================================
# ACTIVITY HISTORY
# =====================================================
elif menu == "📚 Activity History":

    hero(
        "Activity History",
        "Riwayat seluruh pekerjaan maintenance dengan filter data."
    )

    df = read_data("""
        SELECT *
        FROM maintenance_activities
        ORDER BY event_date DESC, id DESC
    """)

    if df.empty:

        st.info("Belum ada riwayat aktivitas.")

    else:

        section("FILTER DATA")

        c1, c2, c3 = st.columns(3)

        categories = c1.multiselect(
            "CATEGORY",
            ["BD", "WT"],
            default=["BD", "WT"]
        )

        unit_options = sorted(
            df["asset_code"].dropna().unique().tolist()
        )

        units = c2.multiselect(
            "UNIT",
            unit_options
        )

        min_date = pd.to_datetime(
            df["event_date"]
        ).min().date()

        max_date = pd.to_datetime(
            df["event_date"]
        ).max().date()

        date_range = c3.date_input(
            "DATE RANGE",
            value=(min_date, max_date)
        )

        filtered = df[
            df["category"].isin(categories)
        ].copy()

        if units:
            filtered = filtered[
                filtered["asset_code"].isin(units)
            ]

        if isinstance(date_range, tuple) and len(date_range) == 2:

            dates = pd.to_datetime(
                filtered["event_date"]
            ).dt.date

            filtered = filtered[
                (dates >= date_range[0]) &
                (dates <= date_range[1])
            ]

        st.write("")

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "TOTAL RECORDS",
            len(filtered)
        )

        c2.metric(
            "BREAKDOWN",
            int((filtered["category"] == "BD").sum())
        )

        c3.metric(
            "WINDOW TIME",
            int((filtered["category"] == "WT").sum())
        )

        section("MAINTENANCE RECORDS")

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True,
            height=450
        )

        csv_data = filtered.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            "⬇️ DOWNLOAD DATA CSV",
            data=csv_data,
            file_name="conveyor_maintenance_history.csv",
            mime="text/csv",
            use_container_width=True
        )


# =====================================================
# FOOTER
# =====================================================
st.markdown("""
<div style="
text-align:center;
color:#9aa8ba;
font-size:11px;
padding:30px 0 5px 0;
">
CONVEYOR PLANNER AI |
MAINTENANCE PLANNING & RELIABILITY MONITORING
</div>
""", unsafe_allow_html=True)
