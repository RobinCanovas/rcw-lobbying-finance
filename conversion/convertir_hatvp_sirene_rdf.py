"""Construit un graphe RDF commun HATVP + Sirene pour « Lobbying et finance ».

Depuis la racine du dépôt :
  pip install -r requirements.txt
  python conversion/convertir_hatvp_sirene_rdf.py

Entrées : data/agora_repertoire_opendata.json (ou data/raw/) et data/sirene_finance.csv (séparateur ;).
Sortie  : graphe-initial.ttl (à la racine du dépôt)

Les classes et propriétés utilisées correspondent à l'ontologie de votre groupe.
Le fichier de données généré ne remplace PAS l'ontologie créée dans Protégé.
"""

import csv
import hashlib
from collections import deque
from pathlib import Path
from urllib.parse import quote

import ijson
from rdflib import Graph, Literal, Namespace, RDF, RDFS, XSD

# Les scripts sont dans conversion/, les données dans data/, le graphe produit à la racine.
RACINE = Path(__file__).resolve().parent.parent
DOSSIER_DATA = RACINE / "data"
JSON_HATVP = DOSSIER_DATA / "agora_repertoire_opendata.json"
if not JSON_HATVP.exists():  # emplacement alternatif décrit dans data/README.md
    JSON_HATVP = DOSSIER_DATA / "raw" / "agora_repertoire_opendata.json"
CSV_SIRENE = DOSSIER_DATA / "sirene_finance.csv"
SORTIE = RACINE / "graphe-initial.ttl"
ANNEES = {"2024", "2025"}
# True : uniquement les fiches dont le domaine est explicitement financier.
# False : toutes les fiches des organisations déclarant le secteur FINANCE.
ACTIVITES_FINANCE_SEULEMENT = True
DOMAINE_FINANCE = "Banques, assurances, secteur financier"

EX = Namespace("https://example.org/rcw/lobbying/")

# Noms utilisés dans la nomenclature historique de la HATVP.
# On recherche les intitulés COMPLETS : plusieurs contiennent des virgules.
MINISTERES = (
    "Premier ministre",
    "Economie et finances",
    "Affaires sociales et santé",
    "Travail, emploi, formation professionnelle et dialogue social",
    "Aménagement du territoire, ruralité et collectivités territoriales",
    "Environnement, énergie et mer",
    "Education nationale, enseignement supérieur et recherche",
    "Agriculture, agroalimentaire et forêt",
    "Affaires étrangères et développement international",
    "Culture et communication",
    "Famille, enfance et droits des femmes",
    "Ville, jeunesse et sport",
    "Fonction publique",
    "Outre-mer",
    "Défense",
    "Intérieur",
    "Justice",
    "Logement",
)


def identite(o):
    """Renvoie (type d'identifiant, numéro), sans utiliser le nom seul."""
    typ = str(o.get("typeIdentifiantNational") or "").strip().upper()
    numero = str(o.get("identifiantNational") or "").strip()
    if typ and numero:
        return typ, numero
    return None


def uri_organisation(cle):
    typ, numero = cle
    return EX["organisation/" + quote(typ.lower(), safe="") + "/" + quote(numero, safe="")]


def uri_libelle(prefixe, valeur):
    h = hashlib.sha1(valeur.encode("utf-8")).hexdigest()[:16]
    return EX[prefixe + "/" + h]


def ajouter_libelle(graphe, ressource, valeur):
    if isinstance(valeur, str) and valeur.strip():
        graphe.add((ressource, RDFS.label, Literal(valeur.strip(), lang="fr")))


def charger_sirene():
    """Le CSV est déjà un petit extrait filtré du Parquet Sirene."""
    entreprises = {}
    with CSV_SIRENE.open("r", encoding="utf-8-sig", newline="") as f:
        lecteur = csv.DictReader(f, delimiter=";")
        necessaires = {"siren", "activitePrincipaleUniteLegale", "nomenclatureActivitePrincipaleUniteLegale"}
        manquantes = necessaires - set(lecteur.fieldnames or [])
        if manquantes:
            raise ValueError("Colonnes manquantes dans Sirene : " + ", ".join(sorted(manquantes)))
        for ligne in lecteur:
            siren = (ligne.get("siren") or "").strip()
            if siren:
                entreprises[siren] = ligne
    return entreprises


def profil_organisation(g, cle, nom, donnees_sirene):
    sujet = uri_organisation(cle)
    g.add((sujet, RDF.type, EX.Organisation))
    ajouter_libelle(g, sujet, nom)
    typ, numero = cle
    if typ == "SIREN":
        g.add((sujet, EX.siren, Literal(numero, datatype=XSD.string)))
        infos = donnees_sirene.get(numero)
        if infos:
            code = (infos.get("activitePrincipaleUniteLegale") or "").strip()
            version = (infos.get("nomenclatureActivitePrincipaleUniteLegale") or "").strip().upper()
            # Ne pas mélanger les codes NAF rév.2 avec NAF 2025 ou d'anciennes nomenclatures.
            if version == "NAFREV2" and code:
                code_normalise = code.upper().replace(".", "").replace(" ", "")
                # Ex. 64.19Z devient la classe OWL :NAF_6419Z.
                g.add((sujet, RDF.type, EX["NAF_" + code_normalise]))
    elif typ == "RNA":
        g.add((sujet, EX.rna, Literal(numero, datatype=XSD.string)))
    else:
        g.add((sujet, EX.identifiantHatvp, Literal(numero, datatype=XSD.string)))
    return sujet


def propriete_responsable(texte):
    if texte.startswith("Membre du Gouvernement ou membre de cabinet ministériel"):
        return EX.viseGouvernement
    if texte.startswith("Député, sénateur"):
        return EX.viseParlementaire
    if texte.startswith("Élu ou membre de cabinet d'une collectivité territoriale"):
        return EX["viseCollectivité"]
    if texte.startswith("Agent d’une collectivité territoriale") or texte.startswith("Agent d'une collectivité territoriale"):
        return EX["viseCollectivité"]
    return EX.viseCategorieResponsable


def ajouter_activites(g, org, sujet):
    nb = 0
    identifiant = quote(identite(org)[0].lower(), safe="") + "/" + quote(identite(org)[1], safe="")
    for exercice in org.get("exercices") or []:
        publication = exercice.get("publicationCourante") or {}
        annee = str(publication.get("dateDebut") or "")[-4:]
        if annee not in ANNEES:
            continue
        for indice, entree in enumerate(publication.get("activites") or []):
            activite = entree.get("publicationCourante") or {}
            if (ACTIVITES_FINANCE_SEULEMENT
                    and DOMAINE_FINANCE not in (activite.get("domainesIntervention") or [])):
                continue
            code_fiche = str(activite.get("identifiantFiche") or f"sans-id-{indice}")
            uri_activite = EX[f"activite/{identifiant}/{annee}/{quote(code_fiche, safe='')}"]
            g.add((uri_activite, RDF.type, EX.ActiviteLobbying))
            g.add((sujet, EX.aDeclare, uri_activite))
            g.add((uri_activite, EX.annee, Literal(int(annee), datatype=XSD.integer)))
            ajouter_libelle(g, uri_activite, activite.get("objet"))
            nb += 1

            for domaine in activite.get("domainesIntervention") or []:
                if not isinstance(domaine, str) or not domaine.strip():
                    continue
                ressource = uri_libelle("domaine", domaine)
                g.add((ressource, RDF.type, EX.DomaineIntervention))
                ajouter_libelle(g, ressource, domaine)
                g.add((uri_activite, EX.aPourDomaine, ressource))

            for j, action in enumerate(activite.get("actionsRepresentationInteret") or []):
                uri_action = EX[f"action/{identifiant}/{annee}/{quote(code_fiche, safe='')}/{j}"]
                g.add((uri_action, RDF.type, EX.ActionRepresentation))
                g.add((uri_activite, EX.comporteAction, uri_action))

                for libelle in set(action.get("reponsablesPublics") or []):
                    if not isinstance(libelle, str) or not libelle.strip():
                        continue
                    categorie = uri_libelle("categorie-responsable", libelle)
                    g.add((categorie, RDF.type, EX.CategorieResponsable))
                    ajouter_libelle(g, categorie, libelle)
                    # Propriété précise : la super-propriété sera INFÉRÉE dans GraphDB.
                    g.add((uri_action, propriete_responsable(libelle), categorie))

                    prefixe = "Membre du Gouvernement ou membre de cabinet ministériel - "
                    if libelle.startswith(prefixe):
                        suite = libelle[len(prefixe):]
                        for ministere in MINISTERES:
                            if ministere in suite:
                                ressource = uri_libelle("ministere", ministere)
                                g.add((ressource, RDF.type, EX.Ministere))
                                ajouter_libelle(g, ressource, ministere)
                                g.add((uri_action, EX.viseMinistere, ressource))

                for decision in set(action.get("decisionsConcernees") or []):
                    if isinstance(decision, str) and decision.strip():
                        ressource = uri_libelle("type-decision", decision)
                        g.add((ressource, RDF.type, EX.TypeDecision))
                        ajouter_libelle(g, ressource, decision)
                        g.add((uri_action, EX.concerneTypeDecision, ressource))

                for moyen in set(action.get("actionsMenees") or []):
                    if isinstance(moyen, str) and moyen.strip():
                        g.add((uri_action, EX.moyenDeclare, Literal(moyen.strip(), lang="fr")))
    return nb


def ajouter_affiliations(g, index, financieres, donnees_sirene):
    """Deux niveaux, pour pouvoir expérimenter la question Q2."""
    file = deque((cle, 0) for cle in financieres)
    visites = set()
    nb = 0
    while file:
        cle, profondeur = file.popleft()
        if cle in visites or profondeur >= 2:
            continue
        visites.add(cle)
        org = index.get(cle)
        if not org:
            continue
        source = profil_organisation(g, cle, org["nom"], donnees_sirene)
        for affiliation in org["affiliations"]:
            cible = identite(affiliation)
            if not cible or cible == cle:
                continue
            nom_cible = index.get(cible, {}).get("nom") or affiliation.get("denomination")
            objet = profil_organisation(g, cible, nom_cible, donnees_sirene)
            # Nom exact de la propriété dans l'ontologie fournie par votre groupe.
            g.add((source, EX["estAffiliéÀ"], objet))
            nb += 1
            if cible in index:
                file.append((cible, profondeur + 1))
    return nb


def main():
    for entree in (JSON_HATVP, CSV_SIRENE):
        if not entree.is_file():
            raise FileNotFoundError(f"Fichier introuvable : {entree}")

    sirene = charger_sirene()
    print(f"Lignes Sirene chargées : {len(sirene)}")

    g = Graph()
    g.bind("ex", EX)
    g.bind("rdf", RDF)
    g.bind("rdfs", RDFS)
    g.bind("xsd", XSD)

    index = {}
    organisations_financieres = []
    nb_activites = 0
    with JSON_HATVP.open("rb") as f:
        for org in ijson.items(f, "publications.item"):
            cle = identite(org)
            if not cle:
                continue
            index[cle] = {
                "nom": org.get("denomination"),
                "affiliations": org.get("affiliations") or [],
            }
            secteurs = (org.get("activites") or {}).get("listSecteursActivites") or []
            if not any(s.get("code") == "FINANCE" for s in secteurs):
                continue
            organisations_financieres.append(cle)
            sujet = profil_organisation(g, cle, org.get("denomination"), sirene)
            finance = EX["secteur/FINANCE"]
            g.add((finance, RDF.type, EX.SecteurDeclare))
            ajouter_libelle(g, finance, "Banques, assurances, secteur financier")
            g.add((sujet, EX.secteurDeclare, finance))
            nb_activites += ajouter_activites(g, org, sujet)

    nb_liens = ajouter_affiliations(g, index, organisations_financieres, sirene)
    g.serialize(destination=str(SORTIE), format="turtle", encoding="utf-8")
    print(f"Organisations financières HATVP : {len(organisations_financieres)}")
    print(f"Activités financières 2024–2025 ajoutées : {nb_activites}")
    print(f"Affiliations directes ajoutées : {nb_liens}")
    print(f"Triplets RDF : {len(g)}")
    print(f"Fichier créé : {SORTIE}")
    print("À importer dans GraphDB AVEC l'ontologie OWL créée dans Protégé.")


if __name__ == "__main__":
    main()
