# 🗄️ Dictionnaire de Données

Structure détaillée des données manipulées par l'application (Fichier Parquet & Collection Milvus).

---

## 1. Source des Données

*   **Origine** : Scraping du site *Guts Of Darkness* (Encyclopédie des musiques sombres et expérimentales).
*   **Volumétrie** : ~14 000 albums.
*   **Format de Stockage** : Apache Parquet (Compression Snappy).

---

## 2. Schéma de l'Objet "Album"

Chaque album est représenté par les champs suivants :

| Champ | Type | Description | Exemple |
| :--- | :--- | :--- | :--- |
| `id` | `int64` | Identifiant unique (Généré par Milvus) | `4294967392` |
| `album_name` | `string` | Titre de l'album | *"Unknown Pleasures"* |
| `artist_name` | `string` | Nom de l'artiste/groupe | *"Joy Division"* |
| `styles` | `string` | Liste des genres musicaux (séparés par virgules) | *"Post-punk, New Wave"* |
| `note` | `float` | Note moyenne des critiques (sur 6.0) | `5.5` |
| `chronique` | `string` | Texte complet de la critique (Source de l'embedding) | *"Un chef d'oeuvre de mélancolie..."* |
| `cover_url` | `string` | URL de l'image de la pochette | `https://img...jpg` |
| `embedding` | `vector[384]` | Représentation vectorielle de l'album | `[0.023, -0.15, ...]` |

---

## 3. Pipeline de Traitement (ETL)

### A. Nettoyage (Cleaning)
*   Suppression des balises HTML dans les chroniques.
*   Retrait des caractères spéciaux non-alphanumériques.
*   Normalisation (lowercase) pour la vectorisation.

### B. Enrichissement (Feature Engineering)
Nous créons un champ composite `text_full` pour maximiser la richesse sémantique de l'embedding :

```python
text_full = f"{artist_name} {album_name} {styles} {chronique}"
```

C'est ce champ composite qui est vectorisé, permettant de retrouver un album en cherchant un style ("Jazz") OU une émotion décrite dans la chronique ("Triste").
