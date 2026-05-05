import streamlit as st
import pandas as pd
import json

from database import init_db, save_project, get_projects, load_project
from estimator import process, classify

# ---------------- INIT ----------------
init_db()

st.set_page_config(page_title="Construction Estimator", layout="wide")

st.title("🏗️ Construction Estimation Tool")
st.markdown("### Use & Close Tool (No Login Required)")

# ---------------- USER ----------------
user = "default_user"

# ---------------- INPUT ----------------
project_name = st.text_input("Enter Project Name")
file = st.file_uploader("Upload BOQ (CSV / Excel)", type=["csv", "xlsx"])

# =====================================================
# NEW PROJECT FLOW
# =====================================================
if file and project_name:

    # Read file
    if file.name.endswith("csv"):
        df = pd.read_csv(file)
    else:
        df = pd.read_excel(file)

    # Process
    df = process(df)
    df = classify(df)

    # ---------------- DASHBOARD ----------------
    st.subheader("📊 Project Summary")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Items", len(df))

    with col2:
        st.metric("Total Cost", f"₹ {df['Cost'].sum():,.2f}")

    with col3:
        st.metric("Steel Weight", f"{df['Steel_kg'].sum():,.2f} kg")

    # ---------------- VISUALS ----------------
    st.subheader("🏗️ Category Breakdown")
    st.bar_chart(df["Category"].value_counts())

    st.subheader("📦 Cost Summary")
    st.dataframe(df.groupby("Category")[["Cost", "Steel_kg"]].sum(), use_container_width=True)

    st.subheader("📄 BOQ Preview")
    st.dataframe(df.head(10), use_container_width=True)

    # ---------------- SAVE ----------------
    if st.button("💾 Save Project"):
        save_project(user, project_name, df.to_json(orient="records"))
        st.success("Project saved successfully")

    # ---------------- DOWNLOAD ----------------
    st.download_button(
        "⬇️ Download Report",
        df.to_csv(index=False).encode("utf-8"),
        "boq_report.csv",
        "text/csv"
    )

# =====================================================
# HISTORY DASHBOARD
# =====================================================
st.markdown("---")
st.subheader("📁 Project History")

projects = get_projects(user) or []

if projects:

    history_data = []

    for p in projects:
        name = p[1]
        data = load_project(name)

        if data:

            # ---------------- SAFE LOAD (FIXED CRASH) ----------------
            try:
                df = pd.DataFrame(json.loads(data))
            except:
                try:
                    df = pd.read_json(data)
                except:
                    continue

            history_data.append({
                "Project": name,
                "Total Cost": df["Cost"].sum(),
                "Steel (kg)": df["Steel_kg"].sum()
            })

    history_df = pd.DataFrame(history_data)

    st.dataframe(history_df, use_container_width=True)

    # ---------------- VIEW PROJECT ----------------
    selected = st.selectbox(
        "Select Project to View",
        ["None"] + history_df["Project"].tolist()
    )

    if selected != "None":
        data = load_project(selected)

        try:
            df = pd.DataFrame(json.loads(data))
        except:
            df = pd.read_json(data)

        df = classify(df)

        st.subheader(f"📊 {selected} Details")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Total Cost", f"₹ {df['Cost'].sum():,.2f}")

        with col2:
            st.metric("Steel Weight", f"{df['Steel_kg'].sum():,.2f} kg")

        st.bar_chart(df["Category"].value_counts())
        st.dataframe(df.head(10), use_container_width=True)

else:
    st.info("No saved projects yet")