# overmorrow_building_generator.py
# AR.Novelist – Overmorrow Building Generator v1
# Co-produced with ChatGPT

import streamlit as st
import pandas as pd
from pathlib import Path
import random

# --- LOAD DATA ---
@st.cache_data
def load_data():
    here = Path(__file__).parent
    csv_path = here / "Overmorrow_Building_Ledger_v1.csv"
    return pd.read_csv(csv_path)

ledger = load_data()

st.title("🏛️ AR.Novelist – Overmorrow Building Generator")
st.caption("Build your city, one story at a time. v1 (global categories & subtypes)")

# --- GLOBAL MENUS (not filtered by district) ---
districts = sorted(ledger["District"].unique())
categories_all = sorted(ledger["Category"].unique())

col1, col2 = st.columns(2)
with col1:
    selected_district = st.selectbox("District", districts)
with col2:
    selected_category = st.selectbox("Building Category", categories_all)

# Subtype menu is based only on the chosen category (global, not district-filtered)
subtypes_for_category = sorted(
    ledger.loc[ledger["Category"] == selected_category, "Subtype"].dropna().unique()
)
selected_subtype = st.selectbox(
    "Subtype", subtypes_for_category if subtypes_for_category else ["(none)"]
)

allow_fallback = st.checkbox("Allow smart fallback if no exact match", value=True)

st.markdown("---")

# --- GENERATE ---
if st.button("Generate Building"):
    # Try exact match: district + category + subtype
    q = (ledger["District"] == selected_district) & (ledger["Category"] == selected_category)
    if selected_subtype != "(none)":
        q = q & (ledger["Subtype"] == selected_subtype)
    exact = ledger[q]

    picked = None
    reason = "Exact match"

    if not exact.empty:
        picked = exact.sample(1).iloc[0]
    elif allow_fallback:
        # 1) Relax subtype: district + category, any subtype
        relaxed_dc = ledger[(ledger["District"] == selected_district) &
                            (ledger["Category"] == selected_category)]
        if not relaxed_dc.empty:
            picked = relaxed_dc.sample(1).iloc[0]
            reason = "Fallback: no exact subtype in this district; used another subtype from same category"

        # 2) If still empty, relax to category-only (any district)
        if picked is None:
            any_cat = ledger[ledger["Category"] == selected_category]
            if not any_cat.empty:
                picked = any_cat.sample(1).iloc[0]
                reason = "Fallback: no entries for that category in this district; used same category from another district"

        # 3) Last resort: anything in chosen district
        if picked is None:
            any_in_district = ledger[ledger["District"] == selected_district]
            if not any_in_district.empty:
                picked = any_in_district.sample(1).iloc[0]
                reason = "Fallback: no rows for that category; used another building in this district"

        # 4) Truly empty? pick any
        if picked is None and not ledger.empty:
            picked = ledger.sample(1).iloc[0]
            reason = "Fallback: ledger has no matching rows; showing a random building"

    if picked is not None:
        st.subheader(f"{picked['Building Name']}  ({picked['Code']})")
        st.write(f"**District:** {picked['District']}")
        st.write(f"**Category:** {picked['Category']} – {picked['Subtype']}")
        st.write(f"**Tagline:** *{picked['One-liner']}*")
        st.markdown("---")
        st.write(picked["Full Description / Prompt"])
        if reason != "Exact match":
            st.info(reason)
    else:
        st.warning("No buildings found yet. Add more rows to the CSV for this combination.")

# --- FOOTER ---
st.markdown("---")
st.markdown("Developed by **Anselm Rajah** · Co-produced with **ChatGPT**")

