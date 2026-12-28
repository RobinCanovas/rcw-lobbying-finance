// État des données (visible partout) et limites affichées dans la page d'aide.
// Dire d'où viennent les chiffres et à quelle date : c'est ce qui permet de leur faire confiance, ou pas.

import { $, $$, nombre } from "./outils.js";

const dateLongue = (iso) => new Date(iso).toLocaleDateString("fr-FR", { day: "numeric", month: "long", year: "numeric" });

export function rendreEtat(meta) {
  const texte = `Instantané du ${dateLongue(meta.genere)} : ${nombre.format(meta.actions)} actions affichées, ` +
    `sur ${nombre.format(meta.actions_graphe)} dans le graphe. Démonstration : pas encore de requête en direct.`;
  for (const zone of $$("[data-etat]")) zone.textContent = texte;
}

export function rendreLimites(meta) {
  const hors = meta.actions_graphe - meta.actions;
  $("#hors-siren").textContent = hors > 0
    ? `${nombre.format(hors)} actions d'organisations identifiées autrement (numéro RNA ou numéro HATVP) ne sont pas affichées.`
    : "toutes les actions du graphe y figurent.";
  $("#mode").textContent =
    `Cette version est une démonstration : les résultats sont des instantanés calculés le ${dateLongue(meta.genere)} ` +
    "sur le graphe du dépôt, après inférence. Le site n'interroge pas encore GraphDB en direct.";
}
