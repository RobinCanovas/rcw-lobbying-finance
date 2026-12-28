# Lobbying et finance : qui cherche à influencer les décisions publiques ?

*Knowledge graph of financial-sector lobbying in France, built from open data (HATVP register, Sirene, NAF, Wikidata) with RDF, OWL and SPARQL.*

Projet de Représentation de Connaissances sur le Web (IUT d'Orsay, BUT3 Informatique, 2026-2027), par Nicolas LANGLOIS et Robin CANOVAS.

Quelles banques, assurances et fédérations financières déclarent faire du lobbying, auprès de quels ministères et de quels responsables publics, et sur quels types de décisions ? Le projet répond avec un graphe de connaissances interrogeable en SPARQL, puis avec une application web pensée pour un citoyen non spécialiste.

![Schéma de l'ontologie](docs/schema-ontologie.png)

**In English.** The French HATVP register lists organisations that lobby public officials. We convert the finance-sector part (432 organisations, about 26 000 declared activities) to RDF with a replayable Python script, model it with an OWL ontology (multi-level class and property hierarchies, a transitive affiliation property, a NAF activity-code chain), and use an OWL2-RL reasoner in GraphDB so that questions such as "which federations represent this bank, directly or indirectly?" are only fully answered thanks to inference. The data is declarative: the graph shows who declared what, not actual influence.

- Dépôt du projet : https://github.com/RobinCanovas/rcw-lobbying-finance
- Application web : dossier `site/` (démonstration sur des instantanés du graphe, voir `site/README.md`) ; mise en ligne publique à venir, le lien sera ajouté

## Avancement

Rendu final : lundi 11 janvier 2027 au soir, sur Moodle, en un seul fichier `.zip` de moins de 20 Mo (`outils/preparer_rendu.py` l'assemble et vérifie sa taille). L'enseignant a supprimé les jalons intermédiaires ; les étapes ci-dessous sont notre propre suivi. La soutenance a lieu après le rendu.

| Étape | État |
|---|---|
| 1 : fiche projet | validée par l'enseignant (`docs/fiche-projet-jalon1.pdf`) |
| 2 : ontologie, conversion RDF, GraphDB, requêtes (a) et (b) | ontologie, conversion et requêtes faites ; import GraphDB à faire (support de suivi : `docs/presentation-jalon2.pdf`) |
| 3 : Wikidata (liage avec taux mesuré), question Q4 de type (c) | à venir |
| 4 : application web interrogeant le graphe en SPARQL | démonstration faite (`site/`, résultats en instantanés) ; interrogation SPARQL en direct à venir |

Étape 2 : ontologie (`ontologie.ttl`, 175 classes NAF emboîtées, propriétés à 3 niveaux, rattachement transitif), graphe initial HATVP + Sirene (`graphe-initial.ttl`, environ 27 000 triplets : 432 organisations financières, 1 655 activités 2024-2025, 385 organisations typées par leur code NAF), requêtes écrites et vérifiées avec un raisonneur OWL-RL (voir `tests/`). Reste : import dans GraphDB (ruleset OWL2-RL) et vérification des inférences dans le Workbench ; rien n'a encore été exécuté dans une vraie instance GraphDB.

### Périmètre du graphe initial

`graphe-initial.ttl` est volontairement limité : exercices 2024 et 2025, et fiches dont le domaine d'intervention est « Banques, assurances, secteur financier » (1 655 fiches sur environ 26 000 pour les 432 organisations qui déclarent le secteur FINANCE). Le graphe complet serait trop lourd pour valider l'ontologie et les inférences ; les autres exercices seront ajoutés ensuite (le script `conversion/convertir_hatvp_finance.py` sait déjà traiter toutes les années).

## Livrables du rendu final

Les huit éléments demandés par le sujet (partie E) et leur état :

| Livrable | Fichier | État |
|---|---|---|
| Données d'origine et description des modifications | `data/` | fait (fichiers bruts non versionnés, voir `data/README.md`) |
| Ontologie exportée de Protégé, sans instances | `ontologie.ttl` | fait |
| Preuve de conversion, rejouable | `conversion/` | fait |
| Graphe produit par la conversion, avant enrichissement | `graphe-initial.ttl` | fait |
| Graphe complet, après liage avec Wikidata | `graphe.ttl` | à venir (étape 3) |
| Requêtes commentées (questions de compétence, enrichissement) | `requetes/` | Q1, Q2, Q3 et Q5 faites ; liage Wikidata et Q4 à venir |
| README (lien du dépôt, installation, reproduction GraphDB) | `README.md` | fait, mais la reproduction GraphDB n'est pas encore testée |
| Slides de présentation de la fiche projet | `docs/` | à faire : public, besoin, questions de compétence, données, option Wikidata |

Document en plus : l'export GraphDB avec inférences, `graphe-infere.ttl`, sera ajouté après l'import dans GraphDB pour garder une trace des triplets inférés (il ne remplace pas `graphe.ttl`).

## Contenu du dépôt

| Chemin | Rôle |
|---|---|
| `ontologie.ttl` | ontologie (classes, propriétés, libellés `@fr` et `@en`), sans instances |
| `graphe-initial.ttl` | données RDF avant inférence (HATVP + codes NAF de Sirene) |
| `graphe.ttl` | graphe complet après liage avec Wikidata (à venir) |
| `conversion/README.md` | explication pas à pas de la conversion : étapes, exemple, choix et limites |
| `conversion/convertir_hatvp_sirene_rdf.py` | script qui produit `graphe-initial.ttl` (HATVP + Sirene, exercices 2024-2025) |
| `conversion/convertir_parquet_csv.py`, `conversion/lire_parquet.py` | extraction des unités légales financières du Parquet Sirene vers `data/sirene_finance.csv` |
| `conversion/convertir_hatvp_finance.py` | version complète côté HATVP (tous les exercices, chaîne d'affiliations entière, sans Sirene) |
| `data/` | sources (voir `data/README.md`) et extrait `sirene_finance.csv` ; les fichiers bruts ne sont pas versionnés |
| `requetes/` | requêtes SPARQL `.rq` commentées (`q2_affiliations.rq`, `q3_naf.rq`, `q5_categories.rq` : variantes courtes) |
| `tests/` | instances de test et vérification des inférences (HermiT, OWL-RL) |
| `site/` | application web (HTML, CSS, JavaScript sans framework) et script qui exporte les instantanés qu'elle lit ; voir `site/README.md` |
| `outils/preparer_rendu.py` | assemble le `.zip` du rendu Moodle et vérifie sa taille (moins de 20 Mo) et ses livrables |
| `docs/` | fiche du jalon 1, schéma de l'ontologie, présentation du jalon 2 |

## Questions de compétence

| N° | Question | Type | Requête |
|---|---|---|---|
| Q1 | Quels ministères, catégories de responsables et types de décisions une banque a-t-elle visés ? | (a) | `requetes/q1_ministeres_categories_decisions.rq` |
| Q2 | Par quelles fédérations, directes ou indirectes, une banque est-elle représentée ? | (b) | `requetes/q2_federations_directes_indirectes.rq` |
| Q3 | Quelles organisations relèvent de la finance (section K de la NAF) ? | (b) | `requetes/q3_organisations_finance.rq` |
| Q4 | Parmi les organisations qui s'adressent à un ministère, lesquelles sont les plus grandes et les plus anciennes ? | (c) | à venir (Wikidata) |
| Q5 | Responsables nationaux ou locaux, selon le type de décision ? | (b) | `requetes/q5_nationaux_ou_locaux.rq` |

## Installer et lancer

Prérequis : Python 3.10 ou plus, Java (uniquement pour le raisonneur HermiT des tests).

```bash
python -m venv .venv
source .venv/bin/activate        # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

1. Télécharger le JSON HATVP et le Parquet Sirene (voir `data/README.md`) et les placer dans `data/` (`agora_repertoire_opendata.json`, `sirene.parquet`).
2. Reproduire `graphe-initial.ttl`, depuis la racine du dépôt :
   ```bash
   python conversion/convertir_parquet_csv.py        # produit data/sirene_finance.csv (déjà versionné)
   python conversion/convertir_hatvp_sirene_rdf.py   # produit graphe-initial.ttl
   ```
   Autre conversion, complète côté HATVP (environ 1 minute, 397 000 triplets) :
   ```bash
   python conversion/convertir_hatvp_finance.py data/agora_repertoire_opendata.json --sortie out/graphe-hatvp-finance.ttl
   ```
   Options : `--annees 2024 2025` pour restreindre les exercices, `--max-organisations 60` pour un essai rapide.
3. Vérifier l'ontologie et les inférences (HermiT et OWL-RL) :
   ```bash
   python tests/verifier_inferences.py     # instances de test : cohérence + triplets attendus
   python tests/tester_requetes.py         # requêtes sur les instances de test, sans puis avec inférence
   python tests/tester_graphe_initial.py   # requêtes sur le graphe réel, sans puis avec inférence
   ```

## Lancer le site (démonstration)

```bash
python -m http.server -d site
```

Puis ouvrir http://localhost:8000. Le site lit des instantanés calculés sur le graphe (`site/data/`) ; il n'interroge pas encore GraphDB en direct. Détails, principes d'interface et limites : `site/README.md`.

## Reproduire le dépôt GraphDB

1. Installer GraphDB (https://www.ontotext.com/products/graphdb/) et ouvrir le Workbench. À partir de la version 11, même l'édition Free demande un fichier de licence gratuit, à demander sur le site de l'éditeur. D'après l'éditeur, GraphDB 10 démarre en mode Free sans licence ; à confirmer lors de l'installation.
2. Setup > Repositories > Create new repository > GraphDB repository, ruleset **OWL2-RL**.
3. Import > Upload RDF files : importer `ontologie.ttl`, puis `graphe-initial.ttl`.
4. SPARQL : exécuter les requêtes du dossier `requetes/`. Pour voir uniquement les triplets déclarés (sans inférence), ajouter `FROM <http://www.ontotext.com/explicit>`.

## Sources et licences

- Répertoire des représentants d'intérêts, HATVP, Licence Ouverte (Etalab) : https://www.data.gouv.fr/datasets/repertoire-des-representants-dinterets
- Base Sirene, INSEE, Licence Ouverte 2.0 : https://www.data.gouv.fr/datasets/base-sirene-des-entreprises-et-de-leurs-etablissements-siren-siret
- NAF rév. 2, INSEE, Licence Ouverte 2.0 : https://insee.fr/fr/information/2120875
- Wikidata (identifiants SIREN [P1616](https://www.wikidata.org/wiki/Property:P1616), RNA [P3918](https://www.wikidata.org/wiki/Property:P3918) ; effectif [P1128](https://www.wikidata.org/wiki/Property:P1128), date de création [P571](https://www.wikidata.org/wiki/Property:P571), logo [P154](https://www.wikidata.org/wiki/Property:P154)), CC0 : https://www.wikidata.org
- Bilan 2023 du répertoire (HATVP) : https://www.hatvp.fr/wordpress/wp-content/uploads/2024/07/HATVP_BILAN_RRI-2023_VF.pdf

Les données du répertoire sont déclaratives : le graphe montre qui a déclaré quoi, sans mesurer l'influence réelle ni qualifier une irrégularité.

## Licence

Code sous licence MIT (voir `LICENSE`). Les données restent soumises à leurs licences d'origine, listées ci-dessus.
