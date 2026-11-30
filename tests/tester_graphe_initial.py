"""Teste le graphe réel (graphe-initial.ttl + ontologie.ttl) avant et après raisonnement OWL-RL.

Usage (depuis la racine du dépôt) :
  python tests/tester_graphe_initial.py [graphe-initial.ttl]

Pour chaque requête de requetes/*.rq : nombre de lignes sans inférence puis avec.
OWL-RL (bibliothèque owlrl) joue ici le rôle du ruleset OWL2-RL de GraphDB.
"""
import sys
import time
from pathlib import Path

import owlrl
from rdflib import Graph

RACINE = Path(__file__).resolve().parent.parent
graphe_ttl = Path(sys.argv[1]) if len(sys.argv) > 1 else RACINE / "graphe-initial.ttl"

g = Graph()
g.parse(RACINE / "ontologie.ttl")
g.parse(graphe_ttl)
print(f"Triplets explicites (ontologie + données) : {len(g)}")

requetes = sorted((RACINE / "requetes").glob("*.rq"))


def lancer(graphe):
    resultats = {}
    for rq in requetes:
        # Les commentaires du .rq ne sont pas gênants pour rdflib.
        try:
            lignes = list(graphe.query(rq.read_text(encoding="utf-8")))
            resultats[rq.name] = lignes
        except Exception as e:  # requête invalide : on la signale sans tout arrêter
            resultats[rq.name] = e
    return resultats


avant = lancer(g)
t0 = time.time()
owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g)
print(f"Triplets après OWL-RL : {len(g)} ({time.time() - t0:.0f} s)")
apres = lancer(g)

print()
for nom in avant:
    a, b = avant[nom], apres[nom]
    if isinstance(a, Exception) or isinstance(b, Exception):
        print(f"ERREUR {nom} : {a if isinstance(a, Exception) else b}")
        continue
    print(f"{nom:50s} sans inférence : {len(a):5d} ligne(s) | avec : {len(b):5d} ligne(s)")
    for ligne in b[:3]:
        print("     ", [str(x)[-60:] if x is not None else None for x in ligne])
