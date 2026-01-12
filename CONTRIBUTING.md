# 🤝 Guide de Contribution

Bienvenue sur le projet **Music Recommender System** !
Ce document a pour but de t'aider à comprendre le fonctionnement interne du projet et à y contribuer, même si tu découvres la stack technique.

---

## 🛠️ 1. Installation de l'Environnement de Développement

### Prérequis
Avant de commencer, assure-toi d'avoir installé :
*   **Python 3.10+** (Langage principal)
*   **Docker Desktop** (Pour la base de données Milvus)
*   **Git** (Pour la gestion de version)
*   Un IDE comme **VSCode** ou **PyCharm**.

### Installation pas à pas

1.  **Cloner le dépôt**
    ```bash
    git clone https://github.com/ton-user/music-recommender.git
    cd music-recommender
    ```

2.  **Créer un environnement virtuel (Recommandé)**
    Cela isole les librairies du projet pour éviter les conflits.
    ```bash
    python -m venv venv
    # Sur Windows :
    .\venv\Scripts\activate
    # Sur Mac/Linux :
    source venv/bin/activate
    ```

3.  **Installer les dépendances**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Configurer les variables d'environnement**
    Le projet nécessite une clé API pour le module d'IA (Groq). 
    *Demande la clé à l'administrateur du projet ou utilise ta propre clé Groq.*
    
    *Crée un fichier `.env` à la racine (ou modifie `src/llm/client.py` pour le dév local) :*
    ```env
    GROQ_API_KEY=ta_cle_ici
    MILVUS_HOST=localhost
    MILVUS_PORT=19530
    ```

---

## 🚀 2. Lancer le Projet en Local

Le projet se compose de 3 briques à lancer dans cet ordre :

1.  **Base de Données (Docker)**
    ```bash
    docker-compose up -d
    ```
    *Attendre que les conteneurs (milvus-standalone, etcd, minio) soient "Running" dans Docker Desktop.*

2.  **Backend (API)**
    Ouvre un terminal et lance :
    ```bash
    uvicorn api.main:app --reload
    ```
    ✅ L'API sera accessible sur : `http://localhost:8000/docs` (Swagger UI).

3.  **Frontend (Interface)**
    Ouvre un **deuxième** terminal et lance :
    ```bash
    streamlit run ui/01_Search.py
    ```
    ✅ L'interface s'ouvrira automatiquement dans ton navigateur.

---

## 📂 3. Comprendre l'Architecture (Où se trouve quoi ?)

Si tu veux modifier une fonctionnalité, voici où chercher :

*   **`ui/` (Frontend)** : Tout ce qui touche à l'interface visuelle.
    *   `01_Search.py` : La page d'accueil.
    *   `components.py` : Les éléments réutilisables (Cartes Albums, CSS).
    *   `pages/` : Les pages secondaires (Map, Vibe Wizard, Pathfinder).
    
*   **`api/` (Backend)** : Le point d'entrée du serveur.
    *   `main.py` : Définit les routes (`/search`, `/pathfinder`) et connecte le tout.

*   **`src/` (Logique Métier)** : Le coeur du réacteur.
    *   `llm/` : Communication avec l'IA (Prompts, Client Groq).
    *   `pathfinder/` : Algorithmes de chemin et d'interpolation vectorielle.
    *   `playback/` : Gestion des lecteurs Deezer/YouTube.
    *   `vectorization/` : Modèles NLP pour transformer le texte en vecteurs.

*   **`data/`** : Les fichiers de données (Parquet, JSON).

---

## 💡 4. Guide du Pipeline de Données

Tu veux ajouter de nouveaux albums ou comprendre comment la donnée arrive là ?

1.  **Scraping (Non inclus dans ce repo public)** : Les critiques sont récupérées depuis GutsOfDarkness.
2.  **Vectorisation** : Le texte brut est nettoyé et passé dans `Sentence-Transformers` (voir `src/vectorization/embedder.py`).
3.  **Ingestion/Chargement** : Les vecteurs sont insérés dans Milvus.
    *   Si tu as besoin de réinitialiser la base locale, un script utilitaire est disponible (ex: `init_milvus.py`).

---

## ✅ 5. Bonnes Pratiques pour Contribuer

*   **Code Style** : Essaie de respecter la convention PEP 8 (noms explicites, commentaires en anglais/français cohérents).
*   **Modularité** : Si tu crées une nouvelle feature complexe, place la logique dans `src/` et appelle-la depuis l'UI ou l'API. Ne mets pas tout le code dans le fichier Streamlit !
*   **Tests** : Avant de commit, vérifie que l'application se lance sans erreur (`ModuleNotFoundError` est ton ennemi !).

---

**Besoin d'aide ?**
Consulte le dossier `docs/` pour l'explication théorique des algorithmes ou contacte l'équipe de maintenance.
