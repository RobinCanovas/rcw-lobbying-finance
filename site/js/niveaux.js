// Question 5 : les décisions visées sont-elles nationales ou locales ?
// Une seule fenêtre, deux lectures : en nombre d'actions, ou en part des actions classées.

import { h, $, $$, nombre, pluriel } from "./outils.js";

export function rendreNiveaux(lignes) {
  const parDecision = new Map();
  for (const [decision, niveau, n] of lignes) {
    const entree = parDecision.get(decision) || { National: 0, Local: 0 };
    entree[niveau] = n;
    parDecision.set(decision, entree);
  }
  const ordre = [...parDecision].sort((a, b) => (b[1].National + b[1].Local) - (a[1].National + a[1].Local));
  const maximum = Math.max(...ordre.map(([, v]) => v.National + v.Local));
  let mode = "nombre";

  // Le constat est écrit avec la première ligne du tableau : une phrase vaut mieux qu'un graphique non lu.
  const [premiere, valeurs] = ordre[0];
  $("#constat").replaceChildren(
    "Pour la catégorie la plus fréquente, ", h("mark", null, premiere.toLowerCase()), " : ",
    h("mark", null, `${nombre.format(valeurs.National)} ${pluriel(valeurs.National, "action vise", "actions visent")} le national`),
    `, contre ${nombre.format(valeurs.Local)} pour le local.`);

  const part = (v, total) => {
    const p = (100 * v) / total;
    return v > 0 && p < 1 ? "moins de 1 %" : `${nombre.format(Math.round(p))} %`;
  };

  function rendre() {
    $("#niveaux").replaceChildren(...ordre.map(([decision, v]) => {
      const total = v.National + v.Local;
      const echelle = mode === "nombre" ? maximum : total;
      const texte = mode === "nombre"
        ? `${nombre.format(v.National)} ${pluriel(v.National, "nationale", "nationales")}, ${nombre.format(v.Local)} ${pluriel(v.Local, "locale", "locales")}`
        : `${part(v.National, total)} nationales, ${part(v.Local, total)} locales (sur ${nombre.format(total)} ${pluriel(total, "action classée", "actions classées")})`;
      return h("li", null,
        h("span", { class: "lib" }, decision),
        h("span", { class: "empile", role: "img", "aria-label": texte },
          h("span", { class: "seg-nat", style: `--p:${v.National / echelle}` }),
          v.Local ? h("span", { class: "seg-loc", style: `--p:${v.Local / echelle}` }) : false),
        h("span", { class: "chiffres" }, texte));
    }));
  }

  for (const puce of $$("[data-mode]")) {
    puce.addEventListener("click", () => {
      mode = puce.dataset.mode;
      for (const p of $$("[data-mode]")) p.setAttribute("aria-pressed", String(p === puce));
      rendre();
    });
  }
  rendre();
}
