import streamlit as st

def load_global_css():
    st.markdown("""
    <style>
        /* --- GLOBAL THEME --- */
        .stApp {
            background-color: #121212;
            color: #FFFFFF;
        }
        
        /* --- TYPOGRAPHY --- */
        h1, h2, h3, h4, h5, h6 {
            font-family: 'Inter', sans-serif;
            font-weight: 700;
            color: #FFFFFF !important;
        }
        p, div, label {
            font-family: 'Inter', sans-serif;
            color: #B3B3B3;
        }
        
        /* --- CARD DESIGN --- */
        .album-card {
            background-color: #181818;
            padding: 1.5rem;
            border-radius: 8px;
            margin-bottom: 1rem;
            border: 1px solid #282828;
            /* Flex layout to ensuring footer alignment and uniform feel */
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            min-height: 320px; /* Force consistent height */
            height: 100%;
        }
        .album-card:hover {
            background-color: #282828;
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0,0,0,0.5);
            border-color: #1DB954;
        }
        
        /* --- TAGS --- */
        .style-tag {
            display: inline-block;
            background-color: rgba(255, 255, 255, 0.1);
            color: #FFFFFF;
            padding: 4px 12px;
            border-radius: 50px;
            font-size: 0.75rem;
            margin-right: 6px;
            margin-bottom: 6px;
            font-weight: 500;
        }
        
        /* --- SCORES --- */
        .score-box {
            display: inline-flex;
            align-items: center;
            font-weight: bold;
            font-size: 0.9rem;
            white-space: nowrap; /* Prevent wrapping */
            flex-shrink: 0;      /* Prevent shrinking */
            margin-left: 10px;
        }
        .score-excellent { color: #1DB954; } 
        .score-good { color: #1ed760; }
        .score-medium { color: #f1c40f; }
        .score-low { color: #e74c3c; }

        /* --- STREAMLIT WIDGETS --- */
        .stTextInput input {
            background-color: #282828;
            color: white;
            border-radius: 50px;
            border: 1px solid transparent;
        }
        .stTextInput input:focus {
            border-color: #1DB954;
            box-shadow: none;
        }
        
        /* Hide default header/footer */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        
    </style>
    """, unsafe_allow_html=True)

import urllib.parse
import textwrap

def display_album_card(album, index, max_score_in_batch=None, deezer_data=None, show_score=True):
    raw_score = album.get('distance', 0)
    
    # RELATIVE SCORING
    percentage = 50 # Default
    score_color = "#f1c40f"
    score_label = ""
    
    if show_score:
        if max_score_in_batch and max_score_in_batch > 0:
            ratio = raw_score / max_score_in_batch
            percentage = int(ratio * 98)
        else:
            try:
                min_threshold = 0.15 
                max_threshold = 0.65 
                if raw_score:
                    normalized = (raw_score - min_threshold) / (max_threshold - min_threshold)
                    percentage = int(max(50, min(99, normalized * 100)))
            except:
                pass

        # Determine Color
        if percentage >= 90: score_color = "#1DB954" # Excellent
        elif percentage >= 80: score_color = "#1ed760" # Good
        elif percentage >= 60: score_color = "#f1c40f" # Medium
        else: score_color = "#e74c3c" # Low

        score_label = f"{percentage}% Match"

    styles_html = ""
    if album.get('styles'):
        styles_list = [s.strip() for s in album['styles'].split(';') if s.strip()]
        styles_html = "".join([f'<span class="style-tag">{s}</span>' for s in styles_list[:4]])

    # PLAYBACK SECTION (Deezer or YouTube)
    player_html = "" # Safety Init
    
    if deezer_data and deezer_data.get('id'):
        # Deezer Widget
        player_html = f"""
        <iframe title="deezer-widget" src="https://widget.deezer.com/widget/dark/album/{deezer_data['id']}" width="100%" height="80" frameborder="0" allowtransparency="true" allow="encrypted-media; clipboard-write"></iframe>
        """
    else:
        # Helper for GoD Link
        raw_god_url = album.get("url", "")
        if raw_god_url and raw_god_url != "#":
            god_target = raw_god_url
            god_label = "📖 Guts of Darkness"
        else:
            # Fallback: Search on Google restricted to GoD
            query_god = f"site:gutsofdarkness.com {album['artist']} {album['title']}"
            god_target = f"https://www.google.com/search?q={urllib.parse.quote(query_god)}"
            god_label = "🔍 Search GoD"

        # Define YouTube URL
        yt_query = f"{album['artist']} {album['title']} full album"
        yt_url = f"https://www.youtube.com/results?search_query={urllib.parse.quote(yt_query)}"

        player_html = f"""
        <div style="display: flex; gap: 10px; margin-top: 10px;">
            <a href="{yt_url}" target="_blank" style="text-decoration: none; flex: 1;">
                <div style="background-color: #FF0000; color: white; text-align: center; padding: 8px; border-radius: 4px; font-size: 0.85rem; font-weight: bold;">
                    ▶ Search on YouTube
                </div>
            </a>
            <a href="{god_target}" target="_blank" style="text-decoration: none; flex: 1;">
                <div style="background-color: #333; color: #ccc; text-align: center; padding: 8px; border-radius: 4px; font-size: 0.85rem;">
                    {god_label}
                </div>
            </a>
        </div>
        """

    # Flatten HTML
    score_html = f'<div class="score-box" style="color: {score_color}">{score_label}</div>' if show_score else ""
    
    card_html = (
        f'<div class="album-card">'
        f'<div style="display: flex; justify-content: space-between; align-items: start;">'
        f'<div style="min-width: 0; flex: 1; margin-right: 1rem;">'
        f'<h3 style="margin: 0 0 5px 0; font-size: 1.2rem; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;">{album["title"]}</h3>'
        f'<p style="margin: 0 0 10px 0; font-size: 0.95rem; color: #B3B3B3;">{album["artist"]}</p>'
        f'</div>'
        f'{score_html}'
        f'</div>'
        f'<div style="margin-bottom: 10px;">{styles_html}</div>'
        f'<p style="font-size: 0.85rem; color: #888; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; margin-bottom: 15px;">'
        f'{album.get("chronique_excerpt", "No description available.")}'
        f'</p>'
        f'{player_html}'
        f'</div>'
    )
    st.markdown(card_html, unsafe_allow_html=True)
