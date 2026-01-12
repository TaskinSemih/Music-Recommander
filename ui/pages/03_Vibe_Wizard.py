import streamlit as st
import requests
import os
import sys

# Fix import path to reach siblings and root
current_dir = os.path.dirname(os.path.abspath(__file__))
ui_dir = os.path.dirname(current_dir)
root_dir = os.path.dirname(ui_dir)
sys.path.append(ui_dir)
sys.path.append(root_dir)

from components import load_global_css, display_album_card
from src.llm.translator import VibeTranslator

# Configuration
API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="Vibe Wizard", layout="wide", page_icon="🔮")
load_global_css()

st.title("Vibe Wizard")
st.markdown("Let the AI find music matching your exact mood.")

# Initialize Session State for separated results
if 'results_manual' not in st.session_state:
    st.session_state.results_manual = []
if 'results_ai' not in st.session_state:
    st.session_state.results_ai = []

# Helper function for search
def perform_search(query, top_k=6):
    try:
        params = {
            "query": query,
            "top_k": top_k,
            "sort_by": "score"
        }
        response = requests.post(f"{API_URL}/search", params=params)
        if response.status_code == 200:
            return response.json().get("results", [])
        else:
            st.error(f"Oracle Error: {response.text}")
            return []
    except Exception as e:
        st.error(f"Connection Error: {e}")
        return []

from src.llm.translator import VibeTranslator
from src.playback.deezer_client import DeezerClient
import concurrent.futures

# Helper function for display
def show_results(results):
    if results:
        # Calculate Max Score for Relative Scoring
        max_score = results[0]['distance'] if results else 0
        
        # Parallel Fetch of Deezer Metadata
        deezer_map = {}
        with concurrent.futures.ThreadPoolExecutor() as executor:
            # Create a map of {future: album_index} to keep order
            future_to_index = {
                executor.submit(DeezerClient.get_album, album['artist'], album['title']): i 
                for i, album in enumerate(results)
            }
            
            for future in concurrent.futures.as_completed(future_to_index):
                index = future_to_index[future]
                try:
                    data = future.result()
                    deezer_map[index] = data
                except Exception as e:
                    deezer_map[index] = None

        cols = st.columns(3)
        for i, album in enumerate(results):
            with cols[i % 3]:
                # Retrieve pre-fetched deezer data
                d_data = deezer_map.get(i)
                display_album_card(album, i, max_score_in_batch=max_score, deezer_data=d_data)

# --- TABS ---
tab_manual, tab_ai = st.tabs(["🎚️ Manual Mode", "✨ AI Mode (Generative)"])

# === MANUAL MODE ===
with tab_manual:
    with st.container():
        st.markdown("""
        <div style="background-color: #181818; padding: 20px; border-radius: 10px; border: 1px solid #282828; margin-bottom: 20px;">
            <h3 style="margin-top: 0;">🎚️ Define your Vibe</h3>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("**⚡ Energy**")
            energy = st.select_slider(
                "Energy Level",
                options=["Dodo / Ambient", "Calme", "Modéré", "Énergique", "Brutal / Violent"],
                value="Modéré",
                label_visibility="collapsed"
            )
            
        with col2:
            st.markdown("**🌑 Atmosphere**")
            atmosphere = st.select_slider(
                "Emotional Color",
                options=["Ténèbres / Dépressif", "Sombre / Mélancolique", "Neutre", "Lumineux / Joyeux", "Eupharique"],
                value="Neutre",
                label_visibility="collapsed"
            )
            
        with col3:
            st.markdown("**🤯 Complexity**")
            complexity = st.select_slider(
                "Intellectual Level",
                options=["Minimaliste / Simple", "Direct / Catchy", "Standard", "Travaillé", "Avant-Garde / Technique"],
                value="Standard",
                label_visibility="collapsed"
            )
        
        st.write("")
        st.markdown("**🎹 Instrumentation**")
        instruments = st.multiselect(
            "Dominant textures",
            ["Guitare Acoustique", "Guitare Électrique Saturée", "Synthétiseurs", "Piano", "Orchestral", "Basse lourde", "Batterie rapide", "Voix féminine", "Growl / Cri"],
            default=[],
            label_visibility="collapsed"
        )

        st.write("")
        if st.button("🔮 Generate from Sliders", type="primary", use_container_width=True):
            # Logic for Manual Generation
            def get_manual_keywords(energy, atmosphere, complexity, instruments):
                keywords = []
                # Energy
                if energy == "Dodo / Ambient": keywords.append("ambient drone sleep meditation slow calm quiet")
                elif energy == "Calme": keywords.append("calm slow acoustic soft ballad")
                elif energy == "Modéré": keywords.append("mid-tempo rhythmic groovy")
                elif energy == "Énergique": keywords.append("energetic fast rock upbeat hazardous")
                elif energy == "Brutal / Violent": keywords.append("brutal violent aggressive blast-beat heavy chaos intensity")
                # Atmosphere
                if atmosphere == "Ténèbres / Dépressif": keywords.append("suffering depressive suicidal doom horror dark scary")
                elif atmosphere == "Sombre / Mélancolique": keywords.append("melancholic sad dark emotional nostalgic cold rainy")
                elif atmosphere == "Lumineux / Joyeux": keywords.append("bright happy joyful warm summer uplifting")
                elif atmosphere == "Eupharique": keywords.append("euphoric ecstatic epic glory victory")
                # Complexity
                if complexity == "Minimalist / Simple": keywords.append("minimalist repetitive simple loop drone")
                elif complexity == "Direct / Catchy": keywords.append("pop structure catchy verse-chorus simple efficient")
                elif complexity == "Travaillé": keywords.append("progressive structured rich layers")
                elif complexity == "Avant-Garde / Technique": keywords.append("technical complex avant-garde experimental odd-time signatures dissonant jazz-fusion abstract")
                # Instruments
                if instruments: keywords.append(" ".join(instruments))
                return " ".join(keywords)

            query = get_manual_keywords(energy, atmosphere, complexity, instruments)
            
            with st.spinner("Calculating manual vibe..."):
                 st.session_state.results_manual = perform_search(query, top_k=6)
    
    # Display Manual Results
    if st.session_state.results_manual:
        st.markdown("---")
        show_results(st.session_state.results_manual)


# === AI MODE ===
with tab_ai:
    with st.container():
        st.markdown("""
        <div style="background-color: #2e003e; padding: 20px; border-radius: 10px; border: 1px solid #8e44ad; margin-bottom: 20px;">
            <h3 style="margin-top: 0; color: #d2b4de;">✨ Describe your Dream Vibe</h3>
            <p style="color: #d2b4de;">Use natural language. The AI will translate your imagination into musical parameters.</p>
        </div>
        """, unsafe_allow_html=True)
        
        user_prompt = st.text_area("Ex: 'I want to feel like I'm exploring a haunted castle in the middle of a thunderstorm'", height=100)
        
        if st.button("✨ Magic Generate", type="primary", use_container_width=True):
            if user_prompt:
                with st.spinner("🧠 AI is analyzing your vibe..."):
                    try:
                        translator = VibeTranslator()
                        generated_keywords = translator.translate_to_keywords(user_prompt)
                        if generated_keywords:
                            st.success(f"AI Translated: {generated_keywords}")
                            st.session_state.results_ai = perform_search(generated_keywords, top_k=6)
                        else:
                            st.error("AI failed to generate keywords.")
                    except Exception as e:
                        import traceback
                        st.error(f"AI Error: {e}")
                        st.code(traceback.format_exc())
            else:
                st.warning("Please describe your vibe first.")
                
    # Display AI Results
    if st.session_state.results_ai:
        st.markdown("---")
        show_results(st.session_state.results_ai)

