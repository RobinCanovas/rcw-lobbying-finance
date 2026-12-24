#!/usr/bin/env python3
"""Assemble le fichier .zip à déposer sur Moodle et vérifie qu'il respecte les consignes.

Consignes de l'enseignant (mail du 15/12/2026 et partie E du sujet) :
  - un seul fichier .zip de moins de 20 Mo, aucun autre format accepté ;
  - le zip contient data/, ontologie.ttl, conversion/, graphe-initial.ttl, graphe.ttl,
    requetes/, README.md et les slides de la fiche projet ;
  - si les données sont trop volumineuses : zip sans les données brutes, avec un fichier
    .txt qui donne les liens pour y accéder (lien ouvrable sans demander l'accès).

Utilisation, depuis la racine du dépôt (aucune dépendance en dehors de Python) :
    python outils/preparer_rendu.py                      # zip dans out/rcw-rendu.zip
    python outils/preparer_rendu.py --final              # avertissements = erreurs (pour le vrai rendu)
    python outils/preparer_rendu.py --donnees-brutes exclues --liens liens-donnees.txt

Le script ne modifie aucun fichier du dépôt : il écrit seulement le zip (dossier out/, ignoré par git).
"""

import argparse
import sys
import zipfile
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent

# « Moins de 20 Mo » : on compte en Mo décimaux (1 Mo = 1 000 000 octets), la lecture la plus stricte.
LIMITE_OCTETS = 20_000_000
ALERTE_OCTETS = 18_000_000

# Ce qui entre dans le zip : une liste explicite, pour ne jamais embarquer .git, .venv, out/ ou des fichiers temporaires.
FICHIERS_RACINE = [
    "README.md", "LICENSE", "requirements.txt",
    "ontologie.ttl", "graphe-initial.ttl", "graphe.ttl", "graphe-infere.ttl",
]
DOSSIERS = ["conversion", "requetes", "tests", "docs", "data", "outils"]

# Fichiers de data/ versionnés : tout le reste de data/ est une donnée brute d'origine.
DATA_VERSIONNEES = {"README.md", "sirene_finance.csv"}
# Formats déjà compressés : inutile de les mettre dans un zip limité à 20 Mo.
FORMATS_DEJA_COMPRESSES = {".parquet", ".zip", ".gz", ".7z", ".bz2", ".xz"}
# Fichiers intermédiaires à ne jamais inclure.
IGNORES_SUFFIXES = {".pyc", ".aux", ".log", ".nav", ".snm", ".toc", ".vrb", ".fls", ".out", ".fdb_latexmk"}
IGNORES_DOSSIERS = {"__pycache__", ".git", ".venv", "out"}


def mo(octets):
    return f"{octets / 1_000_000:.2f} Mo"


def est_ignore(chemin):
    parties = set(chemin.relative_to(RACINE).parts)
    return bool(parties & IGNORES_DOSSIERS) or chemin.suffix in IGNORES_SUFFIXES


def est_donnee_brute(chemin):
    """Vrai pour tout fichier de data/ qui n'est pas versionné dans le dépôt (JSON HATVP, Parquet Sirene...)."""
    relatif = chemin.relative_to(RACINE)
    if relatif.parts[0] != "data":
        return False
    if relatif.parts[1:2] == ("raw",):
        return True
    return len(relatif.parts) == 2 and relatif.name not in DATA_VERSIONNEES


def lister_fichiers():
    fichiers = [RACINE / nom for nom in FICHIERS_RACINE if (RACINE / nom).is_file()]
    for dossier in DOSSIERS:
        base = RACINE / dossier
        if base.is_dir():
            fichiers += sorted(p for p in base.rglob("*") if p.is_file())
    return [p for p in fichiers if not est_ignore(p)]


def verifier_contenu(fichiers, final):
    """Renvoie (erreurs, avertissements) sur la présence des livrables de la partie E."""
    noms = {p.relative_to(RACINE).as_posix() for p in fichiers}
    erreurs, avertissements = [], []

    for obligatoire in ("README.md", "ontologie.ttl", "graphe-initial.ttl"):
        if obligatoire not in noms:
            erreurs.append(f"fichier obligatoire absent : {obligatoire}")
    if not any(n.startswith("conversion/") and n.endswith(".py") for n in noms):
        erreurs.append("conversion/ ne contient aucun script .py")
    requetes = [p for p in fichiers if p.suffix == ".rq"]
    if not requetes:
        erreurs.append("requetes/ ne contient aucune requête .rq")
    for requete in requetes:
        lignes = requete.read_text(encoding="utf-8").splitlines()
        if not any(ligne.lstrip().startswith("#") for ligne in lignes):
            erreurs.append(f"requête sans commentaire : {requete.relative_to(RACINE).as_posix()}")
    if "graphe.ttl" not in noms:
        avertissements.append("graphe.ttl absent (graphe complet après liage Wikidata, étape 3) ; obligatoire pour le rendu")
    if not any(n.startswith("docs/") and n.endswith(".pdf") for n in noms):
        avertissements.append("aucun PDF dans docs/ : les slides de la fiche projet sont à ajouter")

    if final:
        erreurs += [f"(--final) {a}" for a in avertissements]
        avertissements = []
    return erreurs, avertissements


def choisir_donnees(fichiers, mode, liens):
    """Sépare les fichiers à inclure et les données brutes laissées de côté."""
    brutes = [p for p in fichiers if est_donnee_brute(p)]
    ecartees = [p for p in brutes if mode == "exclues" or p.suffix in FORMATS_DEJA_COMPRESSES]
    inclus = [p for p in fichiers if p not in ecartees]
    if liens is not None:
        inclus.append(liens)
    return inclus, brutes, ecartees


def ecrire_zip(sortie, fichiers, liens):
    sortie.parent.mkdir(parents=True, exist_ok=True)
    if sortie.exists():
        sortie.unlink()
    with zipfile.ZipFile(sortie, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in fichiers:
            nom = "liens-donnees.txt" if p == liens else p.relative_to(RACINE).as_posix()
            z.write(p, nom)
    with zipfile.ZipFile(sortie) as z:
        if z.testzip() is not None:
            raise RuntimeError("le zip est corrompu")
        return z.namelist()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sortie", type=Path, default=RACINE / "out" / "rcw-rendu.zip", help="zip à produire")
    parser.add_argument("--donnees-brutes", choices=["auto", "exclues"], default="auto",
                        help="auto : inclut les données brutes compressibles (JSON) ; exclues : aucune donnée brute")
    parser.add_argument("--liens", type=Path, default=None,
                        help="fichier .txt des liens vers les données (copié à la racine du zip sous le nom liens-donnees.txt)")
    parser.add_argument("--final", action="store_true", help="traite les avertissements comme des erreurs")
    args = parser.parse_args()

    liens = args.liens.resolve() if args.liens else None
    if liens is not None and not liens.is_file():
        sys.exit(f"Fichier de liens introuvable : {liens}")

    fichiers = lister_fichiers()
    erreurs, avertissements = verifier_contenu(fichiers, args.final)
    inclus, brutes, ecartees = choisir_donnees(fichiers, args.donnees_brutes, liens)

    if ecartees and liens is None:
        erreurs.append("des données brutes sont laissées de côté (" + ", ".join(p.name for p in ecartees)
                       + ") : ajouter --liens liens-donnees.txt avec leurs adresses (lien ouvrable sans demander l'accès)")
    if liens is not None and not ecartees:
        avertissements.append("--liens fourni mais toutes les données sont dans le zip : le fichier de liens est inclus quand même")

    for texte in erreurs:
        print("ERREUR       :", texte)
    for texte in avertissements:
        print("Avertissement:", texte)
    if erreurs:
        sys.exit(1)

    namelist = ecrire_zip(args.sortie, inclus, liens)
    taille = args.sortie.stat().st_size

    print(f"\nZip écrit : {args.sortie} ({len(namelist)} fichiers)")
    for p in brutes:
        etat = "laissé de côté" if p in ecartees else "inclus"
        print(f"  donnée brute {p.relative_to(RACINE).as_posix()} ({mo(p.stat().st_size)}) : {etat}")
    print(f"Taille : {mo(taille)} pour une limite de {mo(LIMITE_OCTETS)}")

    if taille >= LIMITE_OCTETS:
        args.sortie.unlink()
        sys.exit("Trop gros : zip supprimé. Relancer avec --donnees-brutes exclues --liens liens-donnees.txt")
    if taille >= ALERTE_OCTETS:
        print("Attention : moins de 2 Mo de marge sous la limite.")
    print("Contrôle conseillé avant de déposer : ouvrir le zip et vérifier que README.md, ontologie.ttl et graphe.ttl y sont.")


if __name__ == "__main__":
    main()
