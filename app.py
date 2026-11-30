
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Conveyor Planner AI",
    page_icon="⚙️",
    layout="wide"
)

st.title("⚙️ CONVEYOR PLANNER AI")
st.caption("Maintenance Planning & Reliability Management System")

st.sidebar.title("MAIN MENU")
menu = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Asset Management",
        "Breakdown Log",
        "Maintenance Planner",
        "Reliability Analysis",
        "AI Assistant"
    ]
)

if menu == "Dashboard":
    st.header("Maintenance Dashboard")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Conveyor", "0")
    c2.metric("Ready for Use", "0")
    c3.metric("Breakdown", "0")
    c4.metric("Open Work Order", "0")

    st.subheader("Plant Monitoring")
    data = pd.DataFrame({
        "Plant": ["CPP", "BLC 01", "BLC 02"],
        "Status": ["No Data", "No Data", "No Data"]
    })
    st.dataframe(data, use_container_width=True)

    st.info("Dashboard siap. Hubungkan database untuk menampilkan data aktual.")

elif menu == "Asset Management":
    st.header("Asset Management")
    st.write("Conveyor equipment registration.")
    with st.form("asset_form"):
        code = st.text_input("Unit Code")
        name = st.text_input("Unit Name")
        plant = st.text_input("Plant")
        location = st.text_input("Location")
        criticality = st.selectbox(
            "Criticality", ["Critical", "High", "Medium", "Low"]
        )
        submit = st.form_submit_button("Save Asset")
        if submit:
            st.success("Form diterima. Database akan dihubungkan pada tahap berikutnya.")

elif menu == "Breakdown Log":
    st.header("Breakdown & Maintenance History")
    with st.form("breakdown_form"):
        unit = st.text_input("Unit Code")
        component = st.text_input("Component")
        issue = st.text_area("Problem / Issue")
        action = st.text_area("Corrective Action")
        status = st.selectbox("Status", ["BD", "RFU", "Monitoring"])
        submit = st.form_submit_button("Save Breakdown")
        if submit:
            st.success("Form diterima. Database akan dihubungkan pada tahap berikutnya.")

elif menu == "Maintenance Planner":
    st.header("Maintenance Planning")
    st.info("Daily, Weekly and Monthly Planning — coming next.")

elif menu == "Reliability Analysis":
    st.header("Reliability Analysis")
    st.info("MTBF, MTTR, Downtime and Pareto Analysis — coming next.")

elif menu == "AI Assistant":
    st.header("AI Planner Assistant")
    question = st.text_area("Ask your maintenance planning question")
    if st.button("Analyze"):
        st.info("AI analysis engine will be integrated in a later phase.")

st.sidebar.divider()
st.sidebar.caption("Conveyor Planner AI | Version 1.0")
