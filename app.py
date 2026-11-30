        SELECT * FROM maintenance_activities
        ORDER BY event_date DESC, id DESC
    """)
    assets = read_data("SELECT * FROM assets")

    bd = df[df["category"] == "BD"] if not df.empty else df
    wt = df[df["category"] == "WT"] if not df.empty else df

    total_bd = len(bd)
    total_wt = len(wt)

    bd_duration = (
        float(bd["duration_hours"].fillna(0).sum()) if not bd.empty else 0
    )
    wt_duration = (
        float(wt["duration_hours"].fillna(0).sum()) if not wt.empty else 0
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
    c1.metric("BD Duration", f"{bd_duration:.2f} Hours")
    c2.metric("WT Duration", f"{wt_duration:.2f} Hours")

    st.divider()
    if not df.empty:
        st.subheader("BD vs WT")
        summary = pd.DataFrame({
            "Category": ["BD", "WT"],
            "Total": [total_bd, total_wt]
        })
        st.bar_chart(summary.set_index("Category"))

        st.subheader("Latest Maintenance Activities")
        st.dataframe(df.head(15), use_container_width=True, hide_index=True)
    else:
        st.info("Belum ada data maintenance. Silakan input aktivitas pertama.")


# ==================================================
# MASTER DATA UNIT
# ==================================================
elif menu == "Master Data Unit":
    st.header("Master Data Unit")

    with st.form("asset_form"):
        st.subheader("Register New Unit")
        asset_code = st.text_input("Kode Unit", placeholder="Contoh: BLC 01")
        asset_name = st.text_input(
            "Nama Unit", placeholder="Belt Conveyor 01"
        )
        plant = st.text_input("Plant", placeholder="CPP")
        location = st.text_input("Location", placeholder="Conveyor Area")
        criticality = st.selectbox("Criticality", ["High", "Medium", "Low"])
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
                    st.success("Unit berhasil disimpan.")
                    st.rerun()
                except Exception as e:
                    st.error(
                        "Gagal menyimpan. Kode unit mungkin sudah digunakan."
                    )
                    st.caption(str(e))

    st.divider()
    st.subheader("Registered Units")
    assets = read_data("SELECT * FROM assets ORDER BY asset_code")

    if assets.empty:
        st.info("Belum ada unit terdaftar.")
    else:
        st.dataframe(assets, use_container_width=True, hide_index=True)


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

            event_date = st.date_input("DATE", value=date.today())
            asset_code = st.selectbox(
                "UNIT", assets["asset_code"].tolist()
            )
            selected_asset = assets[
                assets["asset_code"] == asset_code
            ].iloc[0]

            location = st.text_input(
                "LOCATION", value=selected_asset["location"] or ""
            )
            plant = st.text_input(
                "PLANT", value=selected_asset["plant"] or ""
            )

            category = st.selectbox(
                "MAINTENANCE CATEGORY",
                ["BD", "WT"],
                format_func=lambda x: (
                    "BREAKDOWN (BD)" if x == "BD" else "WINDOW TIME (WT)"
                )
            )

            action = st.text_area(
                "ACTION",
                placeholder="Contoh: Reposisi alignment gear sprocket"
            )
            issue = st.text_input(
                "ISSUE", placeholder="Contoh: Chain Sprocket"
            )

            st.subheader("Maintenance Time")
            col1, col2 = st.columns(2)
            start_time = col1.time_input("START", value=time(7, 0))
            finish_time = col2.time_input("FINISH", value=time(8, 0))
            remarks = st.text_area("REMARK")

            save_activity = st.form_submit_button("SIMPAN ACTIVITY")
