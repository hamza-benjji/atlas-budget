"""
P4 - Atlas Industrie : Budget contre Réalisé
Application Streamlit de contrôle de gestion (données fictives).
Lancement : streamlit run app.py
"""
import altair as alt
import pandas as pd
import streamlit as st

# ------------------------------------------------------------
# 1) Réglages de la page
# ------------------------------------------------------------
st.set_page_config(page_title="Atlas Industrie - Budget vs Réalisé",
                   page_icon="📊", layout="wide")

# Un peu de CSS (le langage de mise en forme des pages web) pour
# remonter les filtres et réduire les espaces dans la barre de gauche
st.markdown("""
<style>
section[data-testid="stSidebar"] [data-testid="stSidebarHeader"] {
    height: 2rem; padding-top: 0.25rem; padding-bottom: 0;
}
section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
    padding-top: 0;
}
section[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: 0.5rem;
}
section[data-testid="stSidebar"] h2 {
    padding-top: 0; padding-bottom: 0.25rem;
}
[data-testid="stMainBlockContainer"], .block-container {
    padding-top: 2rem;
}
/* Chiffres clés : taille qui s'adapte à la largeur de l'écran (téléphone) */
[data-testid="stMetricValue"] {
    font-size: clamp(1.3rem, 2.6vw, 2.25rem);
}
[data-testid="stMetricValue"] > div, [data-testid="stMetricDelta"] > div {
    white-space: normal; overflow: visible;
}
section[data-testid="stSidebar"] .stButton button {
    min-height: 2rem; padding-top: 0.15rem; padding-bottom: 0.15rem;
}
</style>
""", unsafe_allow_html=True)

VERT, ROUGE, BLEU, GRIS = "#1a9850", "#d73027", "#2c7fb8", "#bdbdbd"


def mad(x):
    """Formate un montant en dirhams : 1234567 -> '1 234 567 MAD'."""
    return f"{x:,.0f}".replace(",", " ") + " MAD"


# Étiquettes d'axe à la française : 4 000 000 au lieu de 4,000,000
AXE_FR = "replace(format(datum.value, ',.0f'), /,/g, ' ')"
MOIS_FR = ("['janv.','févr.','mars','avr.','mai','juin','juil.','août',"
           "'sept.','oct.','nov.','déc.'][month(datum.value)]")


def millions(x):
    """Formate en millions : 2620000 -> '2,62 M MAD'."""
    return f"{x / 1e6:,.2f}".replace(".", ",") + " M MAD"


# ------------------------------------------------------------
# 2) Chargement des données (mis en cache : lu une seule fois)
# ------------------------------------------------------------
@st.cache_data
def charger_donnees():
    comptes = pd.read_csv("data/comptes.csv", dtype=str)
    centres = pd.read_csv("data/centres.csv", dtype=str)
    budget = pd.read_csv("data/budget.csv", dtype={"code_compte": str})
    reel = pd.read_csv("data/reel.csv", dtype={"code_compte": str})

    # On met budget et réalisé côte à côte dans une seule table
    cles = ["mois", "code_centre", "code_compte"]
    df = budget.rename(columns={"montant": "budget"}).merge(
        reel.rename(columns={"montant": "reel"}), on=cles)
    df = df.merge(comptes, on="code_compte").merge(centres, on="code_centre")
    # Libellés courts des comptes, plus lisibles (surtout sur téléphone)
    COURTS = {"7121": "Ventes de produits", "7124": "Ventes de services",
              "6121": "Matières premières", "6125": "Eau et électricité",
              "6131": "Locations", "6133": "Entretien et réparations",
              "6142": "Transports", "6144": "Publicité",
              "6145": "Poste et télécoms", "6171": "Salaires",
              "6174": "Charges sociales", "6193": "Amortissements"}
    df["libelle_court"] = df["code_compte"].map(COURTS).fillna(df["libelle_compte"])
    df["mois"] = pd.to_datetime(df["mois"])
    df["annee"] = df["mois"].dt.year

    # Impact sur le résultat : un produit en plus est favorable (+),
    # une charge en plus est défavorable (-)
    signe = df["type"].map({"Produit": 1, "Charge": -1})
    df["impact"] = (df["reel"] - df["budget"]) * signe
    return df


df = charger_donnees()

# ------------------------------------------------------------
# 3) Titre, puis filtres dans un cadre repliable juste en dessous
# ------------------------------------------------------------
st.title("📊 Atlas Industrie : budget contre réalisé")

# st.expander = un cadre qu'on déplie / replie d'un clic (menu accordéon)
zone = st.expander("🔎 Filtres : année, centres de coût, mois", expanded=False)
annees = sorted(df["annee"].unique(), reverse=True)
annee = zone.selectbox("Année", annees)

liste_centres = sorted(df["libelle_centre"].unique())
mois_noms = ["janv.", "févr.", "mars", "avr.", "mai", "juin",
             "juil.", "août", "sept.", "oct.", "nov.", "déc."]

# Au premier lancement, tous les boutons sont allumés.
# st.session_state = la "mémoire" de l'application entre deux clics.
if "centres" not in st.session_state:
    st.session_state["centres"] = liste_centres
if "mois" not in st.session_state:
    st.session_state["mois"] = mois_noms


def tout_choisir(cle, valeurs):
    """Appelée par les boutons Tout / Aucun : remplit ou vide la sélection."""
    st.session_state[cle] = valeurs


def boutons_tout_aucun(cle, valeurs):
    """Affiche les deux petits boutons sous un groupe de filtres."""
    gauche, droite, _ = zone.columns([1, 1, 2])
    gauche.button("✓ Tout", key=f"tout_{cle}", on_click=tout_choisir,
                  args=(cle, valeurs), width="stretch")
    droite.button("✕ Aucun", key=f"aucun_{cle}", on_click=tout_choisir,
                  args=(cle, []), width="stretch")


# Boutons : un clic allume ou éteint un centre de coût
centres_choisis = zone.pills("Centres de coût", liste_centres,
                                   selection_mode="multi", key="centres")
boutons_tout_aucun("centres", liste_centres)

# Boutons des mois : un clic allume ou éteint un mois
mois_choisis = zone.pills("Mois", mois_noms,
                                selection_mode="multi", key="mois")
boutons_tout_aucun("mois", mois_noms)
# On garde l'ordre du calendrier et on transforme en numéros (janv. = 1)
mois_choisis = [m for m in mois_noms if m in mois_choisis]
numeros_mois = [mois_noms.index(m) + 1 for m in mois_choisis]

zone.caption("Données fictives générées pour la démonstration.")

# Comme dans Power BI : aucun bouton allumé = on affiche tout.
# Ainsi la page garde la même taille et ne remonte pas en haut.
if not centres_choisis:
    centres_choisis = liste_centres
if not mois_choisis:
    mois_choisis = mois_noms
    numeros_mois = list(range(1, 13))

filtre = (
    (df["annee"] == annee)
    & (df["libelle_centre"].isin(centres_choisis))
    & (df["mois"].dt.month.isin(numeros_mois))
)
d = df[filtre]

if d.empty:
    st.warning("Aucune donnée pour ces filtres. Allumez au moins un centre et un mois.")
    st.stop()

# ------------------------------------------------------------
# 4) Rappel des filtres et indicateurs clés (KPI)
# ------------------------------------------------------------
periode = "année entière" if len(mois_choisis) == 12 else ", ".join(mois_choisis)

# Petit rappel des filtres, affiché sous le titre de chaque graphique
# (utile sur téléphone et pour les captures d'écran d'un seul graphique)
if numeros_mois == list(range(numeros_mois[0], numeros_mois[-1] + 1)) and len(numeros_mois) > 1:
    periode_courte = f"{mois_choisis[0]} à {mois_choisis[-1]}"   # mois qui se suivent
else:
    periode_courte = ", ".join(mois_choisis)
centres_courts = (f"{len(liste_centres)} centres" if len(centres_choisis) == len(liste_centres)
                  else ", ".join(centres_choisis))


def badges(*textes):
    """Petits rectangles colorés (HTML) pour rendre les filtres bien visibles."""
    style = ("display:inline-block; background:#e7f1fb; color:#1f4e79; "
             "border:1px solid #9cc3e6; border-radius:6px; padding:2px 10px; "
             "margin:0 6px 6px 0; font-size:0.85rem;")
    return "".join(f'<span style="{style}">{t}</span>' for t in textes)


RAPPEL = badges(f"📅 {annee}", f"🗓️ {periode_courte}", f"🏭 {centres_courts}")
# Deux lignes séparées, en rectangles bien visibles : la période, puis les centres
st.markdown(badges(f"<b>Période :</b> {periode} {annee}"), unsafe_allow_html=True)
st.markdown(badges(f"<b>Centres :</b> {', '.join(centres_choisis)}"), unsafe_allow_html=True)
# Guide pour les visiteurs (le zoom à deux doigts est bloqué sur téléphone)
st.caption("💡 Astuce : touchez ou survolez un graphique, puis l'icône ⛶ "
           "en haut à droite pour l'afficher en plein écran.")


def total(type_, colonne):
    return d.loc[d["type"] == type_, colonne].sum()


ca_b, ca_r = total("Produit", "budget"), total("Produit", "reel")
ch_b, ch_r = total("Charge", "budget"), total("Charge", "reel")
res_b, res_r = ca_b - ch_b, ca_r - ch_r


def pct(reel, budget):
    return f"{(reel - budget) / budget:+.1%}".replace(".", ",") if budget else "-"


k1, k2, k3, k4 = st.columns(4)
k1.metric("CA réalisé", millions(ca_r),
          f"{pct(ca_r, ca_b)} vs budget")
k2.metric("Charges réalisées", millions(ch_r),
          f"{pct(ch_r, ch_b)} vs budget", delta_color="inverse")
k3.metric("Résultat réalisé", millions(res_r),
          f"{pct(res_r, res_b)} vs budget")
marge_r = res_r / ca_r if ca_r else 0
marge_b = res_b / ca_b if ca_b else 0
k4.metric("Taux de marge", f"{marge_r:.1%}".replace(".", ","),
          f"{(marge_r - marge_b) * 100:+.1f} pts vs budget".replace(".", ","),
          help=f"Taux de marge budgété : {marge_b:.1%}".replace(".", ","))

st.divider()

# ------------------------------------------------------------
# 5) Pont du résultat : du résultat budgété au résultat réalisé
# ------------------------------------------------------------
st.subheader("D'où vient l'écart de résultat ?")
st.markdown(RAPPEL, unsafe_allow_html=True)
st.caption("Chaque barre montre ce qu'une catégorie a ajouté (vert) "
           "ou retiré (rouge) au résultat prévu.")

# Ordre du compte de produits et charges (CPC), toujours le même
ORDRE_CPC = ["Chiffre d'affaires", "Achats consommés", "Charges externes",
             "Charges de personnel", "Amortissements"]
par_cat = d.groupby("categorie")["impact"].sum()
# On garde l'ordre du CPC, mais seulement les catégories présentes dans le filtre
# (ex. : le centre Commercial n'a pas d'amortissements → pas de barre « +0 k »)
par_cat = par_cat.reindex([c for c in ORDRE_CPC if c in par_cat.index])

etapes = [("Résultat budgété", 0, res_b, "total")]
cumul = res_b
for cat, val in par_cat.items():
    etapes.append((cat, cumul, cumul + val, "hausse" if val >= 0 else "baisse"))
    cumul += val
etapes.append(("Résultat réalisé", 0, res_r, "total"))

pont = pd.DataFrame(etapes, columns=["etape", "debut", "fin", "sens"])
# Noms courts sous les barres : lisibles même sur un téléphone
NOMS_COURTS = {"Résultat budgété": "Budget", "Chiffre d'affaires": "CA",
               "Achats consommés": "Achats", "Charges externes": "Ch. externes",
               "Charges de personnel": "Personnel", "Amortissements": "Amort.",
               "Résultat réalisé": "Réalisé"}
pont["nom"] = pont["etape"].map(NOMS_COURTS)
pont["ordre"] = range(len(pont))
pont["montant"] = (pont["fin"] - pont["debut"]).apply(mad)

# On "zoome" l'axe vertical pour bien voir les petites barres d'écart
valeurs = pd.concat([pont.loc[pont["sens"] != "total", "debut"], pont["fin"]])
mini, maxi = valeurs.min(), valeurs.max()
marge = (maxi - mini) * 0.15 or abs(maxi) * 0.1 or 1
bas, haut = mini - marge, maxi + marge  # marges en haut et en bas, même si le résultat est négatif

# Les barres « Budget » et « Réalisé » partent du bas du graphique (et non de 0) :
# ainsi aucune barre ne sort du cadre, même quand le résultat est négatif
pont.loc[pont["sens"] == "total", "debut"] = bas

graph_pont = alt.Chart(pont).mark_bar().encode(
    x=alt.X("nom:N", sort=alt.SortField("ordre"), title=None,
            # Étiquettes inclinées : elles ne se chevauchent plus sur téléphone
            axis=alt.Axis(labelAngle=-35, labelAlign="right", labelOverlap=False)),
    y=alt.Y("debut:Q", title="MAD", scale=alt.Scale(domain=[bas, haut], nice=False),
            # minExtent : place réservée aux nombres de l'axe (ex. −14 000 000)
            axis=alt.Axis(labelExpr=AXE_FR, minExtent=90, labelLimit=120)),
    y2="fin:Q",
    color=alt.Color("sens:N", legend=None,
                    scale=alt.Scale(domain=["total", "hausse", "baisse"],
                                    range=[BLEU, VERT, ROUGE])),
    tooltip=[alt.Tooltip("etape:N", title="Étape"),
             alt.Tooltip("montant:N", title="Montant")],
)

# Le montant écrit au-dessus de chaque barre (en milliers de MAD)
pont["haut_barre"] = pont[["debut", "fin"]].max(axis=1)
pont["etiquette"] = [
    f"{f / 1000:,.0f} k".replace(",", " ") if s == "total"   # total : sa valeur
    else f"{(f - d) / 1000:+,.0f} k".replace(",", " ")       # écart : fin - début
    for d, f, s in zip(pont["debut"], pont["fin"], pont["sens"])
]
textes = alt.Chart(pont).mark_text(dy=-10, fontWeight="bold", fontSize=11).encode(
    x=alt.X("nom:N", sort=alt.SortField("ordre")),
    y="haut_barre:Q",
    text="etiquette:N",
)
st.altair_chart((graph_pont + textes).properties(height=380), width="stretch")

# ------------------------------------------------------------
# 6) Évolution mensuelle du résultat
# ------------------------------------------------------------
st.subheader("Résultat mensuel : budget contre réalisé")
st.markdown(RAPPEL, unsafe_allow_html=True)

d_mois = d.assign(
    b=d["budget"] * d["type"].map({"Produit": 1, "Charge": -1}),
    r=d["reel"] * d["type"].map({"Produit": 1, "Charge": -1}),
).groupby("mois")[["b", "r"]].sum().reset_index()
d_mois = d_mois.rename(columns={"b": "Budget", "r": "Réalisé"})
long = d_mois.melt("mois", var_name="serie", value_name="resultat")
long["montant_txt"] = long["resultat"].apply(mad)  # texte de l'info-bulle
long["mois_txt"] = long["mois"].apply(lambda m: f"{mois_noms[m.month - 1]} {m.year}")
long["mois_nom"] = long["mois"].dt.month.map(lambda m: mois_noms[m - 1])

graph_mois = alt.Chart(long).mark_line(point=True, strokeWidth=3).encode(
    # Les 12 mois toujours affichés, inclinés pour tenir sur un téléphone
    x=alt.X("mois_nom:N", title=None, sort=mois_noms,
            axis=alt.Axis(labelAngle=-45, labelAlign="right", labelOverlap=False)),
    y=alt.Y("resultat:Q", title="Résultat (MAD)", axis=alt.Axis(labelExpr=AXE_FR)),
    color=alt.Color("serie:N", title=None,
                    scale=alt.Scale(domain=["Budget", "Réalisé"],
                                    range=[GRIS, BLEU])),
    strokeDash=alt.condition(alt.datum.serie == "Budget",
                             alt.value([6, 4]), alt.value([0])),
    tooltip=[alt.Tooltip("mois_txt:N", title="Mois"),
             alt.Tooltip("serie:N", title="Série"),
             alt.Tooltip("montant_txt:N", title="Résultat")],
).properties(height=340)
st.altair_chart(graph_mois, width="stretch")

# ------------------------------------------------------------
# 7) Tableau détaillé par compte
# ------------------------------------------------------------
st.subheader("Détail par compte")
st.markdown(RAPPEL, unsafe_allow_html=True)
st.caption("Trié de l'écart le plus défavorable au plus favorable. "
           "Un écart est jugé significatif au-delà de 1 % du budget ou de 50 000 MAD.")

detail = (d.groupby(["code_compte", "libelle_court", "type"])
          [["budget", "reel", "impact"]].sum().reset_index()
          .sort_values("impact"))
detail["ecart_pct"] = (detail["reel"] - detail["budget"]) / detail["budget"]

# Seuils de signification : un écart est analysé s'il dépasse
# 1 % du budget OU 50 000 MAD (un petit % sur un gros compte compte aussi)
SEUIL_PCT = 0.01
SEUIL_MAD = 50_000


def statut(impact, ecart_pct):
    if abs(ecart_pct) < SEUIL_PCT and abs(impact) < SEUIL_MAD:
        return "⚪ Non significatif"
    return "🟢 Favorable" if impact >= 0 else "🔴 Défavorable"


def format_pct(x):
    texte = f"{x:+.1%}".replace(".", ",")
    return "0,0%" if texte in ("+0,0%", "-0,0%") else texte


# Colonnes les plus importantes à gauche : sur téléphone, on les voit sans défiler
tableau = pd.DataFrame({
    "Compte": detail["code_compte"] + " - " + detail["libelle_court"],
    "Statut": [statut(i, p) for i, p in zip(detail["impact"], detail["ecart_pct"])],
    "Impact sur le résultat": detail["impact"].apply(mad),
    "Écart %": detail["ecart_pct"].map(format_pct),
    "Budget": detail["budget"].apply(mad),
    "Réalisé": detail["reel"].apply(mad),
    "Type": detail["type"],
})
# Hauteur calculée pour afficher toutes les lignes, sans barre de défilement
st.dataframe(tableau, hide_index=True, width="stretch",
             height=(len(tableau) + 1) * 35 + 3,
             # Colonne "Compte" moins large : le statut reste visible sur téléphone
             column_config={"Compte": st.column_config.TextColumn(width="medium")})

# ------------------------------------------------------------
# 8) Zoom sur un compte
# ------------------------------------------------------------
st.subheader("Zoom sur un compte")
st.markdown(RAPPEL, unsafe_allow_html=True)
choix = st.selectbox("Choisissez un compte", tableau["Compte"])
code = choix.split(" - ")[0]

z = (d[d["code_compte"] == code].groupby("mois")[["budget", "reel"]]
     .sum().reset_index().rename(columns={"budget": "Budget", "reel": "Réalisé"}))
z_long = z.melt("mois", var_name="serie", value_name="montant")
z_long["mois_nom"] = z_long["mois"].dt.month.map(lambda m: mois_noms[m - 1])
z_long["montant_txt"] = z_long["montant"].apply(mad)

graph_zoom = alt.Chart(z_long).mark_bar().encode(
    x=alt.X("mois_nom:N", title=None, sort=mois_noms,
            axis=alt.Axis(labelAngle=-45, labelAlign="right", labelOverlap=False)),
    xOffset="serie:N",
    y=alt.Y("montant:Q", title="MAD", axis=alt.Axis(labelExpr=AXE_FR)),
    color=alt.Color("serie:N", title=None,
                    scale=alt.Scale(domain=["Budget", "Réalisé"],
                                    range=[GRIS, BLEU])),
    tooltip=[alt.Tooltip("serie:N", title="Série"),
             alt.Tooltip("mois_nom:N", title="Mois"),
             alt.Tooltip("montant_txt:N", title="Montant")],
).properties(height=300)
st.altair_chart(graph_zoom, width="stretch")

st.caption("Projet 4 · Hamza BENJJI · Données fictives")
