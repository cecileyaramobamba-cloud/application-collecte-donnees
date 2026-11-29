# Importer les bibliothèques
import pandas as pd
from requests import get
from bs4 import BeautifulSoup as bs

# Créer un DataFrame vide pour stocker les données de toutes les pages
df = pd.DataFrame()

# Parcourir les 13 pages des annonces
for index_page in range(1, 14):

    print("Scraping de la page", index_page)

    # Construire l'URL de chaque page
    url = f'https://www.gaaraas.com/fr/users/dakar-auto?page={index_page}'

    # Récupérer le contenu HTML de la page
    page_source = get(url)

    # Analyser le contenu HTML avec BeautifulSoup
    soup_page = bs(page_source.content, 'html.parser')

    # Récupérer les conteneurs correspondant aux annonces
    containers = soup_page.find_all('a', class_='common-ad-card')

    # CONDITION D'ARRÊT : page inexistante ou sans annonce
    if page_source.status_code != 200 or len(containers) == 0:
        print("Plus de page disponible, arrêt à la page", index_page)
        break

    # Créer une liste vide pour stocker les informations des véhicules
    data = []

    # Parcourir toutes les annonces de la page
    for container in containers:

        # Récupérer le lien vers la page détaillée de l'annonce
        url_container = 'https://www.gaaraas.com' + container['href']

        # Récupérer le contenu HTML de la page détaillée
        container_src = get(url_container)

        # Analyser le contenu HTML de la page du véhicule
        soup_container = bs(container_src.content, 'html.parser')

        try:
            # Récupérer la marque et le modèle du véhicule
            titre = soup_container.find('h2').text.strip()
            marque, modele = titre.split(' ', 1)

            # Récupérer l'année du véhicule
            annee = soup_container.find(
                'span', title='Année'
            ).find_next_sibling('span').text.strip()

            # Récupérer le prix du véhicule
            prix = soup_container.find(
                'span', class_='price-wrap'
            ).text.strip()

            # Récupérer le kilométrage du véhicule
            kilometrage = soup_container.find(
                'span', title='Kilométrage'
            ).find_next_sibling('span').text.strip()

            # Récupérer le type de boîte de vitesses
            boite = soup_container.find(
                'span', title='Boîte de vitesses'
            ).find_next_sibling('span').text.strip()

            # Récupérer la région de vente
            region = soup_container.find(
                'div', class_='ad-title'
            ).find('span').text.strip()

            # Regrouper les informations dans un dictionnaire
            dic = {
                'marque': marque,
                'modele': modele,
                'annee': annee,
                'prix': prix,
                'kilometrage': kilometrage,
                'boite_vitesse': boite,
                'region': region
            }

            # Ajouter les informations du véhicule à la liste
            data.append(dic)

        except:
            pass

    # Transformer les données de la page en DataFrame
    DF = pd.DataFrame(data)

    # Ajouter les données de la page au DataFrame général
    df = pd.concat([df, DF], axis=0).reset_index(drop=True)

# Afficher les premières lignes des données brutes
print("\nAperçu des données brutes :")
print(df.head())

# Afficher les dimensions des données brutes
print("\nDimensions des données brutes :", df.shape)

# Enregistrer les données brutes
df.to_csv(
    'data/brutes/gaaraas_brutes.csv',
    index=False,
    encoding='utf-8-sig'
)

print("\nScraping terminé !")

# ==========================================
# NETTOYAGE DES DONNÉES
# ==========================================

# Charger les données brutes
df = pd.read_csv('data/brutes/gaaraas_brutes.csv')

# Afficher les informations sur les données
print("\nInformations sur les données :")
print(df.info())

# Vérifier les valeurs manquantes
print("\nValeurs manquantes :")
print(df.isnull().sum())

# Vérifier les doublons
print("\nNombre de doublons :", df.duplicated().sum())

# Nettoyer les espaces dans les colonnes textuelles
for colonne in df.select_dtypes(include='object').columns:
    df[colonne] = df[colonne].str.strip()

# Remplacer les valeurs manquantes des colonnes qualitatives par le mode
for colonne in df.select_dtypes(include='object').columns:
    if df[colonne].isnull().sum() > 0:
        if not df[colonne].mode().empty:
            df[colonne] = df[colonne].fillna(df[colonne].mode()[0])

# Remplacer les valeurs manquantes des colonnes quantitatives par la médiane
for colonne in df.select_dtypes(include='number').columns:
    if df[colonne].isnull().sum() > 0:
        df[colonne] = df[colonne].fillna(df[colonne].median())

# Supprimer les doublons
df = df.drop_duplicates()

# Vérifier les valeurs manquantes après nettoyage
print("\nValeurs manquantes après nettoyage :")
print(df.isnull().sum())

# Vérifier les doublons après nettoyage
print("\nNombre de doublons après nettoyage :", df.duplicated().sum())

# Afficher les dimensions finales
print("\nDimensions après nettoyage :", df.shape)

# Enregistrer les données nettoyées
df.to_csv(
    'data/nettoyees/gaaraas_nettoyees.csv',
    index=False,
    encoding='utf-8-sig'
)

print("\nNettoyage de Gaaraas terminé !")