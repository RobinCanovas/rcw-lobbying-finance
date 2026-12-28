// Lobbying et finance : point d'entrée du site, sans framework.
// Les données viennent d'instantanés JSON (dossier data/) calculés par exporter_instantanes.py
// à partir des requêtes du dossier requetes/. Le branchement SPARQL direct viendra avec GraphDB.

import { $, h, charger } from "./outils.js";
import { demarrerRouteur } from "./routeur.js";
import { brancherFenetres } from "./fenetres.js";
import { rendreEtat, rendreLimites } from "./aide.js";
import { rendreAccueil } from "./accueil.js";
import { initialiserOrganisations } from "./organisation.js";
import { initialiserFinance } from "./finance.js";
import { rendreNiveaux } from "./niveaux.js";

function montrerErreur(erreur) {
  console.error(erreur);
  $("#chargement").hidden = true;
  const zone = $("#erreur");
  zone.replaceChildren(
    h("p", null, h("strong", null, "Les données n'ont pas pu être chargées.")),
    h("p", null, "Ouvrez le site depuis un serveur web, par exemple avec la commande ",
      h("code", null, "python -m http.server -d site"), ", plutôt que depuis un fichier. Les autres explications restent disponibles dans l'aide."));
  zone.hidden = false;
}

async function demarrer() {
  brancherFenetres();
  let donnees;
  try {
    const [organisations, sectionK, niveaux, meta] = await Promise.all([
      charger("organisations.json"), charger("section-k.json"), charger("national-local.json"), charger("meta.json"),
    ]);
    donnees = { organisations, sectionK, niveaux, meta };
  } catch (erreur) {
    montrerErreur(erreur);
    demarrerRouteur();
    return;
  }

  $("#chargement").hidden = true;
  rendreEtat(donnees.meta);
  rendreLimites(donnees.meta);
  rendreAccueil(donnees);
  initialiserOrganisations(donnees.organisations);
  initialiserFinance(donnees.sectionK, donnees.meta);
  rendreNiveaux(donnees.niveaux);
  demarrerRouteur();
}

demarrer();
