import streamlit as st
import pandas as pd
import json
import os
import re

st.set_page_config(layout="wide", page_title="Awesome Systematic Trading Dashboard")

st.title("📈 Awesome Systematic Trading")
st.markdown("A dashboard exploring the [awesome-systematic-trading](https://github.com/paperswithbacktest/awesome-systematic-trading) repository.")

@st.cache_data
def load_data():
    filepath = 'static/parsed_data.json'
    if not os.path.exists(filepath):
        st.error(f"Data file not found at {filepath}. Please run the parser script first.")
        return []
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)

data = load_data()

if not data:
    st.stop()

# Sidebar for navigation
st.sidebar.title("Navigation")
categories = [cat['name'] for cat in data]
selected_category = st.sidebar.selectbox("Select Category", categories)

# Function to safely create a clickable link
def make_clickable(link, text="Link"):
    if pd.isna(link) or link == "":
        return text
    return f'<a href="{link}" target="_blank">{text}</a>'

# Display selected category
for cat in data:
    if cat['name'] == selected_category:
        st.header(cat['name'])

        # Convert items to DataFrame for nicer display
        items = cat['items']

        if not items:
            st.info("No items found in this category.")
            continue

        df = pd.DataFrame(items)

        # Format the dataframe depending on available columns
        columns_to_display = []
        if 'Name' in df.columns:
            columns_to_display.append('Name')
            df['Name'] = df.apply(lambda row: make_clickable(row['Link'], row['Name']) if 'Link' in row and pd.notna(row['Link']) and row['Link'] != "" else row['Name'], axis=1)

        if 'Description' in df.columns:
            columns_to_display.append('Description')
        if 'Sharpe Ratio' in df.columns:
            columns_to_display.append('Sharpe Ratio')
        if 'Volatility' in df.columns:
            columns_to_display.append('Volatility')
        if 'Rebalancing' in df.columns:
            columns_to_display.append('Rebalancing')
        if 'Implementation' in df.columns:
            columns_to_display.append('Implementation')
        if 'Source' in df.columns:
            df['Source'] = df['Source'].apply(lambda x: make_clickable(re.search(r'\((.*?)\)', x).group(1), 'Source') if isinstance(x, str) and re.search(r'\((.*?)\)', x) else x)
            columns_to_display.append('Source')

        if 'Repo_Path' in df.columns:
            def format_stars(x):
                if pd.isna(x):
                    return ""
                if '/' in str(x) and not str(x).startswith('!'):
                    return f'<img src="https://badgen.net/github/stars/{x}" alt="stars">'
                return str(x)
            df['GitHub Stars'] = df['Repo_Path'].apply(format_stars)
            columns_to_display.append('GitHub Stars')

        if 'Rating' in df.columns:
             columns_to_display.append('Rating')

        if 'Reviews' in df.columns:
             columns_to_display.append('Reviews')

        # Drop any empty columns
        cols = [c for c in columns_to_display if c in df.columns]

        # Create an interactive table
        st.write(df[cols].to_html(escape=False, index=False), unsafe_allow_html=True)
