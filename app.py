"""
app_v2.py — Page 1/3 : SYNTHÈSE (point d'entrée : `streamlit run app_v2.py`).

Refactorisation visuelle:
  ✅ utils_v2 : palette B moderne (Bleu #3b82f6, Vert #10b981, Orange #f59e0b)
  ✅ Police Inter (Google Fonts)
  ✅ Border-radius augmentés (12-16px)
  ✅ Shadows + Depth pour élévation
  ✅ Espacement optimisé

Logique identique à app.py — seul le design change.

Audience : le responsable des opérations du service de vélos en libre-service.
Message   : la demande suit les trajets domicile-travail. En semaine, deux pics
            (≈ 8h et 17h) concentrent les locations, et la pluie les fait chuter.
            Il faut donc remettre des vélos en place juste avant ces pics.

Structure de la page:
  - en-tête  : titre Minto (conclusion + pastille gradient)
  - zone KPIs : 3 indicateurs modernes avec contexte
  - zone détail : courbe heure par heure, carte de chaleur heure × jour
  - encadré « À retenir » : l'action à mener
"""

import altair as alt
import pandas as pd
import streamlit as st

import utils_v2 as u  # Design system v2 : couleurs, composants, filtres

# === CONFIG PAGE ===
st.set_page_config(page_title="Vélos · Synthèse", page_icon="🚲", layout="wide")
u.appliquer_style()

# === DONNÉES ET FILTRES ===
df_complet = u.load_data()                  # lu une seule fois grâce au cache
df, filtres = u.sidebar_filters(df_complet) # données filtrées + résumé

# Arrêt propre si aucune donnée
if df.empty:
    u.message_vide()
    st.stop()

# === CALCULS : PROFIL HORAIRE ===
# Nombre moyen de locations pour chaque heure (0h–23h),
# séparément pour les jours ouvrés et les week-ends.
# On prend la MOYENNE (pas la somme) pour éviter que 2 ans de données
# donnent des chiffres plus gros sans que la demande ait réellement changé.
profil = df.groupby(["type_jour", "heure"], as_index=False)["count"].mean()


def pics_du_jour(p):
    """Trouve le pic du matin (5h–11h) et le pic du soir (15h–20h).
    
    p : DataFrame avec les colonnes heure et count, pour un seul type de jour.
    Renvoie une liste de lignes (heure, count), une par pic trouvé.
    """
    pics = []
    for debut, fin in [(5, 11), (15, 20)]:
        creneau = p[p["heure"].between(debut, fin)]
        if not creneau.empty:
            pics.append(creneau.loc[creneau["count"].idxmax()])
    return pics


ouvre = profil[profil["type_jour"] == u.JOUR_OUVRE]
weekend = profil[profil["type_jour"] == u.WEEK_END]

# Le titre s'adapte aux filtres : si seul le week-end est sélectionné,
# il n'y a plus de pics à 8h/17h.
if not ouvre.empty:
    pics = pics_du_jour(ouvre)
    heures_pics = " et ".join(f"{int(p['heure'])}h" for p in pics)
    rapport = max(p["count"] for p in pics) / ouvre["count"].mean()
    ligne1 = "En semaine, la demande explose"
    ligne2 = f"à {heures_pics}"
    sous_titre = ("Les trajets domicile-travail font deux pics par jour ouvré. "
                  "Ce sont les moments où les stations risquent de se vider.")
else:
    pics = [weekend.loc[weekend["count"].idxmax()]]
    rapport = pics[0]["count"] / weekend["count"].mean()
    ligne1 = "Le week-end, la demande culmine"
    ligne2 = f"vers {int(pics[0]['heure'])}h"
    sous_titre = "Sans trajets domicile-travail, la demande forme une seule bosse en début d'après-midi."

# Formatage français du rapport : 2.8 -> « ×2,8 »
pastille = f"×{rapport:.1f}".replace(".", ",")

# === EN-TÊTE (Titre Minto) ===
u.titre_minto(
    kicker="Vélos en libre-service · 1/3 · Synthèse",
    icone="🚲",
    ligne1=ligne1,
    ligne2=ligne2,
    pastille=pastille,
    couleur=u.BLEU,
    sous_titre=sous_titre + f" La pastille compare le pic à la moyenne ({pastille}).",
    filtres=filtres,
)

# === ZONE KPIs (3 INDICATEURS MODERNES) ===
col1, col2, col3 = st.columns(3)

# KPI 1 — Heure de pointe
par_heure = df.groupby("heure")["count"].mean()
heure_pic = int(par_heure.idxmax())
ratio_pic = par_heure.max() / par_heure.mean()
with col1:
    u.tuile_kpi(
        label="Heure de pointe",
        icone="clock",
        couleur=u.BLEU,
        valeur=f"{heure_pic}h",
        contexte=(f"{u.nb(par_heure.max())} locations/h, "
                  f"soit ×{ratio_pic:.1f} la moyenne horaire".replace(".", ",")),
    )

# KPI 2 — Effet de la pluie
clair = df.loc[df["meteo"] == "Clair", "count"].mean()
pluie = df.loc[df["meteo"] == "Pluie ou neige", "count"].mean()
with col2:
    if clair == clair and pluie == pluie:  # NaN ≠ NaN
        u.tuile_kpi(
            label="Effet de la pluie",
            icone="cloud-rain",
            couleur=u.BLEU,
            valeur=u.pct(pluie / clair - 1, signe=True),
            contexte=f"{u.nb(pluie)} locations/h sous la pluie, contre {u.nb(clair)} par temps clair",
        )
    else:
        u.tuile_kpi("Effet de la pluie", "cloud-rain", u.BLEU, "—",
                    "Cochez « Clair » et « Pluie ou neige » dans les filtres pour comparer")

# KPI 3 — Part des abonnés (trajets réguliers = prévisibles)
part_abonnes = df["registered"].sum() / df["count"].sum()
with col3:
    annees = sorted(df["annee"].unique())
    if len(annees) == 2:
        parts = df.groupby("annee").apply(
            lambda g: g["registered"].sum() / g["count"].sum(), include_groups=False
        )
        contexte = f"{u.pct(parts.iloc[0])} en 2011 → {u.pct(parts.iloc[1])} en 2012 : des trajets réguliers"
    else:
        contexte = f"en {annees[0]} : des trajets réguliers, donc prévisibles"
    u.tuile_kpi("Part des abonnés", "id-card", u.VERT, u.pct(part_abonnes), contexte)

st.markdown("")  # Air entre KPIs et graphique

# === ZONE DÉTAIL 1 : COURBE HORAIRE ===
st.markdown("#### 📊 Locations moyennes par heure")

# Colonnes pour les infobulles
profil["Heure"] = profil["heure"].astype(str) + "h"
profil["Locations/h"] = profil["count"].map(u.nb)

# Couleurs : jour ouvré en bleu vif (message), week-end en bleu pâle (contexte)
couleurs = alt.Scale(domain=[u.JOUR_OUVRE, u.WEEK_END], range=[u.BLEU, u.BLEU_PALE])

base = alt.Chart(profil).encode(
    x=alt.X(
        "heure:Q",
        title="Heure de la journée",
        scale=alt.Scale(domain=[0, 23], nice=False),
        axis=alt.Axis(values=list(range(0, 24, 3)), labelExpr="datum.value + 'h'", grid=False),
    ),
    y=alt.Y("count:Q", title="Locations par heure (moyenne)", scale=alt.Scale(zero=True)),
    color=alt.Color("type_jour:N", scale=couleurs, legend=alt.Legend(orient="top")),
)

# Lignes fines, arrondies
lignes = base.mark_line(strokeWidth=2.5, strokeCap="round", strokeJoin="round")

# Survol interactif
survol = alt.selection_point(fields=["heure"], nearest=True, on="pointerover", empty=False)
points_survol = base.mark_point(size=90, filled=True, opacity=0).encode(
    opacity=alt.condition(survol, alt.value(1), alt.value(0)),
    tooltip=[
        alt.Tooltip("type_jour:N", title="Type de jour"),
        alt.Tooltip("Heure:N"),
        alt.Tooltip("Locations/h:N"),
    ],
).add_params(survol)

# Trait vertical à l'heure survolée (lecture facile des deux courbes)
regle = alt.Chart(profil).mark_rule(color=u.GRILLE, strokeWidth=1).encode(x="heure:Q").transform_filter(survol)

# Étiquettes directes SÉLECTIVES sur les pics uniquement
table_pics = profil.merge(
    pd.DataFrame([{"heure": int(p["heure"]), "type_jour": p["type_jour"]} for p in pics])
)
table_pics["etiquette"] = table_pics["heure"].astype(str) + "h · " + table_pics["count"].map(u.nb) + " /h"

pics_points = alt.Chart(table_pics).mark_point(
    filled=True, size=110, color=u.BLEU, stroke=u.FOND, strokeWidth=2
).encode(x="heure:Q", y="count:Q")

pics_textes = alt.Chart(table_pics).mark_text(
    dy=-16, fontSize=13, fontWeight=600, color=u.ENCRE
).encode(x="heure:Q", y="count:Q", text="etiquette:N")

graphique_courbe = alt.layer(regle, lignes, points_survol, pics_points, pics_textes)
st.altair_chart(u.style_graphique(graphique_courbe, hauteur=360), use_container_width=True, theme=None)

# Tableau accessible (sans survol)
with st.expander("Voir les données du graphique"):
    tableau = profil.pivot(index="heure", columns="type_jour", values="count").round(0)
    tableau.index = tableau.index.astype(str) + "h"
    st.dataframe(tableau, use_container_width=True)

# === ZONE DÉTAIL 2 : CARTE DE CHALEUR (HEURE × JOUR) ===
grille = df.groupby(["jour_semaine", "heure"], as_index=False)["count"].agg(count="mean", heures="size")
grille["Heure"] = grille["heure"].astype(str) + "h"
grille["Locations/h"] = grille["count"].map(u.nb)

# Case la plus chargée (calculée automatiquement)
fiables = grille[grille["heures"] >= 20]
top = (fiables if not fiables.empty else grille).loc[lambda g: g["count"].idxmax()]

st.markdown(
    f"#### 🔥 Le créneau le plus chargé : **{top['jour_semaine'].lower()} à {int(top['heure'])}h** "
    f"({u.nb(top['count'])} locations/h)"
)
st.caption("Plus la case est foncée, plus il y a de locations. Lisez les colonnes 8h et 17h–18h du lundi au vendredi.")

if st.session_state.get("f_type_jour") == u.WEEK_END:
    st.caption("⚠️ Avec le filtre « Week-end ou férié », les lignes du lundi au vendredi ne contiennent "
               "que les jours fériés, donc peu d'heures : lisez-les avec prudence.")

# Carte de chaleur : dégradé monochrome (bleu pâle → bleu foncé)
carte = alt.Chart(grille).mark_rect(
    stroke=u.FOND, strokeWidth=2, cornerRadius=3,
).encode(
    x=alt.X("heure:O", title="Heure de la journée",
            axis=alt.Axis(labelExpr="datum.value + 'h'", labelAngle=0,
                          values=list(range(0, 24, 2)))),
    y=alt.Y("jour_semaine:N", title=None, sort=u.JOURS),
    color=alt.Color(
        "count:Q",
        title="Locations/h",
        scale=alt.Scale(range=[u.tint(u.BLEU, 0.08), "#12406f"], zero=True),
        legend=alt.Legend(orient="top", direction="horizontal", gradientLength=220, title="Locations/h"),
    ),
    tooltip=[
        alt.Tooltip("jour_semaine:N", title="Jour"),
        alt.Tooltip("Heure:N"),
        alt.Tooltip("Locations/h:N"),
        alt.Tooltip("heures:Q", title="Heures observées"),
    ],
)
st.altair_chart(u.style_graphique(carte, hauteur=300), use_container_width=True, theme=None)

with st.expander("Voir les données du graphique"):
    tableau = grille.pivot(index="jour_semaine", columns="heure", values="count").reindex(u.JOURS).round(0)
    st.dataframe(tableau, use_container_width=True)

# === À RETENIR : L'ACTION ===
st.markdown("---")

if not ouvre.empty:
    avant = " et ".join(f"avant {int(p['heure']) - 1}h" for p in pics)
    u.encadre(
        f"Planifier le rééquilibrage des stations {avant} les jours ouvrés, "
        "et réduire les équipes les jours de pluie. Le détail par type d'usager est page 2, l'effet de la météo page 3.",
        genre="success"
    )
else:
    u.encadre(
        f"Le week-end, une seule tournée de rééquilibrage avant {int(pics[0]['heure']) - 1}h suffit : "
        "la demande monte progressivement et forme une seule bosse.",
        genre="success"
    )