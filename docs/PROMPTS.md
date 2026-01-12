# 🤖 Prompt Engineering & IA

Ce document documente la stratégie d'Intégration du LLM (Llama 3 via Groq) utilisée dans le module **Vibe Wizard**.

---

## 1. Stratégie : Few-Shot Prompting

Pour garantir que le modèle retourne des résultats exploitables par notre moteur de recherche, nous n'utilisons pas une simple conversation. Nous injectons des exemples précis ("Shots") dans le contexte pour guider le format de sortie.

### Le System Prompt (Architecture)

Le prompt système définit le rôle de l'IA : **"Traducteur Expert Musical"**.

```text
Tu es un expert musical encyclopédique spécialisé dans les genres obscurs et complexes 
(Metal, Jazz, Ambient, Experimental).
Ton objectif est de traduire une demande utilisateur abstraite ("Vibe") 
en une liste de mots-clés techniques de recherche pour une base de données vectorielle.
```

---

## 2. Structure du Prompt Complet

Voici la structure exacte envoyée à l'API Groq :

**1. Instruction de Rôle :**
> "Agis comme un moteur de recherche sémantique."

**2. Contraintes de Sortie :**
> "Réponds UNIQUEMENT avec une liste de mots-clés séparés par des virgules. Pas de phrase, pas d'intro."
> "Inclus des genres, des instruments, des adjectifs d'ambiance."

**3. Few-Shot Examples (Exemples d'apprentissage) :**
> **User:** "Je veux me sentir comme dans un film de science-fiction dystopique."
> **Assistant:** Industrial Metal, Cyberpunk, Synthesizer, Dark Ambient, Futuristic, Mechanical rythms, Cold atmosphere

> **User:** "Quelque chose de violent et rapide pour la salle de sport."
> **Assistant:** Thrash Metal, Hardcore Punk, Fast Tempo, Aggressive vocals, Double bass drum, High energy

**4. Input Utilisateur Actuel :**
> **User:** "{user_query}"

---

## 3. Pourquoi Llama 3-8b ? (Choix du Modèle)

Nous avons choisi **Llama 3-8b-Instant** pour trois raisons :

1.  **Latence (< 500ms)** : Indispensable pour une interface utilisateur réactive. Les modèles plus gros (70b) sont trop lents pour une barre de recherche.
2.  **Capacité de Suivi d'Instruction** : Llama 3 excelle à respecter les contraintes de format (Output JSON ou CSV strict), là où des modèles plus anciens "bavardent" trop.
3.  **Connaissance Culturelle** : Sa base d'entraînement contient une vaste connaissance des sous-genres musicaux spécifiques (Blackgaze, Funeral Doom, IDM...).
