# 🧮 Algorithmes de Scoring et Recommandation

Ce document détaille les méthodes mathématiques utilisées pour calculer la pertinence des albums proposés.

---

## 1. La Recherche Vectorielle (Cosine Similarity)

Le coeur du système repose sur la comparaison de vecteurs dans un espace à 384 dimensions.
Pour mesurer la proximité entre une requête utilisateur ($U$) et un album ($A$), nous utilisons la **Similarité Cosine**.

### Formule Mathématique
$$ Similarity(U, A) = \frac{U \cdot A}{||U|| \times ||A||} $$

*   $U \cdot A$ : Produit scalaire des vecteurs.
*   $||U||$ : Norme (longueur) du vecteur.
*   Sim = 1 : Vecteurs identiques (Direction parfaite).
*   Sim = 0 : Vecteurs orthogonaux (Aucun lien).

**Pourquoi ce choix ?**
Contrairement à la distance Euclidienne, la similarité Cosine n'est pas affectée par la "magnitude" des vecteurs (la longueur du texte), mais uniquement par leur orientation (le sens sémantique).

---

## 2. Le Score Relatif (Normalisation UX)

### Problème
Les scores bruts de similarité cosine sont souvent compris entre **0.40** et **0.70** pour des embeddings de texte.
Un score de `0.65` est mathématiquement excellent, mais pour un utilisateur, cela ressemble à un "65/100" (médiocre).

### Solution : Normalisation Min-Max Dynamique
Pour chaque requête, nous récupérons les $N$ meilleurs résultats et nous appliquons une transformation pour afficher un score "d'expérience utilisateur".

**Algorithme :**
1.  Récupérer le score brut du meilleur résultat : $S_{max}$.
2.  Récupérer le score brut du moins bon résultat affiché : $S_{min}$.
3.  Calculer le score affiché $S_{display}$ :

$$ S_{display} = \frac{S_{raw} - S_{min}}{S_{max} - S_{min}} $$

*Nous forçons ensuite le Top 1 à 98% pour l'ancrage psychologique.*

**Résultat :** L'utilisateur voit toujours des scores entre 98% (Pertinence max) et ~60% (Pertinence "OK"), ce qui est plus facile à interpréter.

---

## 3. L'Interpolation Vectorielle (Pathfinder)

Pour générer un chemin entre deux albums $A$ et $B$, nous utilisons une **Interpolation Linéaire Sphérique (approx.)**.

$$ P(t) = (1-t) \cdot A + t \cdot B $$

Où $t$ varie de 0 à 1 par pas de $\frac{1}{steps}$.

Pour chaque point interpolé $P(t)$, nous effectuons une recherche des $k$ voisins les plus proches (k-NN) pour trouver un album réel existant dans l'espace latent.
