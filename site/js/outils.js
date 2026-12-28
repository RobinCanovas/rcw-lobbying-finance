// Petits outils partagés par toutes les fenêtres : création d'éléments, nombres en français,
// recherche sans accents, chargement des données.

export const nombre = new Intl.NumberFormat("fr-FR");
export const pluriel = (n, un, plusieurs) => (n > 1 ? plusieurs : un);
export const accentuer = (s) => s.replace(/^Economie/, "Économie").replace(/^Education/, "Éducation");
export const simplifier = (s) => s.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
export const $ = (sel, racine = document) => racine.querySelector(sel);
export const $$ = (sel, racine = document) => [...racine.querySelectorAll(sel)];

// h("p", { class: "note" }, "texte", autreElement) : crée un élément ; ignore false et null.
export function h(tag, attrs, ...enfants) {
  const el = document.createElement(tag);
  for (const [cle, valeur] of Object.entries(attrs || {})) {
    if (valeur === false || valeur == null) continue;
    if (cle === "class") el.className = valeur;
    else if (cle === "style") el.setAttribute("style", valeur);
    else el.setAttribute(cle, valeur === true ? "" : valeur);
  }
  for (const e of enfants.flat()) {
    if (e === false || e == null) continue;
    el.append(e instanceof Node ? e : document.createTextNode(e));
  }
  return el;
}

export const charger = (fichier) =>
  fetch(`data/${fichier}`).then((r) => {
    if (!r.ok) throw new Error(`Données introuvables : ${fichier}`);
    return r.json();
  });

// Message lu à voix haute par les lecteurs d'écran, sans déplacer le focus.
export function annoncer(message) {
  const zone = $("#annonce");
  if (!zone) return;
  zone.textContent = "";
  requestAnimationFrame(() => { zone.textContent = message; });
}
