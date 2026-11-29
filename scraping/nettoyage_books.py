# Importer pandas
import pandas as pd

# Charger les données brutes
df = pd.read_csv('data/brutes/books_brutes.csv')

# Afficher les dimensions
print("Dimensions des données :", df.shape)

# Afficher les premières lignes
print(df.head())

# Afficher les informations générales
print(df.info())

# Vérifier les valeurs manquantes
print("\nValeurs manquantes :")
print(df.isnull().sum())

# Vérifier les doublons
print("\nNombre de doublons :", df.duplicated().sum())

# Traiter les valeurs manquantes

# Remplacer les valeurs manquantes de description par le mode
df['description'] = df['description'].fillna(
    df['description'].mode()[0]
)

# Vérifier les valeurs manquantes après traitement
print("\nValeurs manquantes après traitement :")
print(df.isnull().sum())

# Enregistrer les données nettoyées
df.to_csv(
    'data/nettoyees/books_nettoyees.csv',
    index=False,
    encoding='utf-8-sig'
)

print("\nDonnées nettoyées et enregistrées avec succès !")