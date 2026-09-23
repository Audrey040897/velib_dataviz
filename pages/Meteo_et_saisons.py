"""
2_Meteo_et_saisons_v2.py — Page 3/3 : Météo et Saisons

Message : la météo pilote la demande. La pluie la fait chuter d'environ 40 %,
          le froid la divise, l'été et la chaleur la font monter.

Un onglet par visualisation:
  1. Locations selon la météo (barres horizontales)
  2. Locations selon la saison (colonnes)
  3. Locations selon la température (colonnes par tranche de 5 °C)
"""

import altair as alt
import pandas as pd
import streamlit as st

import utils_v2 as u

st.set_page_config(page_title="Vélos · Météo et saisons", page_icon="🚲", layout="wide")
u.appliquer_style()

# === DONNÉES ET FILTRES ===
df_complet = u.load_data()
df, filtres = u.sidebar_filters(df_complet)
if df.empty:
    u.message_vide()
    st.stop()

# === CALCUL DU TITRE ===
meteo = (
    df.groupby("meteo")["count"].agg(moyenne="mean", heures="size")
    .reindex(list(u.METEOS.values()))
    .dropna()
    .reset_index()
)

if {"Clair", "Pluie ou neige"} <= set(meteo["meteo"]):
    clair = meteo.loc[meteo["meteo"] == "Clair", "moyenne"].iloc[0]
    pluie = meteo.loc[meteo["meteo"] == "Pluie ou neige", "moyenne"].iloc[0]
    ecart = pluie / clair - 1
    pastille = u.pct(-ecart)
    ligne1 = "La pluie fait chuter"
    ligne2 = "la demande de"
    sous_titre = "Écart entre les locations moyennes par heure sous la pluie et par temps clair."
else:
    ecart, pastille = None, None
    ligne1 = "La météo pèse"
    ligne2 = "sur la demande"
    sous_titre = "Cochez 'Clair' et 'Pluie ou neige' dans les filtres pour mesurer l'effet de la pluie."

u.titre_minto(
    kicker="Vélos en libre-service · 3/3 · Pourquoi ça varie ?",
    icone="⛅",
    ligne1=ligne1,
    ligne2=ligne2,
    pastille=pastille,
    couleur=u.BLEU,
    sous_titre=sous_titre + " Les onglets montrent aussi l'effet de la saison et de la température.",
    filtres=filtres,
)

onglet1, onglet2, onglet3 = st.tabs(["Météo", "Saisons", "Température"])


def barres(data, champ_categorie, champ_valeur, categorie_forte, ordre, horizontal, titre_axe):
    """Construit un graphique en barres avec une barre mise en avant."""
    data = data.copy()
    data["Valeur"] = data[champ_valeur].map(u.nb) + " /h"
    data["Heures observées"] = data["heures"].map(u.nb)

    # Bleu vif pour la catégorie du message, bleu pâle pour le contexte
    couleur = alt.condition(
        alt.datum[champ_categorie] == categorie_forte,
        alt.value(u.BLEU),
        alt.value(u.BLEU_PALE),
    )
    axe_valeur = alt.X if horizontal else alt.Y
    axe_categorie = alt.Y if horizontal else alt.X
    encodage = {
        ("x" if horizontal else "y"): axe_valeur(
            f"{champ_valeur}:Q", title=titre_axe, scale=alt.Scale(zero=True),
            axis=alt.Axis(grid=True),
        ),
        ("y" if horizontal else "x"): axe_categorie(
            f"{champ_categorie}:N", title=None, sort=ordre,
            axis=alt.Axis(labelAngle=0, labelFontSize=13, labelColor=u.ENCRE, grid=False),
        ),
    }
    base = alt.Chart(data).encode(**encodage)
    rectangles = base.mark_bar(size=24, cornerRadiusEnd=4).encode(
        color=couleur,
        tooltip=[
            alt.Tooltip(f"{champ_categorie}:N", title="Catégorie"),
            alt.Tooltip("Valeur:N", title="Locations moyennes"),
            alt.Tooltip("Heures observées:N"),
        ],
    )
    if horizontal:
        textes = base.mark_text(align="left", dx=8, fontSize=13, fontWeight=600, color=u.ENCRE)
    else:
        textes = base.mark_text(baseline="bottom", dy=-6, fontSize=13, fontWeight=600, color=u.ENCRE)
    return alt.layer(rectangles, textes.encode(text="Valeur:N"))


# === ONGLET 1 : MÉTÉO ===
with onglet1:
    # Enlever les météos avec trop peu d'heures (< 30) pour fiabilité
    meteo_fiable = meteo[meteo["heures"] >= 30]
    
    if ecart is not None:
        st.markdown(f"#### Par temps de pluie, {u.pct(-ecart)} de locations en moins")
    else:
        st.markdown("#### Locations moyennes selon la météo")
    st.caption("'Pluie ou neige' regroupe aussi les orages. Les météos avec moins de 30 heures observées sont masquées.")

    if meteo_fiable.empty:
        st.info("Pas assez d'heures observées avec ces filtres. Les moyennes seraient trop fragiles (< 30 heures). Élargissez votre sélection de filtres.")
    else:
        graphique = barres(meteo_fiable, "meteo", "moyenne", "Pluie ou neige", list(u.METEOS.values()),
                           horizontal=True, titre_axe="Locations par heure (moyenne)")
        st.altair_chart(u.style_graphique(graphique, hauteur=220), use_container_width=True, theme=None)

        with st.expander("Voir les données du graphique"):
            st.dataframe(meteo_fiable.round(0).rename(columns={"meteo": "Météo", "moyenne": "Locations/h", "heures": "Heures"}),
                         hide_index=True, use_container_width=True)

    # Note sur l'effet contrôlé de la pluie
    if ecart is not None:
        croise = df[df["meteo"].isin(["Clair", "Pluie ou neige"])]
        moyennes = croise.groupby(["saison", "heure", "meteo"])["count"].mean().unstack("meteo")
        nb_pluie = croise[croise["meteo"] == "Pluie ou neige"].groupby(["saison", "heure"]).size()
        ecarts = (moyennes["Pluie ou neige"] / moyennes["Clair"] - 1).dropna()
        poids = nb_pluie.reindex(ecarts.index)
        if poids.sum() > 0:
            ecart_controle = (ecarts * poids).sum() / poids.sum()
            u.encadre(
                f"La pluie tombe plus souvent à certaines saisons et heures. En comparant pluie et temps clair "
                f"à même saison et même heure, l'écart reste de {u.pct(ecart_controle, signe=True)} : l'effet vient bien de la pluie.",
                genre="note",
            )

# === ONGLET 2 : SAISONS ===
with onglet2:
    saisons = (
        df.groupby("saison")["count"].agg(moyenne="mean", heures="size")
        .reindex(list(u.SAISONS.values())).dropna().reset_index()
    )
    calme = saisons.loc[saisons["moyenne"].idxmin()]
    forte = saisons.loc[saisons["moyenne"].idxmax()]
    if len(saisons) > 1:
        rapport = f"{forte['moyenne'] / calme['moyenne']:.1f}".replace(".", ",")
        st.markdown(f"#### En {calme['saison'].lower()}, {rapport} fois moins que en {forte['saison'].lower()}")
    else:
        st.markdown(f"#### En {calme['saison'].lower()}: {u.nb(calme['moyenne'])} locations/h")
    st.caption("Saisons nommées par leurs mois : janvier–mars, avril–juin, juillet–septembre, octobre–décembre.")

    graphique = barres(saisons, "saison", "moyenne", calme["saison"], list(u.SAISONS.values()),
                       horizontal=False, titre_axe="Locations par heure (moyenne)")
    st.altair_chart(u.style_graphique(graphique, hauteur=320), use_container_width=True, theme=None)

    with st.expander("Voir les données du graphique"):
        st.dataframe(saisons.round(0).rename(columns={"saison": "Saison", "moyenne": "Locations/h", "heures": "Heures"}),
                     hide_index=True, use_container_width=True)

# === ONGLET 3 : TEMPÉRATURE ===
with onglet3:
    bornes = [0, 5, 10, 15, 20, 25, 30, 35, 45]
    etiquettes = ["0–5 °C", "5–10 °C", "10–15 °C", "15–20 °C", "20–25 °C", "25–30 °C", "30–35 °C", "35 °C et +"]
    temp = df.assign(tranche=pd.cut(df["temp"], bornes, labels=etiquettes))
    temp = (
        temp.groupby("tranche", observed=True)["count"].agg(moyenne="mean", heures="size")
        .reset_index()
    )
    temp["tranche"] = temp["tranche"].astype(str)
    temp = temp[temp["heures"] >= 30]

    if temp.empty:
        st.info("Pas assez d'heures observées avec ces filtres pour comparer les températures.")
    else:
        froide, chaude = temp.iloc[0], temp.loc[temp["moyenne"].idxmax()]
        rapport = f"{chaude['moyenne'] / froide['moyenne']:.1f}".replace(".", ",")
        st.markdown(f"#### À {chaude['tranche']}, {rapport} fois plus que à {froide['tranche']}")
        st.caption("Chaque colonne = moyenne des heures. Les tranches de moins de 30 heures sont masquées.")

        graphique = barres(temp, "tranche", "moyenne", chaude["tranche"], etiquettes,
                           horizontal=False, titre_axe="Locations par heure (moyenne)")
        st.altair_chart(u.style_graphique(graphique, hauteur=320), use_container_width=True, theme=None)

        with st.expander("Voir les données du graphique"):
            st.dataframe(temp.round(0).rename(columns={"tranche": "Température", "moyenne": "Locations/h", "heures": "Heures"}),
                         hide_index=True, use_container_width=True)

# === À RETENIR ===
st.markdown("---")
u.encadre(
    "Consulter la prévision météo de la veille pour dimensionner les équipes : "
    "moins de tournées les jours de pluie et par grand froid, "
    "renfort les journées chaudes de juillet à septembre, surtout aux heures de pointe.",
    genre="success"
)
