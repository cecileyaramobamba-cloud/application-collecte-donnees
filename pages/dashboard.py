from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
GRIS = "#94a3b8"

css = ROOT / "styles" / "style.css"
if css.exists():
    st.markdown(f"<style>{css.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

st.markdown(
    '<div class="entete"><h1>Dashboard des données nettoyées</h1>'
    '<p>Visualisation des données nettoyées</p></div>',
    unsafe_allow_html=True,
)

CONFIG = {
    "books": dict(
        fichier="books_nettoyees.csv",
        num=["price", "number_product", "nombre_reviews", "taxe"],
        cat=["categorie", "note", "instock"],
        cible="price",
    ),
    "dakar_auto": dict(
        fichier="dakar_auto_nettoyees.csv",
        num=["annee", "prix", "kilometrage"],
        cat=["etat"],
        cible="prix",
    ),
    "gaaraas": dict(
        fichier="gaaraas_nettoyees.csv",
        num=["annee", "prix", "kilometrage"],
        cat=["marque", "boite_vitesse", "region"],
        cible="prix",
    ),
}
NOTES = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


def to_num(s):
    s = s.astype(str).str.replace(r"[^\d.,]", "", regex=True).str.replace(",", ".")
    return pd.to_numeric(s, errors="coerce")


def barres_triees(serie, etiquette, fmt=",.0f"):
    """Barres triées du plus grand (à gauche) au plus petit (à droite), valeur au-dessus."""
    d = serie.sort_values(ascending=False).reset_index()
    d.columns = ["categorie", "valeur"]
    d["categorie"] = d["categorie"].astype(str)
    ordre = d["categorie"].tolist()  # ordre imposé

    base = alt.Chart(d).encode(
        x=alt.X("categorie:N", sort=ordre, title=None, axis=alt.Axis(labelAngle=-45))
    )
    barres = base.mark_bar(color=GRIS).encode(
        y=alt.Y("valeur:Q", title=etiquette),
        tooltip=["categorie", alt.Tooltip("valeur:Q", format=fmt)],
    )
    texte = base.mark_text(dy=-8, color="#f1f5f9").encode(
        y="valeur:Q", text=alt.Text("valeur:Q", format=fmt)
    )
    st.altair_chart(barres + texte, use_container_width=True)


source = st.selectbox("Source de données", list(CONFIG))
origine = st.radio(
    "Données",
    ["Complètes (data/nettoyees)", "Dernier scraping lancé depuis l'app"],
    horizontal=True,
)
dossier = "nettoyees" if origine.startswith("Complètes") else "scrape_app/nettoyees"
cfg = CONFIG[source]
chemin = ROOT / "data" / dossier / cfg["fichier"]
if not chemin.exists():
    st.warning("Fichier introuvable pour cette sélection.")
    st.stop()

df = pd.read_csv(chemin)
for col in cfg["num"]:
    if col in df:
        df[col] = to_num(df[col])
if source == "books" and "note" in df:
    df["note"] = df["note"].map(NOTES)

num = [c for c in cfg["num"] if c in df]
cat = [c for c in cfg["cat"] if c in df]
cible = cfg["cible"]

# ---- Dimensions ----
nb_l, nb_c = df.shape
st.subheader("Dimensions du jeu de données")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Lignes", nb_l)
m2.metric("Colonnes", nb_c)
m3.metric(f"{cible} moyen", f"{df[cible].mean():,.0f}".replace(",", " "))
m4.metric("Valeurs manquantes", int(df.isna().sum().sum()))
st.write(f"Dimensions : **{nb_l} lignes × {nb_c} colonnes**")
st.dataframe(
    pd.DataFrame(
        {
            "colonne": df.columns,
            "type": df.dtypes.astype(str).values,
            "valeurs manquantes": df.isna().sum().values,
        }
    )
)

st.subheader("Aperçu")
st.dataframe(df.head(20))

st.subheader("Distribution d'une variable numérique")
var = st.selectbox("Variable", num)
counts, edges = np.histogram(df[var].dropna(), bins=15)
st.bar_chart(pd.Series(counts, index=edges[:-1].round(1), name="effectif"))

if cat:
    st.subheader("Variables catégorielles")
    col = st.selectbox("Variable catégorielle", cat)
    g1, g2 = st.columns(2)
    with g1:
        st.write("Top 10 des effectifs")
        barres_triees(df[col].value_counts().head(10), "Effectif")
    with g2:
        st.write(f"{cible} moyen par {col}")
        barres_triees(df.groupby(col)[cible].mean().dropna().sort_values(ascending=False).head(10), f"{cible} moyen")

if len(num) >= 2:
    st.subheader("Relation entre deux variables")
    x, y = st.columns(2)
    vx = x.selectbox("Axe X", num, index=0)
    vy = y.selectbox("Axe Y", num, index=1)
    st.scatter_chart(df, x=vx, y=vy)