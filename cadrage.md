# 🚲 Vélo Pulse Dataviz — Document de Cadrage
**Date:** Septembre 2026  

---

## 📌 1. Contexte & Objectif

### Qu'est-ce que Vélo Pulse?

**Vélo Pulse** est un tableau de bord interactif qui analyse **la demande de vélos en libre-service** (Washington DC, 2011-2012).

**Audience:** Responsable des opérations d'un service de vélos.

**Objectif principal:** Aider à **planifier le rééquilibrage des stations** en comprenant:
- **Quand** la demande arrive (heures de pointe)
- **Qui** loue les vélos (abonnés vs occasionnels)
- **Pourquoi** la demande varie (météo, température, saison)

---

## 📊 2. Structure des Données

### Dataset

- **Source:** Bike Sharing Demand (UCI ML)
- **Lieu:** Washington DC (2011-2012)
- **Ligne:** 1 heure = 1 observation
- **Taille:** 10 887 heures (≈ 1 an + 1 an)

### Colonnes principales

| Colonne | Type | Usage |
|---------|------|-------|
| `datetime` | DateTime | Heure, jour, année |
| `count` | int | **Total locations** (mesure) |
| `registered` | int | Locations abonnés |
| `casual` | int | Locations occasionnels |
| `temp` | float | Température (°C) |
| `weather` | int | Météo (1–4: Clair, Nuageux, Pluie, Tempête) |
| `season` | int | Saison (1–4) |
| `holiday`, `workingday` | bool | Type de jour |

### Calculs clés

```python
# Pics (heure de pointe)
par_heure = df.groupby("heure")["count"].mean()
pic = par_heure.idxmax()  # ex: 17h

# Ratio vs moyenne
rapport = par_heure.max() / par_heure.mean()  # ex: ×2,8

# Effet de la pluie
ecart = df[df["meteo"]=="Pluie"].mean() / df[df["meteo"]=="Clair"].mean()
pourcentage = (ecart - 1) * 100  # ex: -42%

# Part des abonnés
part = df["registered"].sum() / df["count"].sum()  # ex: 81%
```

---

## 🔧 3. Filtres (Sidebar interactif)

### 4 Filtres multi-sélection

| Filtre | Options | Défaut | Effet |
|--------|---------|--------|-------|
| **Année** | 2011, 2012 | Tous | Filtre les données |
| **Saison** | Janv–mars, Avr–juin, Juil–sept, Oct–déc | Tous | Contraste: été vs hiver |
| **Type de jour** | Jour ouvré, Week-end ou férié | Tous | Pics différents |
| **Météo** | Clair, Nuageux, Pluie ou neige, Tempête | Tous | Effet météo |

### État partagé (session_state)

- Les filtres **persistent** entre pages
- Chaque page affiche le résumé: "Filtres: Année: 2011 • Météo: Clair, Pluie"
- Déselectionner toutes les options → **message d'erreur clair**

### Fiabilité des moyennes

- **< 30 heures observées** = MASQUÉ (graphique Météo, Température)
- Exemple: "Tempête" (1 heure) → message "Pas assez de données"
- Affichage du nombre d'heures dans chaque catégorie (infobulle)

---

## 📈 4. Pages & Visualisations

### 3 Pages principales

| Page | Titre | Message clé |
|------|-------|-------------|
| **1/3** | Synthèse | La demande suit les trajets domicile-travail avec 2 pics (8h, 17h) |
| **2/3** | Abonnés vs Occasionnels | Les pics réguliers viennent des abonnés → prévisibles |
| **3/3** | Météo & Saisons | La pluie ↓40%, le froid ÷2, la chaleur ×1,5 |

### Visualisations principales

- **Page 1:** Courbe horaire (Jour ouvré vs Week-end) + Carte de chaleur (Heure × Jour) + 3 KPIs
- **Page 2:** Deux courbes (Abonnés vs Occasionnels)
- **Page 3:** 3 onglets (Météo, Saisons, Température)

---

## 📋 5. Résumé des messages clés

### Page 1 — Synthèse
> **"La demande suit les trajets domicile-travail. Deux pics concentrent les locations (8h, 17h), et la pluie les fait chuter. Il faut remettre des vélos en place juste avant ces pics."**

### Page 2 — Abonnés vs Occasionnels
> **"Les pics viennent des abonnés (trajets réguliers). C'est prévisible → on peut fixer des tournées de rééquilibrage à heure fixe plutôt que de réagir au cas par cas."**

### Page 3 — Météo & Saisons
> **"La météo pilote la demande. Consulter la prévision de la veille pour dimensionner les équipes : moins de tournées les jours de pluie/froid, renfort les journées chaudes."**

---

## 📚 6. Annexes

### Termes clés

- **Locations/h (emplacements/h):** nombre moyen de vélos loués par heure
- **Heures observées:** nombre d'heures dans le dataset pour cette catégorie (fiabilité)
- **Pic:** heure avec le plus de locations
- **Rapport (×2,8):** ratio pic / moyenne horaire
- **Abonné:** usager régulier (domicile-travail)
- **Occasionnel:** usager ponctuel (balade, touriste)

---
