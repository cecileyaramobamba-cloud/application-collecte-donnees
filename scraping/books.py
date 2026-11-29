# Importer les bibliothèques
import pandas as pd
from requests import get
from bs4 import BeautifulSoup as bs

# Créer un DataFrame vide pour stocker les données de toutes les pages
df = pd.DataFrame()

# Parcourir les 50 pages du catalogue
for index_page in range(1, 51):

    print("Scraping de la page", index_page)

    # Construire l'URL de chaque page
    url = f'https://books.toscrape.com/catalogue/page-{index_page}.html'

    # Récupérer le contenu HTML de la page
    page_source = get(url)

    # Analyser le contenu HTML avec BeautifulSoup
    soup_page = bs(page_source.content, 'html.parser')

    # Récupérer les conteneurs correspondant aux livres de la page
    containers = soup_page.find_all(
        'li', 'col-xs-6 col-sm-4 col-md-3 col-lg-3'
    )

    # CONDITION D'ARRÊT : page inexistante ou sans livre
    if page_source.status_code != 200 or len(containers) == 0:
        print("Plus de page disponible, arrêt à la page", index_page)
        break

    # Nombre de produits sur la page
    nombre_produits = len(containers)

    # Créer une liste vide pour stocker les informations des livres
    data = []

    # Parcourir tous les livres de la page
    for container in containers:

        # Récupérer le lien vers la page détaillée du livre
        url_container = 'https://books.toscrape.com/catalogue/' + container.find('a')['href']

        # Récupérer le contenu HTML de la page détaillée
        container_src = get(url_container)

        # Analyser le contenu HTML de la page du livre
        soup_container = bs(container_src.content, 'html.parser')

        try:
            # Récupérer le titre du livre
            title = soup_container.find('h1').text.strip()

            # Récupérer le prix du livre
            price = soup_container.find('p', 'price_color').text.strip('£')

            # Récupérer les informations de disponibilité
            gen_info = soup_container.find(
                'p', 'instock availability'
            ).text.strip().split()

            # Extraire le statut de disponibilité
            instock = ' '.join(gen_info[:2])

            # Extraire le nombre de produits disponibles
            number_product = gen_info[2].strip('(')

            # Récupérer la note du livre
            note = soup_container.find(
                'p', class_='star-rating'
            )['class'][1]

            # Récupérer le bloc contenant la description
            bloc_description = soup_container.find(
                'div', id='product_description'
            )

            # Extraire la description du livre
            if bloc_description:
                description = bloc_description.find_next_sibling('p').text.strip()
            else:
                description = ''

            # Récupérer la catégorie du livre
            categorie = soup_container.select(
                'ul.breadcrumb li a'
            )[2].text.strip()

            # Récupérer le tableau des caractéristiques du livre
            table = soup_container.find(
                'table', class_='table table-striped'
            )

            # Créer un dictionnaire pour stocker les caractéristiques
            infos = {}

            # Parcourir les lignes du tableau
            for ligne in table.find_all('tr'):
                cle = ligne.find('th').text.strip()
                valeur = ligne.find('td').text.strip()
                infos[cle] = valeur

            # Récupérer le nombre d'avis
            nombre_reviews = infos.get('Number of reviews')

            # Récupérer la taxe
            taxe = infos.get('Tax')

            # Récupérer le lien de l'image du livre
            image = soup_container.select_one('img')['src']

            # Regrouper les informations dans un dictionnaire
            dic = {
                'title': title,
                'price': price,
                'instock': instock,
                'number_product': number_product,
                'nombre_produits_page': nombre_produits,
                'note': note,
                'nombre_reviews': nombre_reviews,
                'description': description,
                'categorie': categorie,
                'taxe': taxe,
                'image': image
            }

            # Ajouter les informations du livre à la liste
            data.append(dic)

        except:
            # Ignorer les livres dont les informations n'ont pas pu être récupérées
            pass

    # Transformer les données de la page en DataFrame
    DF = pd.DataFrame(data)

    # Ajouter les données de la page au DataFrame général
    df = pd.concat([df, DF], axis=0).reset_index(drop=True)

# Afficher les premières lignes
print("\nAperçu des données :")
print(df.head())

# Afficher les dimensions
print("\nDimensions :", df.shape)

# Enregistrer les données brutes
df.to_csv(
    'data/brutes/books_brutes.csv',
    index=False,
    encoding='utf-8-sig'
)

print("\nNombre total de livres récupérés :", len(df))
print("Scraping terminé !")