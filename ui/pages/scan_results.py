import streamlit as st
import pandas as pd
from pathlib import Path
from utils.data_loader import load_dataset

st.set_page_config(page_title="Scan Results", page_icon="📋", layout="wide")

def load_css():
    with open(Path(__file__).resolve().parent.parent / "styles" / "theme.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
load_css()

df = load_dataset()

st.title("📋 Scan Results")

# ========================================
# Filters
# ========================================
col1, col2, col3 = st.columns(3)
risk_filter = col1.multiselect("Risk Score", sorted(df["risk_score"].dropna().unique()), default=sorted(df["risk_score"].dropna().unique()))
category_filter = col2.multiselect("Category", sorted(df["category"].dropna().unique()), default=sorted(df["category"].dropna().unique()))
verdict_filter = col3.multiselect("Final Verdict", sorted(df["final_verdict"].dropna().unique()), default=sorted(df["final_verdict"].dropna().unique()))

filtered = df[df["risk_score"].isin(risk_filter)]
filtered = filtered[filtered["category"].isin(category_filter)]
filtered = filtered[filtered["final_verdict"].isin(verdict_filter)]

search = st.text_input("🔍 Search alert", "")
if search:
    filtered = filtered[filtered["alert"].str.contains(search, case=False, na=False)]

st.success(f"Showing {len(filtered)} alerts")

# ========================================
# Pagination
# ========================================
page_size = st.selectbox("Rows per page", [10, 25, 50, 100], index=1)
total_pages = (len(filtered) - 1) // page_size + 1 if len(filtered) > 0 else 1
page = st.number_input("Page", min_value=1, max_value=total_pages, value=1) if total_pages > 0 else 1
start = (page - 1) * page_size
end = start + page_size
page_data = filtered.iloc[start:end]

# ========================================
# Render Table with Clickable Rows
# ========================================
# We'll create a custom HTML table with buttons.
# In Streamlit, we can use st.button for each row, but it's easier to use a selectbox for quick navigation.
# To implement true clickable rows, we use st.form with a hidden button per row, but that's messy.
# Alternative: use st.dataframe with a column of buttons using st.column_config.
# However, st.column_config doesn't support buttons yet.
# I'll use a "View" button in a separate column using st.button and st.query_params.

cols = ["alert", "category", "risk", "prediction", "final_verdict", "url", "method"]
# We'll add a column for action
display_data = page_data[cols].copy()
display_data["action"] = ""

# We'll rebuild the display using columns
for idx, row in display_data.iterrows():
    cols_row = st.columns([3,1.5,1.5,1,1.5,2,1,1])
    cols_row[0].write(row["alert"])
    cols_row[1].write(row["category"])
    # risk badge
    risk_badge = f"<span class='badge badge-{row['risk'].lower()}'>{row['risk']}</span>"
    cols_row[2].markdown(risk_badge, unsafe_allow_html=True)
    # prediction badge
    pred_badge = f"<span class='badge badge-{'tp' if row['prediction']==1 else 'fp'}'>{'TP' if row['prediction']==1 else 'FP'}</span>"
    cols_row[3].markdown(pred_badge, unsafe_allow_html=True)
    # verdict badge
    verdict_badge = f"<span class='badge badge-{row['final_verdict'].replace(' ','-').lower()}'>{row['final_verdict']}</span>"
    cols_row[4].markdown(verdict_badge, unsafe_allow_html=True)
    cols_row[5].write(row["url"][:30]+"...")
    cols_row[6].write(row["method"])
    if cols_row[7].button("View", key=f"view_{idx}"):
        st.query_params["alert_idx"] = idx
        st.switch_page("pages/alert_details.py")

st.divider()

# Export
csv = filtered.to_csv(index=False).encode("utf-8")
st.download_button("⬇ Download Filtered CSV", data=csv, file_name="scan_results.csv", mime="text/csv")
