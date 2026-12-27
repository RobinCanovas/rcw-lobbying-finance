#!/usr/bin/env python3
"""Calcule les résultats des requêtes du dossier requetes/ et les écrit en JSON pour le site.

Le site lit ces instantanés tant qu'aucun point d'accès SPARQL (GraphDB) n'est branché.
Les résultats viennent des vraies requêtes .rq, exécutées sur ontologie.ttl + graphe-initial.ttl
après inférence OWL-RL (le même raisonnement que le ruleset OWL2-RL de GraphDB, à peu de choses près).

Depuis la racine du dépôt :
    python site/exporter_instantanes.py
"""
import json
import re
from datetime import date
from pathlib import Path

import owlrl
from rdflib import Graph, Namespace, RDFS, RDF, URIRef

RACINE = Path(__file__).resolve().parent.parent
SORTIE = Path(__file__).resolve().parent / "data"
EX = Namespace("https://example.org/rcw/lobbying/")
SIREN_EXEMPLE = "662042449"  # SIREN écrit dans q1 et q2 ; remplacé pour chaque organisation


def lire_requete(nom):
    return (RACINE / "requetes" / nom).read_text(encoding="utf-8")


def pour_siren(texte, siren):
    assert f'"{SIREN_EXEMPLE}"' in texte
    return texte.replace(f'"{SIREN_EXEMPLE}"', f'"{siren}"')


def sans_prefixe(libelle):
    """« NAF division 64 - Assurance » devient « Assurance »."""
    return libelle.split(" - ", 1)[-1]


def siren_de(uri):
    m = re.search(r"/organisation/siren/(\d+)$", str(uri))
    return m.group(1) if m else None


def main():
    g = Graph()
    g.parse(RACINE / "ontologie.ttl")
    g.parse(RACINE / "graphe-initial.ttl")
    owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g)
    print("Graphe inféré :", len(g), "triplets")

    q1, q2 = lire_requete("q1_ministeres_categories_decisions.rq"), lire_requete("q2_federations_directes_indirectes.rq")
    q3, q5 = lire_requete("q3_organisations_finance.rq"), lire_requete("q5_nationaux_ou_locaux.rq")

    # Organisations qui ont déclaré au moins une action dans le graphe
    lignes = g.query("""PREFIX ex: <https://example.org/rcw/lobbying/>
        PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
        SELECT ?siren ?nom (COUNT(DISTINCT ?a) AS ?n) WHERE {
          ?o ex:siren ?siren ; rdfs:label ?nom ; ex:aDeclare/ex:comporteAction ?a .
        } GROUP BY ?siren ?nom ORDER BY DESC(?n) ?nom""")
    organisations = []
    for siren, nom, n in lignes:
        siren = str(siren)
        axes = {"Ministère": [], "Catégorie de responsable": [], "Type de décision": []}
        for axe, valeur, nb in g.query(pour_siren(q1, siren)):
            axes[str(axe)].append([str(valeur), int(nb)])
        federations = [
            {"nom": str(lib), "siren": siren_de(f), "lien": str(lien)}
            for f, lib, lien in g.query(pour_siren(q2, siren))
        ]
        # Ordre fixé (les ex æquo sortent dans un ordre quelconque de SPARQL) : deux exécutions donnent le même fichier.
        for lignes_axe in axes.values():
            lignes_axe.sort(key=lambda ligne: (-ligne[1], ligne[0]))
        federations.sort(key=lambda f: (f["lien"], f["nom"]))
        organisations.append({
            "siren": siren, "nom": str(nom), "actions": int(n),
            "ministeres": axes["Ministère"], "categories": axes["Catégorie de responsable"],
            "decisions": axes["Type de décision"], "federations": federations,
        })
    print(len(organisations), "organisations avec au moins une action")

    # Q3 : section K, avec la division (64, 65 ou 66) et le code NAF déclaré, pour le filtre du site
    divisions = {}
    for s, lib in g.subject_objects(RDFS.label):
        m = re.search(r"/NAF_(64|65|66|\d{4}[A-Z]?)$", str(s))
        if m and lib.language == "fr":
            divisions[m.group(1)] = str(lib)
    q3_lignes = []
    for org, nom in g.query(q3):
        classes = [str(c).rsplit("/NAF_", 1)[1] for c in g.objects(org, RDF.type) if "/NAF_" in str(c)]
        code = max((c for c in classes if re.fullmatch(r"\d{4}[A-Z]", c)), default=None)
        division = code[:2] if code else None
        q3_lignes.append({
            "nom": str(nom), "siren": siren_de(org), "division": division,
            "naf": (code[:2] + "." + code[2:]) if code else None,
            "libelleNaf": sans_prefixe(divisions.get(code, "")) if code else None,
        })
    division_libelles = {d: sans_prefixe(divisions[d]) for d in ("64", "65", "66")}

    q5_lignes = [[str(d), str(niv), int(n)] for d, niv, n in g.query(q5)]

    total_actions = int(next(iter(g.query("""PREFIX ex: <https://example.org/rcw/lobbying/>
        SELECT (COUNT(DISTINCT ?a) AS ?n) WHERE { ?a a ex:ActionRepresentation }""")))[0])
    meta = {
        "genere": date.today().isoformat(),
        "actions_graphe": total_actions,
        "triplets_avant_inference": len(Graph().parse(RACINE / "graphe-initial.ttl")),
        "organisations_avec_actions": len(organisations),
        "actions": sum(o["actions"] for o in organisations),
        "organisations_section_k": len(q3_lignes),
        "divisions": division_libelles,
    }
    SORTIE.mkdir(exist_ok=True)
    for nom, contenu in (("organisations", organisations), ("section-k", q3_lignes), ("national-local", q5_lignes), ("meta", meta)):
        (SORTIE / f"{nom}.json").write_text(json.dumps(contenu, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print("écrit", SORTIE / f"{nom}.json")


if __name__ == "__main__":
    main()
