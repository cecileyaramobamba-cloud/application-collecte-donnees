import os, re, sys, subprocess, tempfile
import streamlit as st
import pandas as pd
from pathlib import Path
from database.creation_database import charger_csv, lire_table, tables_existantes

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
SORTIE = "data/scrape_app"   # les scrapings de l'app n'écrasent pas data/nettoyees

st.set_page_config(page_title="Application de données", layout="wide")
css = ROOT / "styles" / "style.css"
if css.exists():
    st.markdown(f"<style>{css.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)

def script_nettoyage_books():
    trouves = list((ROOT / "scraping").glob("nettoyage_boo*.py"))
    return trouves[0].name if trouves else None

# source -> (scripts, nb max de pages, fichier nettoyé produit)
SOURCES = {
    "books": (["books.py", script_nettoyage_books()], 50, "books_nettoyees.csv"),
    "dakar_auto": (["dakar_auto.py"], 55, "dakar_auto_nettoyees.csv"),
    "gaaraas": (["gaaraas.py"], 13, "gaaraas_nettoyees.csv"),
}

def lancer_scripts(scripts, nb_pages, zone_log, barre):
    """Lance chaque script (copie temporaire) dans un vrai processus Python."""
    (ROOT / SORTIE / "brutes").mkdir(parents=True, exist_ok=True)
    (ROOT / SORTIE / "nettoyees").mkdir(parents=True, exist_ok=True)
    sortie = ""
    for nom in scripts:
        if nom is None:
            return False, "Script de nettoyage introuvable dans scraping/"
        code = (ROOT / "scraping" / nom).read_text(encoding="utf-8")
        code = re.sub(r"range\(1,\s*\d+\)", f"range(1, {nb_pages + 1})", code, count=1)
        code = code.replace("data/brutes/", f"{SORTIE}/brutes/")
        code = code.replace("data/nettoyees/", f"{SORTIE}/nettoyees/")
        with tempfile.TemporaryDirectory() as tmp:
            fichier = Path(tmp) / nom
            fichier.write_text(code, encoding="utf-8")
            p = subprocess.Popen(
                [sys.executable, "-u", str(fichier)], cwd=ROOT,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                text=True, encoding="utf-8", errors="replace",
                env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            )
            for ligne in p.stdout:
                sortie += ligne
                m = re.search(r"Scraping de la page (\d+)", ligne)
                if m:
                    barre.progress(min(int(m.group(1)) / nb_pages, 1.0), f"Page {m.group(1)}/{nb_pages}")
                zone_log.code(sortie[-3000:])
            p.wait()
            if p.returncode != 0:
                return False, sortie
    return True, sortie

st.sidebar.title("Menu")
option = st.sidebar.radio("Option", ["Scraping", "Données brutes Web Scraper", "Base de données", "Évaluation"])
st.sidebar.info("Le dashboard est dans la page **dashboard** (menu de navigation).")

st.markdown(
    '<div class="entete"><h1>Application de données</h1>'
    '<p>Collecte, stockage et visualisation de données issues du web</p></div>',
    unsafe_allow_html=True,
)

if option == "Scraping":
    source = st.selectbox("Source", list(SOURCES))
    scripts, max_pages, nettoye = SOURCES[source]
    nb_pages = st.sidebar.number_input("Nombre de pages", 1, max_pages, 2)
    st.caption("Chaque annonce ouvre aussi sa page détaillée : garde un petit nombre de pages. "
               "Vos données complètes dans data/nettoyees ne sont pas écrasées.")

    if st.button("Lancer le scraping"):
        barre = st.progress(0.0)
        zone_log = st.empty()
        ok, log = lancer_scripts(scripts, nb_pages, zone_log, barre)
        if not ok:
            st.error("Le script a échoué, voir le journal ci-dessus.")
        else:
            csv = ROOT / SORTIE / "nettoyees" / nettoye
            n = charger_csv(f"{source}_app", csv)
            st.success(f"Terminé : {n} lignes enregistrées dans la table « {source}_app »")
            df = pd.read_csv(csv)
            st.write(f"Dimensions : {df.shape[0]} lignes × {df.shape[1]} colonnes")
            st.dataframe(df)
            st.download_button("Télécharger le CSV nettoyé", csv.read_bytes(), nettoye, "text/csv")

elif option == "Données brutes Web Scraper":
    dossier = ROOT / "data" / "webscraper"
    dossier.mkdir(parents=True, exist_ok=True)
    fichiers = sorted(dossier.glob("*.csv"))
    if not fichiers:
        st.warning("Dépose tes exports Web Scraper (CSV) dans data/webscraper/")
    for f in fichiers:
        st.subheader(f.stem)
        st.dataframe(pd.read_csv(f).head(50))
        st.download_button(f"Télécharger {f.name}", f.read_bytes(), f.name, "text/csv")

elif option == "Base de données":
    tables = tables_existantes()
    if not tables:
        st.warning("Base vide : lance python database/creation_database.py")
    else:
        t = st.selectbox("Table", tables)
        df = lire_table(t)
        st.write(f"Dimensions : {df.shape[0]} lignes × {df.shape[1]} colonnes")
        st.dataframe(df)

else:
    st.subheader("Évaluer l'application")
    c1, c2 = st.columns(2)
    c1.link_button("Formulaire Kobo", "https://ee.kobotoolbox.org/x/FDeKQiJW")
    c2.link_button("Google Forms", "https://forms.gle/bBq2iPFfjBuiRkpE9")