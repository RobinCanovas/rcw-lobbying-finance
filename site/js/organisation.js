// Question 1 et 2 : à qui s'adresse une organisation, et par qui est-elle représentée ?
// Trois fenêtres : « En bref » (phrases écrites à partir des chiffres), « Qui elle vise » (ministères,
// décisions) et « Qui la représente » (fédérations, déclarées ou déduites par l'ontologie).

import { h, $, $$, nombre, pluriel, accentuer, simplifier, annoncer } from "./outils.js";
import { actualiserTitre } from "./routeur.js";

const SIREN_PAR_DEFAUT = "662042449"; // BNP Paribas
const SIREN_EXEMPLES = ["662042449", "493455042", "450527916", "434987582"]; // BNP, BPCE, Covéa, Fédération bancaire française
const FEDERATIONS_VISIBLES = 6;

// Les ex æquo sont départagés par ordre alphabétique : l'affichage ne dépend pas de l'ordre du fichier.
const parNombre = (a, b) => b[1] - a[1] || a[0].localeCompare(b[0], "fr");

export function initialiserOrganisations(organisations) {
  for (const o of organisations) {
    o.ministeres.sort(parNombre);
    o.decisions.sort(parNombre);
    o.categories.sort(parNombre);
  }
  const parSiren = new Map(organisations.map((o) => [o.siren, o]));
  const demande = new URLSearchParams(location.search).get("org");
  let courante = parSiren.get(demande) || parSiren.get(SIREN_PAR_DEFAUT) || organisations[0];

  const dialogue = $("#selecteur");
  const champ = $("#recherche-org");
  const declencheurs = [$("#choix-org"), $("#changer-org")];

  function afficher(o, annonce = false) {
    courante = o;
    $("#choix-org").textContent = o.nom;
    $("#choix-org").setAttribute("aria-label", `${o.nom}, changer d'organisation`);
    actualiserTitre();
    try { // l'adresse garde l'organisation choisie pour pouvoir la partager ; sans effet si le navigateur refuse
      const url = new URL(location.href);
      url.searchParams.set("org", o.siren);
      history.replaceState(null, "", url);
    } catch (erreur) { /* adresse inchangée */ }
    rendreResume(o);
    rendreVise(o);
    rendreRepresentants(o);
    $("#retour-copie").textContent = "";
    for (const puce of $$("#exemples .puce")) puce.setAttribute("aria-pressed", String(puce.dataset.siren === o.siren));
    if (annonce) annoncer(`Organisation affichée : ${o.nom}, ${o.actions} ${pluriel(o.actions, "action", "actions")}.`);
  }

  // Choix rapide : quelques organisations connues, pour comprendre la page sans rien taper.
  $("#exemples").replaceChildren(...SIREN_EXEMPLES.filter((s) => parSiren.has(s)).map((siren) => {
    const o = parSiren.get(siren);
    const puce = h("button", { class: "puce", type: "button", "data-siren": siren, "aria-pressed": "false" }, o.nom);
    puce.addEventListener("click", () => afficher(o, true));
    return h("li", null, puce);
  }));

  function remplirListe() {
    const terme = simplifier(champ.value.trim());
    const trouvees = organisations.filter((o) => simplifier(o.nom).includes(terme) || o.siren.includes(terme));
    $("#compte-org").textContent = terme
      ? `${nombre.format(trouvees.length)} ${pluriel(trouvees.length, "résultat", "résultats")}`
      : `${nombre.format(organisations.length)} organisations ayant déclaré au moins une action, les plus actives d'abord`;
    if (!trouvees.length) {
      $("#liste-org").replaceChildren(h("li", { class: "vide-liste" },
        h("p", { class: "vide" }, "Aucune organisation ne correspond. Essayez une partie du nom, sans accent, ou un numéro SIREN.")));
      return;
    }
    $("#liste-org").replaceChildren(...trouvees.map((o) => {
      const b = h("button", { type: "button", "aria-current": o === courante ? "true" : false },
        h("span", { class: "nom" }, o.nom),
        h("span", { class: "nb" }, `${nombre.format(o.actions)} ${pluriel(o.actions, "action", "actions")}`));
      b.addEventListener("click", () => { afficher(o, true); dialogue.close(); });
      return h("li", null, b);
    }));
  }

  for (const bouton of declencheurs) {
    bouton.addEventListener("click", () => { champ.value = ""; remplirListe(); dialogue.showModal(); champ.focus(); });
  }
  champ.addEventListener("input", remplirListe);
  // Dans un champ de recherche, Échap efface d'abord le texte : ici il doit simplement fermer la fenêtre.
  champ.addEventListener("keydown", (e) => { if (e.key === "Escape") { e.preventDefault(); dialogue.close(); } });
  dialogue.addEventListener("click", (e) => { if (e.target === dialogue) dialogue.close(); });

  $("#copier-lien").addEventListener("click", async () => {
    const url = new URL(location.href);
    url.searchParams.set("org", courante.siren);
    url.hash = "organisation";
    const retour = $("#retour-copie");
    try {
      await navigator.clipboard.writeText(url.href);
      retour.textContent = "Lien copié.";
    } catch (erreur) {
      retour.textContent = "Copie impossible ici : copiez l'adresse affichée par le navigateur.";
    }
  });

  afficher(courante);
}

function rendreResume(o) {
  const directes = o.federations.filter((f) => f.lien === "directe").length;
  const indirectes = o.federations.length - directes;
  const phrases = [
    h("p", null, "En 2024 et 2025, ", h("strong", null, o.nom), " a déclaré ",
      h("mark", null, `${nombre.format(o.actions)} ${pluriel(o.actions, "action", "actions")}`),
      " sur le thème « banques, assurances, secteur financier »."),
  ];
  const [ministere] = o.ministeres;
  const [decision] = o.decisions;
  if (ministere) {
    phrases.push(h("p", null, "Le ministère le plus visé est ", h("mark", null, accentuer(ministere[0])),
      ` (${nombre.format(ministere[1])} ${pluriel(ministere[1], "action", "actions")} sur ${nombre.format(o.actions)}).`));
  } else {
    phrases.push(h("p", null, "Aucune de ces actions ne vise un ministère en particulier."));
  }
  if (decision) {
    phrases.push(h("p", null, "Elles concernent le plus souvent : ", h("mark", null, decision[0].toLowerCase()), "."));
  }
  phrases.push(h("p", null, o.federations.length
    ? ["Elle est rattachée à ", h("mark", null, `${o.federations.length} ${pluriel(o.federations.length, "organisation", "organisations")}`),
       ` (${directes} déclarée${directes > 1 ? "s" : ""} par elle, ${indirectes} déduite${indirectes > 1 ? "s" : ""}).`]
    : "Aucune fédération ni aucun groupement n'est déclaré pour elle."));
  $("#resume").replaceChildren(...phrases);
}

function barres(lignes, total, formater = (s) => s) {
  return h("ul", { class: "barres" }, lignes.map(([libelle, n]) =>
    h("li", null,
      h("span", { class: "lib" }, formater(libelle)),
      h("span", { class: "nb" }, `${nombre.format(n)} ${pluriel(n, "action", "actions")}`),
      h("span", { class: "piste" }, h("span", { class: "barre-p", style: `--p:${Math.min(1, n / total)}` })))));
}

function rendreVise(o) {
  const morceaux = [
    h("h4", { class: "mini-titre" }, "Ministères"),
    o.ministeres.length
      ? barres(o.ministeres, o.actions, accentuer)
      : h("p", { class: "vide" }, "Aucune action ne vise un ministère précis."),
    h("h4", { class: "mini-titre" }, "Décisions concernées"),
    o.decisions.length ? barres(o.decisions, o.actions) : h("p", { class: "vide" }, "Aucune décision indiquée."),
    h("p", { class: "note" }, `Total de cette organisation : ${nombre.format(o.actions)} ${pluriel(o.actions, "action", "actions")}.`),
  ];
  if (o.categories.length) {
    morceaux.push(h("details", null,
      h("summary", null, "Détail des responsables visés"),
      h("ul", null, o.categories.map(([libelle, n]) => h("li", null, `${libelle} : ${n} ${pluriel(n, "action", "actions")}`)))));
  }
  $("#vise").replaceChildren(...morceaux);
}

function groupeFederations(titre, aide, liste, deduit) {
  const triees = [...liste].sort((a, b) => a.nom.localeCompare(b.nom, "fr"));
  const ligne = (f) => h("li", null, f.nom, f.siren ? h("span", { class: "siren" }, `SIREN ${f.siren}`) : false);
  const ul = h("ul", { class: deduit ? "liens liens-deduits" : "liens" }, triees.slice(0, FEDERATIONS_VISIBLES).map(ligne));
  const groupe = h("div", { class: "groupe" },
    h("h4", { class: "groupe-titre" }, `${titre} (${liste.length})`),
    h("p", { class: "groupe-aide" }, aide), ul);
  const reste = triees.slice(FEDERATIONS_VISIBLES).map(ligne);
  if (reste.length) {
    // Un même bouton ouvre et referme la suite : l'utilisateur garde la main sur la longueur de la page.
    const bouton = h("button", { class: "bouton", type: "button", "aria-expanded": "false" }, `Voir les ${reste.length} autres`);
    bouton.addEventListener("click", () => {
      const ouvrir = bouton.getAttribute("aria-expanded") === "false";
      if (ouvrir) ul.append(...reste); else reste.forEach((li) => li.remove());
      bouton.setAttribute("aria-expanded", String(ouvrir));
      bouton.textContent = ouvrir ? "Voir moins" : `Voir les ${reste.length} autres`;
    });
    groupe.append(bouton);
  }
  return groupe;
}

function rendreRepresentants(o) {
  const zone = $("#represente");
  if (!o.federations.length) {
    zone.replaceChildren(h("p", { class: "vide" }, "Aucune fédération ni aucun groupement n'est déclaré pour cette organisation."));
    return;
  }
  const directes = o.federations.filter((f) => f.lien === "directe");
  const indirectes = o.federations.filter((f) => f.lien === "indirecte");
  const morceaux = [];
  if (directes.length) morceaux.push(groupeFederations("Déclarées par elle", "Elle indique elle-même en être membre.", directes, false));
  if (indirectes.length) morceaux.push(groupeFederations("Déduites", "Elle est membre d'une organisation qui est elle-même membre de celle-ci.", indirectes, true));
  zone.replaceChildren(...morceaux);
}
