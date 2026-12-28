// Page d'accueil : les questions proposées, chacune illustrée par un vrai chiffre du graphe.
// Un exemple concret aide à choisir : on reconnaît sa question avant de cliquer.

import { h, $, nombre, pluriel, accentuer } from "./outils.js";

export function rendreAccueil({ organisations, sectionK, niveaux }) {
  const zone = $("#portes");
  const portes = [];

  const exemple = organisations.find((o) => o.siren === "662042449") || organisations[0];
  const [ministere] = exemple.ministeres;
  portes.push({
    fenetre: "organisation",
    question: "À qui s'adresse une organisation, et qui la représente ?",
    exemple: `${exemple.nom} : ${nombre.format(exemple.actions)} ${pluriel(exemple.actions, "action déclarée", "actions déclarées")}` +
      (ministere ? `, surtout auprès du ministère « ${accentuer(ministere[0])} ».` : "."),
    ouvrir: "Choisir une organisation",
  });

  const assurance = sectionK.filter((l) => l.division === "65").length;
  portes.push({
    fenetre: "finance",
    question: "Quelles organisations font partie de la finance ?",
    exemple: `${nombre.format(sectionK.length)} organisations, dont ${nombre.format(assurance)} dans l'assurance.`,
    ouvrir: "Parcourir la liste",
  });



  zone.replaceChildren(...portes.map((p) => h("li", null,
    h("a", { class: p.bientot ? "porte bientot" : "porte", href: `#${p.fenetre}` },
      h("span", { class: "q" }, p.question),
      h("span", { class: "ex" }, p.exemple),
      h("span", { class: "ouvrir" }, p.ouvrir)))));
}
