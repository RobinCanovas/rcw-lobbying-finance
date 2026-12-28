// Navigation entre les fenêtres de questions : une seule est visible à la fois.
// L'adresse (#organisation, #finance…) suit la fenêtre ouverte : le bouton « précédent »
// du navigateur fonctionne et chaque fenêtre peut être partagée par son lien.

import { $, $$ } from "./outils.js";

const PAR_DEFAUT = "accueil";
let panneaux = new Map();
let actuel = "";

export function demarrerRouteur() {
  panneaux = new Map($$("main [data-panneau]").map((p) => [p.dataset.panneau, p]));
  let premier = true;

  function afficher() {
    const demande = location.hash.slice(1);
    // Sans ancre (retour au début de l'historique), on revient à l'accueil. Une ancre qui n'est pas
    // une fenêtre (le lien d'évitement, par exemple) laisse l'écran tel quel.
    if (panneaux.has(demande)) actuel = demande;
    else if (!demande || !actuel) actuel = PAR_DEFAUT;

    for (const [nom, panneau] of panneaux) panneau.hidden = nom !== actuel;
    for (const lien of $$("a[data-lien-panneau]")) {
      if (lien.dataset.lienPanneau === actuel) lien.setAttribute("aria-current", "page");
      else lien.removeAttribute("aria-current");
    }
    actualiserTitre();

    if (!premier) {
      // Le focus passe au titre de la nouvelle fenêtre : un lecteur d'écran l'annonce, le clavier repart d'ici.
      window.scrollTo(0, 0);
      const titre = $("h2", panneaux.get(actuel));
      titre.setAttribute("tabindex", "-1");
      titre.focus({ preventScroll: true });
    }
    premier = false;
  }

  addEventListener("hashchange", afficher);
  afficher();
}

export function actualiserTitre() {
  const panneau = panneaux.get(actuel);
  if (!panneau) return;
  const titre = $("h2", panneau).textContent.replace(/\s+/g, " ").trim();
  document.title = `${titre} · Lobbying et finance`;
}

export const fenetreOuverte = () => actuel;
