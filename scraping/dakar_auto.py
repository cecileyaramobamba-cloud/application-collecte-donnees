# Importer les bibliothèques
import pandas as pd
from requests import get
from bs4 import BeautifulSoup as bs

# Créer un DataFrame vide pour stocker les données de toutes les pages
df = pd.DataFrame()

# Parcourir les 50 premières pages
for index_page in range(1, 56):

    print("Scraping de la page", index_page)

    # Construire l'URL de chaque page
    url = f'https://dakar-auto.com/senegal/motos-and-scooters-3?page={index_page}'

    # Récupérer le contenu HTML de la page
    page_source = get(url)

    # Analyser le contenu HTML avec BeautifulSoup
    soup_page = bs(page_source.content, 'html.parser')

    # Récupérer les conteneurs correspondant aux annonces
    containers = soup_page.find_all(
        'div',
        class_='listings-cards__list-item mb-md-3 mb-3'
    )

    # CONDITION D'ARRÊT : page inexistante ou sans annonce
    if page_source.status_code != 200 or len(containers) == 0:
        print("Plus de page disponible, arrêt à la page", index_page)
        break

    # Créer une liste vide pour stocker les informations des véhicules
    data = []

    # Parcourir toutes les annonces de la page
    for container in containers:

        try:
            # Récupérer le lien vers la page détaillée du véhicule
            lien = container.select_one(
                '.listing-card__aside__inner'
            )

            url_container = 'https://dakar-auto.com' + lien['href']

            # Récupérer le contenu HTML de la page détaillée
            container_src = get(url_container)

            # Analyser le contenu HTML de la page du véhicule
            soup_container = bs(container_src.content, 'html.parser')

            # Récupérer le titre du véhicule
            titre = container.select_one(
                '.listing-card__header__title a'
            ).get_text(strip=True)

            # Récupérer le prix du véhicule
            prix = container.select_one(
                '.listing-card__header__price'
            ).get_text(" ", strip=True)

            # Récupérer les attributs de la page détaillée
            attributs = soup_container.select(
                '.listing-item__attribute'
            )

            # Récupérer l'année
            annee = ''
            for attribut in attributs:
                texte = attribut.get_text(strip=True)
                if 'Année' in texte:
                    annee = texte.split(':')[-1].strip()
                    break

            # Récupérer l'état du véhicule
            etat = container.select_one(
                '.listing-card__header__category .badge'
            ).get_text(strip=True)

            # Récupérer le kilométrage
            kilometrage = ''
            for attribut in attributs:
                texte = attribut.get_text(strip=True)
                if 'km' in texte.lower():
                    kilometrage = texte
                    break

            # Récupérer l'image
            image = container.select_one(
                '.listing-card__aside__inner img'
            )['src']

            if image.startswith('/'):
                image = 'https://dakar-auto.com' + image

            # Regrouper les informations dans un dictionnaire
            dic = {
                'titre': titre,
                'annee': annee,
                'prix': prix,
                'etat': etat,
                'kilometrage': kilometrage,
                'image': image
            }

            # Ajouter les informations du véhicule à la liste
            data.append(dic)

        except Exception as e:
            print("Erreur pour cette annonce :", e)

    # Transformer les données de la page en DataFrame
    DF = pd.DataFrame(data)

    # Ajouter les données de la page au DataFrame général
    df = pd.concat([df, DF], axis=0).reset_index(drop=True)

# Afficher les premières lignes du DataFrame
print("\nAperçu des données :")
print(df.head())

# Afficher les dimensions
print("\nDimensions des données :", df.shape)

# Enregistrer les données brutes
df.to_csv(
    'data/brutes/dakar_auto_brutes.csv',
    index=False,
    encoding='utf-8-sig'
)

print("\nScraping terminé !")

# ==========================================
# NETTOYAGE DES DONNÉES
# ==========================================

# Charger les données brutes
df = pd.read_csv('data/brutes/dakar_auto_brutes.csv')

# Afficher les informations sur les données
print("\nInformations sur les données :")
print(df.info())

# Vérifier les valeurs manquantes
print("\nValeurs manquantes :")
print(df.isnull().sum())

# Vérifier les doublons
print("\nNombre de doublons :", df.duplicated().sum())

# Supprimer les espaces inutiles dans les colonnes textuelles
for colonne in df.select_dtypes(include='object').columns:
    df[colonne] = df[colonne].str.strip()

# Remplacer les valeurs manquantes qualitatives par le mode
for colonne in df.select_dtypes(include='object').columns:
    if df[colonne].isnull().sum() > 0:
        if not df[colonne].mode().empty:
            df[colonne] = df[colonne].fillna(df[colonne].mode()[0])

# Remplacer les valeurs manquantes quantitatives par la médiane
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
    'data/nettoyees/dakar_auto_nettoyees.csv',
    index=False,
    encoding='utf-8-sig'
)

print("\nNettoyage de Dakar Auto terminé !")