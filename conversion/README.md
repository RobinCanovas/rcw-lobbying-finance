# Conversion des données en RDF

Ce dossier contient la preuve que les données ont été converties par script, et que cette conversion peut être rejouée : les mêmes fichiers d'entrée redonnent le même `graphe-initial.ttl`.

## Les scripts

| Script | Entrée | Sortie | Rôle |
|---|---|---|---|
| `convertir_hatvp_sirene_rdf.py` | `data/agora_repertoire_opendata.json` (ou `data/raw/`), `data/sirene_finance.csv` | `graphe-initial.ttl` | **conversion principale** : organisations, activités, actions, affiliations et codes NAF |
| `convertir_parquet_csv.py` | JSON HATVP, `data/sirene.parquet` | `data/sirene_finance.csv` | réduit Sirene aux 385 unités légales dont le SIREN est dans HATVP avec le secteur FINANCE |
| `lire_parquet.py` | `data/sirene.parquet` | affichage | affiche le nombre de lignes et les colonnes du Parquet, pour vérifier le fichier |
| `convertir_hatvp_finance.py` | JSON HATVP | fichier Turtle au choix | variante complète côté HATVP (tous les exercices, chaîne d'affiliations entière, pas de Sirene) |

Seul `convertir_hatvp_sirene_rdf.py` produit le graphe versionné. Le reste de ce document porte sur lui.

## Rejouer la conversion

Depuis la racine du dépôt, avec les données placées comme décrit dans `data/README.md` :

```bash
pip install -r requirements.txt
python conversion/convertir_parquet_csv.py        # seulement si data/sirene_finance.csv est absent
python conversion/convertir_hatvp_sirene_rdf.py
```

Avec le JSON HATVP du 22/11/2026 (SHA-256 dans `data/README.md`), le script affiche 385 lignes Sirene, 432 organisations financières, 1 655 activités ajoutées et 27 202 triplets. Un JSON plus récent donnera d'autres chiffres, car le fichier est mis à jour chaque jour.

Le script écrase `graphe-initial.ttl`. Pour revenir à la version versionnée après un essai : `git checkout -- graphe-initial.ttl`. Si un JSON existe à la fois dans `data/` et dans `data/raw/`, celui de `data/` est utilisé. `convertir_parquet_csv.py` lit le JSON uniquement dans `data/`, pas dans `data/raw/`.

## Ce que fait `convertir_hatvp_sirene_rdf.py`

1. **Lire Sirene** (`charger_sirene`) : le CSV est chargé en mémoire, un dictionnaire indexé par SIREN. Le script s'arrête si une colonne attendue manque.
2. **Parcourir le JSON HATVP au fil de l'eau** (`main`) : `ijson` lit une organisation à la fois dans `publications`, sans charger les 139 Mo en mémoire. Une organisation sans type ni numéro d'identifiant national est ignorée (`identite`).
3. **Garder les organisations de la finance** : celles dont `activites.listSecteursActivites` contient le code `FINANCE`.
4. **Créer l'organisation** (`profil_organisation`) : type `ex:Organisation`, libellé `@fr`, identifiant (`ex:siren`, `ex:rna` ou `ex:identifiantHatvp` selon le type), et, si le SIREN est dans Sirene avec la nomenclature `NAFRev2`, un type `ex:NAF_<code>` (le code `64.19Z` devient la classe `ex:NAF_6419Z`).
5. **Créer ses activités** (`ajouter_activites`) : seulement les exercices 2024 et 2025, et seulement les fiches dont le domaine d'intervention est « Banques, assurances, secteur financier ». Chaque fiche donne une `ex:ActiviteLobbying`, avec son année, ses domaines et ses actions.
6. **Créer les actions** : pour chaque action, les catégories de responsables publics visés (`propriete_responsable`), les ministères quand la catégorie est « Membre du Gouvernement… », les types de décision et les moyens déclarés.
7. **Ajouter les affiliations** (`ajouter_affiliations`) : à partir des organisations financières, parcours sur deux niveaux (organisation, fédération, confédération). Chaque lien est écrit avec `ex:estAffiliéÀ` et les organisations rencontrées reçoivent leur profil, sans leurs activités.
8. **Écrire** `graphe-initial.ttl` en Turtle.

## Un exemple : BNP Paribas (SIREN 662042449)

Dans `graphe-initial.ttl`, l'organisation a pour adresse `ex:organisation/siren/662042449`, avec :

- les types `ex:Organisation` et `ex:NAF_6419Z` (autres intermédiations monétaires), un libellé `BNP PARIBAS` et `ex:siren "662042449"` ;
- `ex:secteurDeclare ex:secteur/FINANCE` ;
- 8 activités déclarées (`ex:aDeclare`) : 3 en 2024 et 5 en 2025, par exemple `ex:activite/siren/662042449/2024/5HASUNQH` ;
- 6 affiliations directes (`ex:estAffiliéÀ`), vers des fédérations.

Une action de la première activité, `ex:action/siren/662042449/2024/5HASUNQH/0`, porte `ex:viseGouvernement` vers la catégorie « Membre du Gouvernement ou membre de cabinet ministériel - Environnement, énergie et mer », `ex:viseMinistere` vers le ministère « Environnement, énergie et mer » et `ex:concerneTypeDecision` vers « Lois, y compris constitutionnelles ».

## Choix à savoir défendre

| Choix | Raison | Limite |
|---|---|---|
| Adresses (URI) construites à partir de l'identifiant national, par exemple `organisation/siren/662042449` | stables : rejouer le script redonne les mêmes adresses, et on peut lier à Wikidata par le SIREN | l'espace de noms `example.org` est provisoire |
| Adresses des libellés (catégorie, ministère, domaine, type de décision) = SHA-1 du texte, 16 premiers caractères | un même libellé donne toujours la même ressource, sans table de correspondance | un libellé modifié par la HATVP devient une autre ressource |
| On écrit `ex:estAffiliéÀ` seulement ; `ex:estRattacheA` n'est jamais écrit | `estAffiliéÀ ⊑ estRattacheA` et `estRattacheA` est transitive : la réponse à Q2 passe par l'inférence | sans raisonneur, Q2 ne renvoie rien |
| Pour les catégories de responsables, la propriété la plus précise (`viseGouvernement`, `viseParlementaire`, `viseCollectivité`), sinon `viseCategorieResponsable` | les super-propriétés (national, local) sont inférées dans GraphDB | le choix repose sur le début du libellé (`startswith`) : un libellé reformulé tombe dans le cas par défaut |
| Filtre 2024-2025 et domaine finance | le graphe complet est trop gros pour valider l'ontologie, et l'enseignant conseille de réduire à la finance en cas de problème d'échelle | 1 655 fiches retenues sur environ 26 000 pour ces organisations |
| Code NAF retenu seulement si la nomenclature est `NAFRev2` | ne pas mélanger la NAF rév. 2 avec NAF 2025 ou d'anciennes nomenclatures | une organisation avec une autre nomenclature n'est pas typée |
| Données de personnes (dirigeants, collaborateurs, mails, téléphones) non converties | données personnelles inutiles aux questions de compétence | aucune |
| Identifiants écrits en `xsd:string`, année en `xsd:integer`, libellés `@fr` | types explicites ; HermiT refuse `xsd:gYear` | dans une requête, comparer avec `STR(?siren)` |

## Limites connues

- L'année d'une fiche est lue avec les quatre derniers caractères de `dateDebut` (`[-4:]`) : un autre format de date casserait le filtre.
- Les ministères sont repérés par recherche de texte dans la catégorie, avec une liste fermée de 18 noms, celle de la nomenclature utilisée par la HATVP en 2016-2017. Un ministère absent de la liste n'est pas lié.
- Les 133 catégories sont des libellés entiers (catégorie et ministères collés), pas des catégories séparées des ministères. `convertir_hatvp_finance.py` les découpe, pas ce script.
- Les agents de l'État, les emplois à la décision du Gouvernement, les collaborateurs du Président de la République et les autorités indépendantes tombent dans `viseCategorieResponsable` : ils ne sont ni nationaux ni locaux pour Q5, tant que leurs sous-propriétés ne sont pas ajoutées à l'ontologie.
- Les scripts ne sont pas testés sur une vraie instance GraphDB : les requêtes ont été vérifiées avec un raisonneur OWL-RL (`tests/`).
