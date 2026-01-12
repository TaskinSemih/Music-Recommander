import streamlit as st
import pandas as pd
import plotly.express as px
import requests
import os
import json
import sys

# Fix import path to reach sibling directory components AND root src
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')))
from components import load_global_css

# Configuration
API_URL = os.getenv("API_URL", "http://localhost:8000")
STYLES_FILE = "data/processed/styles.json"

st.set_page_config(page_title="Explore", layout="wide", page_icon="🗺️")
load_global_css()

# Load available styles
try:
    with open(STYLES_FILE, 'r') as f:
        available_styles = json.load(f)
except:
    available_styles = []

st.title("Explore")
st.markdown("Navigate the musical landscape. Each point is an album.")

# --- SIDEBAR FILTERS ---
with st.sidebar:
    st.markdown("### Map Controls")
    
    style_filter = st.selectbox(
        "Highlight Genre",
        options=["all"] + available_styles[:50]
    )
    
    min_note = st.slider("Min Rating", 0.0, 6.0, 0.0, 0.5)

# --- DATA FETCHING ---
@st.cache_data(ttl=600)
def fetch_explore_data(style, note):
    try:
        params = {}
        if style != "all": params["style_filter"] = style
        if note > 0: params["min_note"] = note
        
        response = requests.get(f"{API_URL}/explore", params=params)
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None

data = fetch_explore_data(style_filter, min_note)

# --- VIZ ---
if data:
    albums = data.get("albums", [])
    df = pd.DataFrame(albums)
    
    if not df.empty:
        # Create Plotly Chart with Dark Theme
        fig = px.scatter(
            df, 
            x="x", 
            y="y", 
            color="style_category",
            hover_name="title",
            hover_data=["artist", "styles", "note"],
            title=f"Musical Map ({len(df)} albums)",
            template="plotly_dark",
            color_discrete_sequence=px.colors.qualitative.Bold
        )
        
        fig.update_layout(
            paper_bgcolor='#121212',
            plot_bgcolor='#222222', # Lighter grey for map background
            height=700,
            xaxis=dict(showgrid=True, gridcolor='#444444', zeroline=False, visible=True),
            yaxis=dict(showgrid=True, gridcolor='#444444', zeroline=False, visible=True),
            legend=dict(
                orientation="h", 
                yanchor="bottom", 
                y=1.02, 
                xanchor="right", 
                x=1,
                font=dict(color="white")
            ),
            margin=dict(l=0, r=0, t=30, b=0)
        )
        
        fig.update_traces(marker=dict(size=6, opacity=0.8, line=dict(width=0.5, color='DarkSlateGrey')))
        
        # Enable selection
        selection = st.plotly_chart(
            fig, 
            use_container_width=True, 
            on_select="rerun", 
            selection_mode="points"
        )
        
        # --- SELECTION HANDLER ---
        if selection and selection.get("selection") and selection["selection"]["points"]:
            # Get the first selected point
            point_index = selection["selection"]["points"][0]["point_index"]
            
            # Retrieve album data using the index from the DataFrame
            if point_index < len(df):
                selected_album = df.iloc[point_index]
                
                # Show in Sidebar
                with st.sidebar:
                    st.markdown("---")
                    st.markdown("### 💿 Selection")
                    
                    # Create a dictionary mimicking the AlbumResult format expected by display_album_card
                    # Note: explore endpoint returns lower case keys matching DataFrame
                    album_obj = {
                        "title": selected_album["title"],
                        "artist": selected_album["artist"],
                        "distance": 0.0, # Not applicable on map
                        "styles": selected_album.get("styles", ""),
                        "chronique_excerpt": f"Note: {selected_album.get('note', 'N/A')} ⭐", # Minimal info for now
                        "url": "#" # Need to add URL to explore endpoint if we want GoD link here
                    }
                    
                    # Fetch Deezer Data
                    from src.playback.deezer_client import DeezerClient
                    deezer_data = DeezerClient.get_album(album_obj["artist"], album_obj["title"])
                    
                    # Display proper card
                    from ui.components import display_album_card
                    display_album_card(album_obj, 999, deezer_data=deezer_data, show_score=False)
        
        # --- EXTRAS ---
        col_info, col_list = st.columns([1, 2])
        
        with col_info:
            st.info("""
            **💡 Comment utiliser la carte :**
            *   **Zoomer** : Utilisez la molette de la souris.
            *   **Pan** : Cliquez et glissez pour vous déplacer.
            *   **Détails** : Survolez un point pour voir l'album.
            *   Les couleurs correspondent aux catégories de style dominantes.
            """)
            
        with col_list:
            with st.expander("📋 Voir les albums affichés (Liste)", expanded=False):
                st.dataframe(
                    df[["artist", "title", "style_category", "note"]],
                    column_config={
                        "artist": "Artiste",
                        "title": "Album",
                        "style_category": "Style",
                        "note": st.column_config.NumberColumn("Note", format="%.1f ⭐")
                    },
                    use_container_width=True,
                    height=300
                )
        
    else:
        st.warning("No albums found with these filters.")
else:
    st.error("Failed to load map data.")
