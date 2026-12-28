# Site web (démonstration)

Interface pour un citoyen non spécialiste : quatre questions, chacune dans sa page, chaque page découpée en fenêtres (une fenêtre par résultat). HTML, CSS et JavaScript écrits à la main, sans framework.

## Lancer

Depuis la racine du dépôt :

```bash
python -m http.server -d site
```

puis ouvrir http://localhost:8000. Il faut passer par un serveur : ouvert directement depuis le disque, `index.html` ne peut pas lire les fichiers JSON (le site l'explique alors à l'écran).

## D'où viennent les chiffres

Les fichiers de `data/` sont des **instantanés** : `exporter_instantanes.py` charge `ontologie.ttl` et `graphe-initial.ttl`, applique le raisonneur OWL-RL (qui tient ici le rôle de GraphDB), exécute les requêtes du dossier `requetes/` et écrit le résultat en JSON.

| Fichier | Requête | Contenu |
|---|---|---|
| `data/organisations.json` | `q1`, `q2` | pour chaque organisation : ministères, décisions, responsables visés, fédérations (déclarées ou déduites) |
| `data/section-k.json` | `q3` | organisations de la section K de la NAF, avec division et code |
| `data/national-local.json` | `q5` | actions nationales ou locales par type de décision |
| `data/meta.json` | | date de l'instantané, compteurs, libellés des divisions |

Pour les régénérer : `python site/exporter_instantanes.py` (quelques minutes ; mêmes dépendances que le reste du dépôt, voir `requirements.txt`). Le contenu est identique d'une exécution à l'autre ; seule la date de `meta.json` change.

## Organisation du code

| Fichier | Rôle |
|---|---|
| `index.html` | toutes les pages et fenêtres, écrites une fois pour toutes ; le JavaScript n'y ajoute que les résultats |
| `css/site.css` | feuille de style unique (téléphone d'abord, puis écrans larges) |
| `js/app.js` | point d'entrée : charge les données, lance chaque page |
| `js/routeur.js` | une page visible à la fois, selon l'ancre de l'adresse (`#finance`) |
| `js/fenetres.js` | « Comment lire » et « Réduire », communs à toutes les fenêtres |
| `js/accueil.js`, `js/organisation.js`, `js/finance.js`, `js/niveaux.js` | une page chacune (Q1 et Q2, Q3, Q5) |
| `js/aide.js` | état des données et limites |
| `js/outils.js` | création d'éléments, nombres en français, recherche sans accents |
| `fonts/` | Bricolage Grotesque et Source Serif 4, licence SIL OFL (textes de licence inclus) |

## Principes d'interface appliqués

| Principe (heuristiques de Nielsen, accessibilité) | Ce que fait le site |
|---|---|
| Visibilité de l'état du système | la page ouverte est surlignée dans le menu ; chaque filtre se lit dans le compteur (« 46 organisations sur 117 (Assurance) ») ; date et volume de l'instantané affichés en permanence ; message pendant le chargement |
| Correspondance avec le monde réel | les menus sont les questions elles-mêmes, en langage courant ; un glossaire explique HATVP, SIREN, NAF, « déduit » |
| Contrôle et liberté | « Effacer les filtres », second clic qui annule un filtre, Échap qui ferme le choix d'organisation, bouton « précédent » du navigateur, fenêtres qu'on peut réduire, « Voir moins » |
| Cohérence | toutes les fenêtres ont la même barre de titre et les mêmes deux boutons ; mêmes codes partout : surligneur jaune = chiffre du registre, trait plein = déclaré, trait bleu pointillé = déduit (légende sur l'accueil) |
| Prévention des erreurs | on choisit une organisation dans une liste au lieu de la saisir ; la recherche ignore accents et majuscules ; le nom ou le SIREN suffisent |
| Reconnaissance plutôt que rappel | l'organisation choisie reste dans le titre de la page ; exemples cliquables ; chaque question de l'accueil montre un vrai chiffre avant qu'on clique |
| Flexibilité et efficacité | lien partageable (`?org=`), nom cliquable dans le titre, bouton « Copier le lien », usage complet au clavier |
| Design minimaliste | une question par page ; l'explication est repliée derrière « Comment lire » (divulgation progressive) |
| Aide à reconnaître et corriger les erreurs | l'erreur de chargement dit quoi faire ; « aucun résultat » propose quoi essayer |
| Aide et documentation | page « Aide et limites », bouton « Comment lire » dans chaque fenêtre, requête source citée avec un lien |
| Accessibilité | HTML sémantique, focus visible, focus placé sur le titre à chaque changement de page, annonces pour lecteurs d'écran, cibles tactiles d'au moins 44 px, mouvement réduit respecté, menu en bas de l'écran sur téléphone (sous le pouce) |

## Limites et suite

- Les résultats sont des instantanés, pas des requêtes SPARQL en direct. La suite prévue : remplacer `charger()` dans `js/outils.js` par un appel au point d'accès SPARQL de GraphDB avec les requêtes `requetes/q*.rq`.
- La page « Les plus grandes » est une page d'attente : elle dépend du liage avec Wikidata (question Q4).
- Les noms sont affichés tels que le registre les donne (majuscules, abréviations). Seules les organisations identifiées par un SIREN sont proposées dans « Une organisation » ; 45 actions d'organisations identifiées autrement (RNA, numéro HATVP) ne sont pas affichées, ce que la page d'aide indique.
