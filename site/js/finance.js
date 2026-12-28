// Question 3 : quelles organisations font partie de la finance ?
// Deux fenêtres reliées : « Par métier » (répartition, qui sert aussi de filtre) et « Liste des organisations ».

import { h, $, nombre, pluriel, simplifier } from "./outils.js";

const PAGE = 30;
const METIERS = { 64: "Services financiers", 65: "Assurance", 66: "Auxiliaires financiers" };

export function initialiserFinance(lignes, meta) {
  const etat = { division: "", terme: "", limite: PAGE };
  const total = lignes.length;
  const champ = $("#recherche-k");
  const suite = $("#suite-k");
  const effacer = $("#effacer-k");

  const compter = (division) => lignes.filter((l) => l.division === division).length;

  function rendreRepartition() {
    const ligne = (division, libelle, detail, n) => {
      const bouton = h("button", { class: "rep", type: "button", "data-division": division, "aria-pressed": String(etat.division === division) },
        h("span", { class: "lib" }, libelle),
        h("span", { class: "nb" }, nombre.format(n)),
        detail ? h("span", { class: "detail" }, detail) : false,
        h("span", { class: "piste" }, h("span", { class: "barre-p", style: `--p:${n / total}` })));
      bouton.addEventListener("click", () => {
        etat.division = etat.division === division ? "" : division; // un second clic annule le filtre
        etat.limite = PAGE;
        rendre();
      });
      return h("li", null, bouton);
    };
    $("#repartition").replaceChildren(
      ligne("", "Toutes", "Section K : activités financières et d'assurance", total),
      ...Object.entries(METIERS).map(([division, libelle]) =>
        ligne(division, libelle, `Division ${division} : ${meta.divisions[division].toLowerCase()}`, compter(division))));
  }

  function rendre() {
    const terme = simplifier(etat.terme.trim());
    const gardees = lignes.filter((l) =>
      (!etat.division || l.division === etat.division) &&
      (!terme || simplifier(l.nom).includes(terme) || (l.siren || "").includes(terme)));

    rendreRepartition();

    const filtres = [etat.division ? METIERS[etat.division] : "", terme ? `« ${etat.terme.trim()} »` : ""].filter(Boolean);
    $("#compte-k").textContent = filtres.length
      ? `${nombre.format(gardees.length)} ${pluriel(gardees.length, "organisation", "organisations")} sur ${nombre.format(total)} (${filtres.join(", ")})`
      : `${nombre.format(total)} organisations`;
    effacer.hidden = !filtres.length;

    const liste = $("#liste-k");
    if (!gardees.length) {
      liste.replaceChildren(h("li", null, h("span", { class: "vide" }, "Aucune organisation ne correspond. Essayez une partie du nom, ou effacez les filtres.")));
    } else {
      liste.replaceChildren(...gardees.slice(0, etat.limite).map((l) => h("li", null,
        h("span", { class: "nom" }, l.nom, l.siren ? h("span", { class: "siren" }, `SIREN ${l.siren}`) : false),
        h("span", { class: "detail" }, l.naf ? `${l.naf} ${l.libelleNaf || ""}`.trim() : ""))));
    }
    suite.hidden = gardees.length <= etat.limite;
    suite.textContent = `Afficher la suite (${nombre.format(gardees.length - etat.limite)} restantes)`;
  }

  champ.addEventListener("input", () => { etat.terme = champ.value; etat.limite = PAGE; rendre(); });
  suite.addEventListener("click", () => { etat.limite += PAGE; rendre(); });
  effacer.addEventListener("click", () => {
    etat.division = ""; etat.terme = ""; etat.limite = PAGE; champ.value = "";
    rendre();
    champ.focus();
  });
  rendre();
}
