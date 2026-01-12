import streamlit as st
import requests
import concurrent.futures
from ui.components import load_global_css, display_album_card
from src.playback.deezer_client import DeezerClient

# Configuration
st.set_page_config(page_title="Music Pathfinder", page_icon="🚀", layout="wide")
load_global_css()

API_URL = "http://localhost:8000"

st.title("🚀 Music Pathfinder")
st.markdown("Create a musical journey between two albums. The AI will find the missing link.")

# --- SIDEBAR CONTROLS ---
with st.sidebar:
    st.header("Flight Controls")
    
    start_point = st.text_input("Departure (Start Album)", placeholder="ex: miles davis kind of blue")
    end_point = st.text_input("Destination (End Album)", placeholder="ex: darkthrone transilvanian hunger")
    
    steps = st.slider("Journey Length (Steps)", min_value=3, max_value=12, value=5)
    
    generate_btn = st.button("🛸 Launch Journey", type="primary", use_container_width=True)

# --- MAIN DISPLAY ---

if generate_btn and start_point and end_point:
    with st.spinner(f"Computing trajectory from '{start_point}' to '{end_point}'..."):
        try:
            payload = {
                "start_query": start_point,
                "end_query": end_point,
                "steps": steps
            }
            response = requests.post(f"{API_URL}/pathfinder", json=payload)
            
            if response.status_code == 200:
                path_results = response.json()
                
                # --- PARALLEL DEEZER FETCH ---
                deezer_map = {}
                with st.spinner("Syncing with galactic satellites..."):
                    with concurrent.futures.ThreadPoolExecutor() as executor:
                        future_to_index = {
                            executor.submit(DeezerClient.get_album, album['artist'], album['title']): i 
                            for i, album in enumerate(path_results)
                        }
                        for future in concurrent.futures.as_completed(future_to_index):
                            index = future_to_index[future]
                            try:
                                deezer_map[index] = future.result()
                            except:
                                deezer_map[index] = None

                # --- DISPLAY ---
                st.success(f"Trajectory calculated! {len(path_results)} stops identified.")
                
                # Vertical Timeline Effect
                for i, album in enumerate(path_results):
                    d_data = deezer_map.get(i)
                    
                    # Visual Connector
                    if i > 0:
                        st.markdown("""
                        <div style="display: flex; justify-content: center; margin: -10px 0;">
                            <div style="width: 2px; height: 30px; background: linear-gradient(to bottom, #1DB954, #8e44ad);"></div>
                        </div>
                        """, unsafe_allow_html=True)

                    # Step Badge
                    step_label = "🏁 START" if i == 0 else ("🚩 ARRIVAL" if i == len(path_results)-1 else f"Step {i+1}")
                    st.markdown(f"**{step_label}**")
                    
                    # Reuse Card Component
                    display_album_card(album, i, max_score_in_batch=None, deezer_data=d_data, show_score=False)
                    
            else:
                st.error(f"Navigation System Fail: {response.text}")
                
        except Exception as e:
            st.error(f"Critical Error: {e}")

elif generate_btn:
    st.warning("Please define both Departure and Destination.")

# Initial State / Instructions
if not generate_btn:
    st.info("👆 Enter your Start and End albums in the sidebar to begin.")
    
    # Example Preset
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### How it works")
        st.write("The AI calculates a direct path through the musical vector space. It finds real albums that exist 'between' your two choices.")
    with col2:
        st.markdown("### Pro Tip")
        st.write("Try mixing opposite genres! (Classical -> Techno, Jazz -> Black Metal)")
