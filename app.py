import streamlit as st
import pandas as pd
import io

st.set_page_config(page_title="Inventory Dashboard", layout="wide")

st.title("💎 Inventory Dashboard")

# Upload file
uploaded_file = st.file_uploader("Upload Excel File", type=["xlsx"])

if uploaded_file:

    df = pd.read_excel(uploaded_file)

    # -------------------------------
    # CLEAN DATA
    df.columns = df.columns.str.strip()
    df['Shade'] = df['Shade'].astype(str).str.strip()

    # -------------------------------
    # TOTAL STOCK
    location_summary = df['Stone Location'].value_counts().to_dict()

    # -------------------------------
    # AVAILABLE STOCK
    valid_status = [
        'Available to Use',
        'Consignment-In',
        'In Stock',
        'Memo-In',
        'On Hold'
    ]

    available_df = df[
        (df['Status'].isin(valid_status)) &
        (df['Publish'] == True)
    ]

    available_counts = available_df['Stone Location'].value_counts().to_dict()

    # -------------------------------
    # NO BGM LOGIC
    marked_shades = [
        'Brown', 'Faint Brown', 'Green', 'Grey', 'Mixed',
        'Mixed Green', '2', 'Pink', 'Very Light Brown', 'Very Light Mixed'
    ]

    marked_df = df[df['Shade'].isin(marked_shades)]
    pending_df = df[df['Shade'].isin(['No Data', ''])]

    marked_counts = marked_df['Stone Location'].value_counts().to_dict()
    pending_counts = pending_df['Stone Location'].value_counts().to_dict()

    # -------------------------------
    # SUMMARY TABLE

    locations = ['HK', 'IND', 'USA']

    def get_counts(count_dict):
        return [count_dict.get(loc, 0) for loc in locations]

    summary_data = [
        ["Total Stones"] + get_counts(location_summary),
        ["Available Stocks"] + get_counts(available_counts),
        ["NO BGM - Marked"] + get_counts(marked_counts),
        ["NO BGM - Pending"] + get_counts(pending_counts),
    ]

    summary_df = pd.DataFrame(summary_data, columns=["Category"] + locations)

    st.subheader("📊 Summary Table")
    st.dataframe(summary_df, use_container_width=True)

    # -------------------------------
    # LOCATION FILTER (NEW 🔥)

    st.subheader("📍 Location-wise Data")

    locations_available = df['Stone Location'].dropna().unique()
    selected_location = st.selectbox("Select Location", locations_available)

    # Filtered data
    available_loc = available_df[available_df['Stone Location'] == selected_location]
    marked_loc = marked_df[marked_df['Stone Location'] == selected_location]
    pending_loc = pending_df[pending_df['Stone Location'] == selected_location]

    # -------------------------------
    # DISPLAY IN TABS (NEW 🔥)

    st.subheader(f"📊 Data for {selected_location}")

    tab1, tab2, tab3 = st.tabs(["Available", "NO BGM Marked", "NO BGM Pending"])

    with tab1:
        st.write(f"Available Stones: {len(available_loc)}")
        st.dataframe(available_loc, use_container_width=True)

    with tab2:
        st.write(f"Marked Stones: {len(marked_loc)}")
        st.dataframe(marked_loc, use_container_width=True)

    with tab3:
        st.write(f"Pending Stones: {len(pending_loc)}")
        st.dataframe(pending_loc, use_container_width=True)

    # -------------------------------
    # DOWNLOAD LOCATION REPORT (NEW 🔥)

    st.subheader("⬇ Download Location Report")

    buffer = io.BytesIO()

    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
        available_loc.to_excel(writer, sheet_name='Available', index=False)
        marked_loc.to_excel(writer, sheet_name='NO_BGM_Marked', index=False)
        pending_loc.to_excel(writer, sheet_name='NO_BGM_Pending', index=False)

    st.download_button(
        label="Download Selected Location Report",
        data=buffer.getvalue(),
        file_name=f"{selected_location}_Report.xlsx"
    )

    # -------------------------------
    # FULL DOWNLOAD

    st.subheader("⬇ Download Full Report")

    output_buffer = io.BytesIO()

    with pd.ExcelWriter(output_buffer, engine='openpyxl') as writer:
        summary_df.to_excel(writer, sheet_name='Summary', index=False)
        available_df.to_excel(writer, sheet_name='Available', index=False)
        marked_df.to_excel(writer, sheet_name='NO_BGM_Marked', index=False)
        pending_df.to_excel(writer, sheet_name='NO_BGM_Pending', index=False)

    st.download_button(
        label="Download Full Excel Report",
        data=output_buffer.getvalue(),
        file_name="Inventory_Report.xlsx"
    )