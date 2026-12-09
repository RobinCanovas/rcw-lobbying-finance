
import pandas as pd
import pyarrow.parquet as pq
import ijson
import os
from pathlib import Path

# Les données sont dans data/ (ce script est dans conversion/).
DATA = Path(__file__).resolve().parent.parent / "data"

# ÉTAPE A : récupérer les SIREN financiers dans HATVP

sirens_finance = set()

with open(DATA / "agora_repertoire_opendata.json", "rb") as fichier:
    for org in ijson.items(fichier, "publications.item"):

        secteurs = (org.get("activites") or {}).get(
            "listSecteursActivites", []
        )

        est_finance = any(
            s.get("code") == "FINANCE" for s in secteurs
        )

        if est_finance and org.get("typeIdentifiantNational") == "SIREN":
            sirens_finance.add(str(org["identifiantNational"]))

print("SIREN financiers trouvés dans HATVP :", len(sirens_finance))


# ÉTAPE B : récupérer leurs informations dans Sirene

colonnes = [
    "siren",
    "denominationUniteLegale",
    "activitePrincipaleUniteLegale",
    "nomenclatureActivitePrincipaleUniteLegale",
    "etatAdministratifUniteLegale"
]

parquet = pq.ParquetFile(DATA / "sirene.parquet")

nombre = 0

with open(DATA / "sirene_finance.csv", "w", encoding="utf-8-sig", newline="") as sortie:

    sortie.write(";".join(colonnes) + "\n")

    for bloc in parquet.iter_batches(
        batch_size=100000,
        columns=colonnes
    ):
        df = bloc.to_pandas()

        df["siren"] = df["siren"].astype("string").str.strip()

        selection = df[df["siren"].isin(sirens_finance)]

        selection.to_csv(
            sortie,
            sep=";",
            index=False,
            header=False
        )

        nombre += len(selection)

print("Lignes retrouvées dans Sirene :", nombre)
print("CSV créé :", os.path.abspath(DATA / "sirene_finance.csv"))
print("Le fichier existe :", os.path.exists(DATA / "sirene_finance.csv"))
