"""
1_Abonnes_vs_occasionnels_v2.py — Page 2/3 : Abonnés vs Occasionnels

Message : les abonnés font les pics des heures de bureau, du lundi au vendredi ;
          les occasionnels roulent surtout l'après-midi. Les pics sont donc
          réguliers et prévisibles, ce qui permet de planifier les tournées.

Visualisation : abonnés vs occasionnels, heure par heure.
"""

import altair as alt
import streamlit as st

import utils_v2 as u

st.set_page_config(page_title="Vélos · Abonnés vs occasionnels", page_icon="🚲", layout="wide")
u.appliquer_style()

# === DONNÉES ET FILTRES ===
df_complet = u.load_data()
df, filtres = u.sidebar_filters(df_complet)
if df.empty:
    u.message_vide()
    st.stop()

# === CALCUL DU TITRE ===
heures_pointe = [7, 8, 9, 16, 17, 18, 19]
pointe = df[df["heure"].isin(heures_pointe)]
part_pointe = pointe["registered"].sum() / pointe["count"].sum()

if part_pointe >= 0.85:
    fin_titre = "font presque toutes les locations"
elif part_pointe >= 0.5:
    fin_titre = "font la majorité des locations"
else:
    fin_titre = "ne sont plus majoritaires"

u.titre_minto(
    kicker="Vélos en libre-service · 2/3 · Quand ?",
    icone="🕐",
    ligne1=f"Aux heures de pointe, les abonnés",
    ligne2=fin_titre,
    pastille=u.pct(part_pointe),
    couleur=u.VERT,
    sous_titre="Part des abonnés dans les locations de 7h–9h et 16h–19h. "
               "Des usagers réguliers : la demande de pointe est prévisible d'un jour à l'autre.",
    filtres=filtres,
)

# === GRAPHIQUE : ABONNÉS VS OCCASIONNELS PAR HEURE ===
usagers = df.groupby("heure", as_index=False)[["registered", "casual"]].mean()
usagers = usagers.melt(id_vars="heure", var_name="usager", value_name="locations")
usagers["usager"] = usagers["usager"].map({"registered": "Abonnés", "casual": "Occasionnels"})
usagers["Heure"] = usagers["heure"].astype(str) + "h"
usagers["Locations/h"] = usagers["locations"].map(u.nb)

# Pics de chaque type d'usager
pics = usagers.loc[usagers.groupby("usager")["locations"].idxmax()]
pic_abo = pics[pics["usager"] == "Abonnés"].iloc[0]
pic_occ = pics[pics["usager"] == "Occasionnels"].iloc[0]

st.markdown(
    f"#### Les abonnés culminent à {int(pic_abo['heure'])}h, "
    f"les occasionnels à {int(pic_occ['heure'])}h"
)
st.caption("Deux usages différents : le trajet domicile-travail et la balade.")

# Couleurs : vert = abonnés, orange = occasionnels
couleurs = alt.Scale(domain=["Abonnés", "Occasionnels"], range=[u.VERT, u.ORANGE])

base = alt.Chart(usagers).encode(
    x=alt.X("heure:Q", title="Heure de la journée", scale=alt.Scale(domain=[0, 23], nice=False),
            axis=alt.Axis(values=list(range(0, 24, 3)), labelExpr="datum.value + 'h'", grid=False)),
    y=alt.Y("locations:Q", title="Locations par heure (moyenne)", scale=alt.Scale(zero=True)),
    color=alt.Color("usager:N", scale=couleurs),
)
lignes = base.mark_line(strokeWidth=2.5, strokeCap="round", strokeJoin="round")

# Survol interactif
survol = alt.selection_point(fields=["heure"], nearest=True, on="pointerover", empty=False)
points = base.mark_point(size=90, filled=True).encode(
    opacity=alt.condition(survol, alt.value(1), alt.value(0)),
    tooltip=[alt.Tooltip("usager:N", title="Usager"), alt.Tooltip("Heure:N"), alt.Tooltip("Locations/h:N")],
).add_params(survol)
regle = alt.Chart(usagers).mark_rule(color=u.GRILLE).encode(x="heure:Q").transform_filter(survol)

# Étiquettes au pic
pics_labels = pics.assign(etiquette=pics["usager"] + " · " + pics["heure"].astype(str) + "h")
pics_points = alt.Chart(pics_labels).mark_point(filled=True, size=110, stroke=u.FOND, strokeWidth=2).encode(
    x="heure:Q", y="locations:Q", color=alt.Color("usager:N", scale=couleurs, legend=None)
)
pics_textes = alt.Chart(pics_labels).mark_text(dy=-16, fontSize=13, fontWeight=600, color=u.ENCRE).encode(
    x="heure:Q", y="locations:Q", text="etiquette:N"
)

graphique = alt.layer(regle, lignes, points, pics_points, pics_textes)
st.altair_chart(u.style_graphique(graphique, hauteur=360), use_container_width=True, theme=None)

with st.expander("Voir les données du graphique"):
    tableau = usagers.pivot(index="heure", columns="usager", values="locations").round(0)
    tableau.index = tableau.index.astype(str) + "h"
    st.dataframe(tableau, use_container_width=True)

# === À RETENIR ===
st.markdown("---")
u.encadre(
    "Les pics de semaine viennent d'usagers réguliers : on peut fixer des tournées de "
    "rééquilibrage à heure fixe (avant 7h et avant 16h) plutôt que de réagir au cas par cas. "
    "Le week-end, prévoir des vélos en début d'après-midi pour les occasionnels.",
    genre="success"
)
