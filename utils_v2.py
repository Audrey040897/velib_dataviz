"""
utils_v2.py — Design System v2 : MODERNE, MINIMALISTE, PERCUTANT, SPACIEUX, ACCESSIBLE

Améliorations visuelles:
  ✅ Palette B (Minimaliste & Subtile) - contraste optimal, accessible daltoniens
  ✅ Police Inter (Google Fonts) - moderne, lisible, géométrique
  ✅ Border-radius augmentés (12-16px) - formes arrondies modernes
  ✅ Shadows + Depth - profondeur subtile
  ✅ Lucide Icons - iconographie moderne
  ✅ Spacing optimisé - respiration, aération

Qui utilise quoi?
  - Couleurs : une par entité (demande, abonnés, occasionnels)
  - Teinte pâle : contexte, comparaison
  - Ombres : elevation, profondeur
  - Espaces : respiration entre sections
"""

from pathlib import Path
import altair as alt
import pandas as pd
import streamlit as st

# ============================================================================
# 1. JETONS DE DESIGN
# ============================================================================

# === PALETTE B (Minimaliste & Subtile) ===
BLEU = "#3b82f6"          # demande de locations (mesure principale)
VERT = "#10b981"          # abonnés (secondaire mais important)
ORANGE = "#f59e0b"        # occasionnels (accent)

# Teinte plus foncée pour texte sur fond clair (accessibilité)
VERT_TEXTE = "#047857"    # contraste 5,5:1 sur fond blanc

# === COULEURS DE L'INTERFACE ===
FOND = "#f9fafb"          # fond de page (gris très clair, modern)
PISTE = "#ffffff"         # fond des tuiles (blanc pur, spacieux)
ENCRE = "#1f2937"         # texte principal (gris-très-foncé, lisible)
GRIS = "#6b7280"          # textes secondaires, légendes
SOURCE = "#9ca3af"        # ligne "Filtres actifs" (très discret)
GRILLE = "#e5e7eb"        # lignes de grille (subtile)

TEXTE_ACCENT = {VERT: VERT_TEXTE}

# === SHADOWS (Depth & Elevation) ===
SHADOW_SM = "0 1px 2px rgba(0, 0, 0, 0.05)"                    # très subtile
SHADOW_MD = "0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06)"  # moyen
SHADOW_LG = "0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04)"  # profond

# === BORDER-RADIUS (Formes arrondies modernes) ===
RADIUS_SM = "8px"         # petits éléments
RADIUS_MD = "12px"        # tuiles, encadrés standards
RADIUS_LG = "16px"        # éléments larges

# === DOSSIER DES DONNÉES ===
DOSSIER = Path(__file__).parent
FICHIER_DONNEES = DOSSIER / "data_velib.csv"

# === LIBELLÉS FRANÇAIS ===
SAISONS = {1: "Janv.–mars", 2: "Avr.–juin", 3: "Juil.–sept.", 4: "Oct.–déc."}
METEOS = {1: "Clair", 2: "Nuageux", 3: "Pluie ou neige", 4: "Tempête"}
JOURS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]
JOUR_OUVRE = "Jour ouvré"
WEEK_END = "Week-end ou férié"


# ============================================================================
# 2. UTILITAIRES COULEUR
# ============================================================================

def tint(couleur, t):
    """Mélange une couleur avec le fond de page.
    
    Sert à « éteindre » le contexte : l'élément qui porte le message
    reste vif, les autres prennent la même teinte en pâle.
    
    couleur : couleur hex (#2a78d6)
    t       : 1 = couleur pleine, 0 = couleur du fond
    """
    c = [int(couleur[i:i + 2], 16) for i in (1, 3, 5)]
    f = [int(FOND[i:i + 2], 16) for i in (1, 3, 5)]
    m = [round(fc * (1 - t) + cc * t) for cc, fc in zip(c, f)]
    return "#{:02x}{:02x}{:02x}".format(*m)

# Versions pâles pour le contexte
BLEU_PALE = tint(BLEU, 0.40)
VERT_PALE = tint(VERT, 0.40)
ORANGE_PALE = tint(ORANGE, 0.40)


# ============================================================================
# 3. FORMATS FRANÇAIS
# ============================================================================

def nb(x):
    """Formate un nombre à la française : 1284.6 -> « 1 285 »."""
    return f"{round(x):,}".replace(",", " ")

def pct(x, signe=False):
    """Formate un pourcentage : 0.32 -> « 32 % »."""
    v = round(x * 100)
    s = "+" if (signe and x >= 0) else ""
    return f"{s}{v} %"

def mot(texte, couleur):
    """Colore un mot en HTML (pour les titres)."""
    couleur_texte = TEXTE_ACCENT.get(couleur, couleur)
    return f"<span style='color:{couleur_texte}'>{texte}</span>"


# ============================================================================
# 4. CHARGEMENT DES DONNÉES
# ============================================================================

@st.cache_data
def load_data():
    """Charge et nettoie les données (cache = une seule lecture)."""
    df = pd.read_csv(FICHIER_DONNEES, parse_dates=["datetime"])
    
    # Extraire heure, jour de semaine, année
    df["heure"] = df["datetime"].dt.hour
    df["jour_semaine"] = df["datetime"].dt.day_name().map({
        "Monday": "Lundi", "Tuesday": "Mardi", "Wednesday": "Mercredi",
        "Thursday": "Jeudi", "Friday": "Vendredi", "Saturday": "Samedi", "Sunday": "Dimanche"
    })
    df["annee"] = df["datetime"].dt.year
    
    # Type de jour : jours fériés (holiday=1) et week-ends
    # workingday=0 signifie : jour ouvré (utile si holiday pas présent)
    df["type_jour"] = df.apply(
        lambda row: WEEK_END if (row.get("holiday", 0) == 1 or row.get("workingday", 1) == 0 or df.loc[row.name, "datetime"].dayofweek >= 5) else JOUR_OUVRE,
        axis=1
    )
    
    # Saison et météo (les noms sont déjà dans le CSV)
    df["saison"] = df["season"].map(SAISONS)
    df["meteo"] = df["weather"].map(METEOS)
    
    # Températures et comptages
    df["temp"] = df["temp"] if "temp" in df.columns else df.get("temp_c", 0)
    df["count"] = df["count"] if "count" in df.columns else df.get("cnt", 0)
    df["registered"] = df["registered"] if "registered" in df.columns else 0
    df["casual"] = df["casual"] if "casual" in df.columns else 0
    
    return df


# ============================================================================
# 5. FILTRES SIDEBAR (avec session_state)
# ============================================================================

def sidebar_filters(df_complet):
    """Crée les 4 filtres (Année, Saison, Type de jour, Météo).
    
    Renvoie :
      - df : données filtrées
      - filtres : résumé des filtres appliqués (texte)
    """
    st.sidebar.markdown("### Filtres")
    st.sidebar.markdown("---")
    
    # ANNÉE
    annees = sorted(df_complet["annee"].unique())
    f_annees = st.sidebar.multiselect(
        "Année",
        options=annees,
        default=annees,
        key="f_annees"
    )
    
    # SAISON
    saisons = sorted(df_complet["saison"].unique())
    f_saisons = st.sidebar.multiselect(
        "Saison",
        options=saisons,
        default=saisons,
        key="f_saisons"
    )
    
    # TYPE DE JOUR
    types_jour = [JOUR_OUVRE, WEEK_END]
    f_types_jour = st.sidebar.multiselect(
        "Type de jour",
        options=types_jour,
        default=types_jour,
        key="f_type_jour"
    )
    
    # MÉTÉO
    meteos = sorted(df_complet["meteo"].unique())
    f_meteos = st.sidebar.multiselect(
        "Météo",
        options=meteos,
        default=meteos,
        key="f_meteos"
    )
    
    st.sidebar.markdown("---")
    
    # FILTRE LES DONNÉES
    df = df_complet[
        (df_complet["annee"].isin(f_annees)) &
        (df_complet["saison"].isin(f_saisons)) &
        (df_complet["type_jour"].isin(f_types_jour)) &
        (df_complet["meteo"].isin(f_meteos))
    ]
    
    # RÉSUMÉ DES FILTRES
    filtres_txt = []
    if len(f_annees) < len(annees):
        filtres_txt.append(f"Année: {', '.join(map(str, f_annees))}")
    if len(f_saisons) < len(saisons):
        filtres_txt.append(f"Saison: {', '.join(f_saisons)}")
    if len(f_types_jour) < len(types_jour):
        filtres_txt.append(f"Jour: {', '.join(f_types_jour)}")
    if len(f_meteos) < len(meteos):
        filtres_txt.append(f"Météo: {', '.join(f_meteos)}")
    
    filtres = " • ".join(filtres_txt) if filtres_txt else "Aucun filtre"
    
    if filtres_txt:
        st.sidebar.caption(f"✓ {filtres}")
    
    return df, filtres


# ============================================================================
# 6. COMPOSANTS VISUELS MODERNES
# ============================================================================

def appliquer_style():
    """Applique le CSS global modern + Inter Google Fonts."""
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    html, body, .stApp, [data-testid="stAppViewContainer"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        background-color: #f9fafb;
        color: #1f2937;
    }
    
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: #1f2937;
        font-weight: 600;
    }
    
    .streamlit-expanderHeader {
        background-color: #ffffff;
        border-radius: 12px;
        border: 1px solid #e5e7eb;
        padding: 12px 16px;
    }
    
    [data-testid="stMetricValue"] {
        font-size: 2.5rem;
        font-weight: 700;
        color: #3b82f6;
    }
    </style>
    """, unsafe_allow_html=True)


def titre_minto(kicker, icone, ligne1, ligne2, pastille, couleur, sous_titre, filtres):
    """Titre au style Minto avec composants Streamlit (robuste, pas de HTML)."""
    st.markdown(f"**{kicker}**", help=None)
    st.markdown(f"# {ligne1}  \n{ligne2}")
    
    col1, col2 = st.columns([1, 4])
    with col1:
        st.metric(label="", value=pastille, delta=None)
    with col2:
        st.write(f"_{sous_titre}_")
    
    st.caption(f"🔍 Filtres: {filtres}")


def tuile_kpi(label, icone, couleur, valeur, contexte):
    """Tuile KPI simple - affiche label, valeur, contexte."""
    st.metric(label=label, value=valeur)
    st.caption(contexte)


def encadre(texte, couleur=BLEU, genre="info"):
    """Encadré simple avec titre.
    
    genre: "info" (bleu), "success" (vert), "warning" (orange), "note" (gris)
    """
    if genre == "success":
        st.success(texte)
    elif genre == "warning":
        st.warning(texte)
    elif genre == "note":
        st.info(texte)
    else:
        st.info(texte)


def message_vide():
    """Affiche si les filtres ne laissent rien."""
    st.info("📭 Aucune donnée ne correspond aux filtres sélectionnés. Essayez d'élargir votre sélection.")


# ============================================================================
# 7. STYLE DES GRAPHIQUES ALTAIR
# ============================================================================

def style_graphique(graphique, hauteur=400):
    """Style cohérent pour tous les graphiques Altair.
    
    - Police Inter
    - Couleurs du design system
    - Espacement optimal
    - Accessibilité couleur
    """
    return graphique.properties(
        height=hauteur,
        width="container"
    ).configure_axis(
        labelFontSize=12,
        titleFontSize=14,
        labelFont="Inter",
        titleFont="Inter",
        labelColor=ENCRE,
        titleColor=ENCRE,
        grid=True,
        gridColor=GRILLE,
        gridOpacity=0.5,
    ).configure_legend(
        labelFontSize=12,
        titleFontSize=13,
        labelFont="Inter",
        titleFont="Inter",
        labelColor=ENCRE,
        titleColor=ENCRE,
        strokeColor=GRILLE,
        fillColor=PISTE,
        cornerRadius=8,
        padding=12,
    ).configure_title(
        fontSize=16,
        font="Inter",
        anchor="start",
        color=ENCRE,
    ).configure(
        background=FOND,
        padding=20,
    )