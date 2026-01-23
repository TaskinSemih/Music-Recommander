# 🎵 Music Recommender System (RAG & AI Powered)

![Python](https://img.shields.io/badge/Python-3.10-blue?style=for-the-badge&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.95-009688?style=for-the-badge&logo=fastapi)
![Streamlit](https://img.shields.io/badge/Streamlit-1.22-FF4B4B?style=for-the-badge&logo=streamlit)
![Milvus](https://img.shields.io/badge/Milvus-Vector%20DB-00a1ea?style=for-the-badge)
![Docker](https://img.shields.io/badge/Docker-Enabled-2496ED?style=for-the-badge&logo=docker)

Un moteur de recommandation musicale **sémantique** conçu pour explorer des niches musicales (Metal, Ambient, Jazz, Experimental) au-delà des bulles de filtres traditionnelles.

Utilise le **NLP (Sentence-Transformers)**, une **Base Vectorielle (Milvus)** et un **LLM (Llama 3)** pour comprendre le sens des critiques musicales.

---

## ✨ Fonctionnalités Principales

*   **🔍 Recherche Sémantique** : *"Musique sombre et mélancolique pour étudier"* -> Le système comprend l'ambiance.
*   **🔮 Vibe Wizard (GenAI)** : Traduit vos descriptions poétiques en requêtes techniques grâce à l'IA.
*   **🗺️ Carte Interactive 3D** : Explorez l'univers musical via une projection UMAP interactive.
*   **🧭 Music Pathfinder** : Génère un voyage musical fluide (interpolation vectorielle) entre deux artistes.
*   **🎧 Lecteur Hybride** : Écoute immédiate via Deezer, YouTube ou GutsOfDarkness.

> **[📖 Voir la Documentation Complète (HTML)](https://1music-1recommender1.netlify.app/)**

---

## 📸 Aperçu

| Recherche Sémantique | Carte 3D Interactive |
|:---:|:---:|
| <img src="docs/images/visuel_search.png" width="400" /> | <img src="docs/images/visuel_map.png" width="400" /> |

| Vibe Wizard (IA) | Music Pathfinder |
|:---:|:---:|
| <img src="docs/images/visuel_vibe.png" width="400" /> | <img src="docs/images/visuel_pathfinder.png" width="400" /> |

---

## 🚦 Démarrage Rapide

### Prérequis
*   Docker Desktop (lancé)
*   Python 3.10+

### Installation et Lancement

```bash
# 1. Cloner le projet
git clone https://github.com/votre-user/music-recommender.git
cd music-recommender

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Configuration
cp .env.example .env
# Ouvrez le fichier .env et ajoutez votre Clé API Groq (GROQ_API_KEY)
# Obtenez une clé gratuite ici : https://console.groq.com/keys

# 3. Lancer la base de données (Milvus)
docker-compose up -d

# 4. Lancer le Backend (Terminal 1)
uvicorn api.main:app --reload

# 5. Lancer le Frontend (Terminal 2)
streamlit run ui/01_Search.py
```

---

## 📚 Documentation & Contribution

*   **📘 [Documentation Technique Complète](https://1music-1recommender1.netlify.app/)** : Architecture détaillée, algorithmes et explications théoriques.
*   **🤝 [Guide de Contribution](CONTRIBUTING.md)** : Comment installer l'environnement de dév et contribuer au projet !.

---

## 🏗️ Architecture

```mermaid
graph TD
    User["Utilisateur"] -->|"Streamlit Interface"| UI["Frontend"]
    UI -->|"JSON HTTP"| API["Backend FastAPI"]
    API -->|"Vector Search"| DB["Milvus DB"]
    API -->|"Inference"| LLM["Groq - Llama 3"]
    API -->|"Data Read"| Lake["Parquet Files"]

```

---

*Projet réalisé dans le cadre d'un module en Intelligence Artificielle.*
