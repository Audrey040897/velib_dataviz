# 🚲 Vélo Pulse Dataviz 

Tableau de bord interactif d'analyse de demande de vélos en libre-service (Washington DC, 2011-2012).

---

## 📂 Architecture

### Structure des fichiers

```
velib_dataviz/
├── app.py                          # Page 1/3 — Synthèse
├── pages/
│   ├── 1_Abonnes_vs_occasionnels.py  # Page 2/3 — Abonnés vs Occasionnels
│   └── 2_Meteo_et_saisons.py         # Page 3/3 — Météo & Saisons
├── utils_v2.py                     # Design system & utilitaires
├── data_velib.csv                  # Dataset (10 887 heures)
├── .streamlit/config.toml          # Configuration Streamlit
├── requirements.txt                # Dépendances Python (versions figées)
├── runtime.txt                     # Version Python pour Streamlit Cloud
└── cadrage.md                      # Documentation projet
```

### Fichiers détail

| Fichier | Rôle |
|---------|------|
| `app.py` | Point d'entrée. Affiche Page 1 (synthèse, KPIs, courbes) |
| `pages/1_Abonnes_vs_occasionnels.py` | Page 2 — Deux courbes (abonnés vs occasionnels) |
| `pages/2_Meteo_et_saisons.py` | Page 3 — 3 onglets (météo, saisons, température) |
| `utils_v2.py` | Composants réutilisables + design system |
| `data_velib.csv` | 10 887 lignes (heure, locations, météo, saison, température) |
| `.streamlit/config.toml` | Thème + layout (widescreen, etc.) |
| `runtime.txt` | Fixe la version Python utilisée par Streamlit Cloud |

---

## 🛠️ Installation

### Prérequis
- Python 3.8+
- pip ou conda

### Étapes

1. **Cloner le repo**
   ```bash
   git clone https://github.com/Audrey040897/velib_dataviz.git
   cd velib_dataviz
   ```

2. **Créer un environnement virtuel** (recommandé)
   ```bash
   python -m venv venv
   source venv/bin/activate  # Sur Windows: venv\Scripts\activate
   ```

3. **Installer les dépendances**
   ```bash
   pip install -r requirements.txt
   ```

### Dépendances

Versions figées dans `requirements.txt` (identiques à l'environnement testé, pour éviter qu'un rebuild Streamlit Cloud casse l'app avec une nouvelle version de lib) :

```
streamlit==1.64.0
pandas==3.0.6
altair==6.3.0
numpy==2.5.3
scipy==1.18.1
scikit-learn==1.9.1
```

---

## 🚀 Lancement

### En local

```bash
streamlit run app.py
```

L'app s'ouvre automatiquement à `http://localhost:8501`

### En production

Déployer via [Streamlit Community Cloud](https://share.streamlit.io) :
1. Connecter le repo `Audrey040897/velib_dataviz` (branche `main`)
2. Fichier principal : `app.py`
3. Choisir un sous-domaine personnalisé fixe (`App URL` dans les paramètres avancés) pour garder un lien stable d'un redéploiement à l'autre

*(URL production : à renseigner une fois le sous-domaine choisi)*

---

## 📖 Utilisation

### Navigation

- **Sidebar gauche:** 4 filtres multi-sélection (Année, Saison, Type de jour, Météo)
- **Onglets supérieurs:** 3 pages (Synthèse, Abonnés vs Occasionnels, Météo & Saisons)
- Filtres partagés entre pages via `session_state`

### Filtres

| Filtre | Options | Effet |
|--------|---------|-------|
| **Année** | 2011, 2012 | Isole une année |
| **Saison** | Janv–mars, Avr–juin, Juil–sept, Oct–déc | Contraste saisonnier |
| **Type de jour** | Jour ouvré, Week-end | Patterns différents |
| **Météo** | Clair, Nuageux, Pluie ou neige, Tempête | Impact météo |

**Note:** Les catégories avec < 30 heures observées sont masquées pour fiabilité.

---

## 🔧 Maintenance

### Ajouter une page

1. Créer `pages/3_NomPage.py` dans le dossier `pages/`
2. Importer depuis `utils_v2.py`
3. Relancer l'app

### Actualiser les données

Remplacer `data_velib.csv` et relancer.

### Modifier le design

Tous les composants visuels sont dans `utils_v2.py`:
- `titre_minto()` — Titre avec kicker + conclusion
- `tuile_kpi()` — Affichage KPI
- `encadre()` — Boîte info
- `style_graphique()` — Mise en forme graphique

---

## 📊 Données

**Source:** Bike Sharing Demand (UCI ML)  
**Périmètre:** Washington DC, 2011-2012  
**Taille:** 10 887 heures  
**Colonnes:**
- `datetime` — Horodatage
- `count` — Total locations (mesure principale)
- `registered` — Locations abonnés
- `casual` — Locations occasionnels
- `temp` — Température (°C)
- `weather` — Conditions (1-4)
- `season` — Saison (1-4)
- `holiday`, `workingday` — Type de jour

---

## 🤝 Contribution

Si améliorations/suggestions, créer une issue ou pull request.

---

## 📄 Documentation

- `cadrage.md` — Contexte, objectifs, messages clés
- Code commenté dans `app.py`, `utils_v2.py`

---

**Dernière MAJ:** Septembre 2026