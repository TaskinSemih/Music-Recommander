import streamlit as st
import requests
import sys
import os
import json

# Fix import path for Streamlit execution
sys.path.append(os.path.dirname(__file__))
from components import load_global_css, display_album_card

# Configuration
API_URL = os.getenv("API_URL", "http://localhost:8000")
STYLES_FILE = "data/processed/styles.json"

st.set_page_config(
    page_title="Music Recommender", 
    layout="wide", 
    page_icon="🎵",
    initial_sidebar_state="expanded"
)

# Apply Dark Mode Theme
load_global_css()

# Load available styles
try:
    with open(STYLES_FILE, 'r') as f:
        available_styles = json.load(f)
except:
    available_styles = []

# --- SIDEBAR ---
with st.sidebar:
    st.markdown("### Music Discovery")
    
    st.write("") # Spacer
    
    # Simple Filters
    st.markdown("**Filters**")
    min_note = st.slider("Minimum Rating", 0.0, 6.0, 0.0, 0.5)
    
    if available_styles:
        selected_styles = st.multiselect("Genres", options=available_styles[:100])
    
    sort_by = st.selectbox("Sort By", ["score", "note", "alphabetical"])
    
    st.divider()
    
    # Health check (Subtle)
    with st.expander("System Status"):
        if st.button("Check Connectivity"):
            try:
                response = requests.get(f"{API_URL}/health")
                st.write(response.json())
            except Exception as e:
                st.error(f"Offline: {e}")

# --- MAIN CONTENT ---
st.title("Search")
st.markdown("Find your next favorite album based on mood and description.")

col1, col2, col3 = st.columns([4, 1, 1])
with col1:
    query = st.text_input(
        "Search",
        placeholder="What do you want to listen to? (e.g., 'fast melodic punk')",
        label_visibility="collapsed"
    )

with col2:
    top_k = st.number_input(
        "Count", 
        min_value=1, 
        max_value=50, 
        value=12, 
        label_visibility="collapsed"
    )

with col3:
    search_btn = st.button("Search", type="primary", use_container_width=True)

st.write("") # Spacer

# --- SEARCH LOGIC ---
if search_btn or query:
    if query:
        # Build params
        params = {
            "query": query,
            "top_k": top_k,
            "sort_by": sort_by
        }
        if min_note > 0: params["min_note"] = min_note
        if 'selected_styles' in locals() and selected_styles: 
            params["styles"] = ",".join(selected_styles)
        
        # API Call
        try:
            response = requests.post(f"{API_URL}/search", params=params)
            
            if response.status_code == 200:
                data = response.json()
                results = data.get("results", [])
                
                if results:
                    st.markdown(f"**{len(results)} results found**")
                    # Calculate Max Score for Relative Scoring
                    max_score = results[0]['distance'] if results else 0
                    
                    cols = st.columns(3) # Grid view 3 columns
                    for i, album in enumerate(results):
                        with cols[i % 3]:
                            display_album_card(album, i, max_score_in_batch=max_score)
                else:
                    st.info("No albums found matching your criteria.")
            else:
                st.error("API Error")
        except Exception as e:
            st.error(f"Connection Error: {e}")
