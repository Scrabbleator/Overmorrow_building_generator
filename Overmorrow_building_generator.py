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
    # Automatically finds CSV file in same folder as this script
    here = Path(__file__).parent
    csv_path = here / "Overmorrow_Building_Ledger_v1.csv"
    df = pd.read_csv(csv_path)
    return df

ledger = load_data()







# --- APP TITLE ---
st.title("🏛️ AR.Novelist – Overmorrow Building Generator")
st.caption("Build your city, one story at a time. v1")

# --- SELECTORS ---
districts = sorted(ledger["District"].unique())
selected_district = st.selectbox("Choose a District", districts)

# Filter category list based on district
filtered_df = ledger[ledger["District"] == selected_district]
categories = sorted(filtered_df["Category"].unique())
selected_category = st.selectbox("Choose a Building Category", categories)

# --- GENERATE BUTTON ---
if st.button("Generate Building"):
   subset = ledger[(ledger["District"] == selected_district) &
                   (ledger["Category"] == selected_category)]

   if not subset.empty:
       row = subset.sample(1).iloc[0]
       st.subheader(f"{row['Building Name']}  ({row['Code']})")
       st.write(f"**District:** {row['District']}")
       st.write(f"**Category:** {row['Category']} – {row['Subtype']}")
       st.write(f"**Tagline:** *{row['One-liner']}*")
       st.markdown("---")
       st.write(row["Full Description / Prompt"])
   else:
       st.warning("No matching building found — try another combination!")

# --- FOOTER ---
st.markdown("---")
st.markdown("Developed by **Anselm Rajah** · Co-produced with **ChatGPT**")
