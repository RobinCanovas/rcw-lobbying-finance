import pyarrow.parquet as pq

# Ouvrir le fichier Parquet
fichier = pq.ParquetFile("sirene.parquet")

# Afficher le nombre de lignes
print("Nombre de lignes :", fichier.metadata.num_rows)

# Afficher les colonnes disponibles
print("\nColonnes :")
for colonne in fichier.schema_arrow.names:
    print("-", colonne)
