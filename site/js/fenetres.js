// Comportements communs à toutes les fenêtres : « Comment lire » (aide) et « Réduire ».
// Chaque fenêtre a la même barre de titre, donc les mêmes gestes partout.

import { $ } from "./outils.js";

function basculerAide(bouton) {
  const fenetre = bouton.closest(".fenetre");
  const aide = document.getElementById(bouton.getAttribute("aria-controls"));
  if (fenetre.classList.contains("reduite")) reduire(fenetre, false); // l'aide d'une fenêtre réduite la rouvre
  const ouvrir = aide.hidden;
  aide.hidden = !ouvrir;
  bouton.setAttribute("aria-expanded", String(ouvrir));
}

function reduire(fenetre, reduite) {
  const bouton = $("[data-reduire]", fenetre);
  const corps = document.getElementById(bouton.getAttribute("aria-controls"));
  fenetre.classList.toggle("reduite", reduite);
  corps.hidden = reduite;
  bouton.setAttribute("aria-expanded", String(!reduite));
  bouton.textContent = reduite ? "Développer" : "Réduire";
}

export function brancherFenetres() {
  document.addEventListener("click", (e) => {
    const aide = e.target.closest("[data-aide]");
    if (aide) return basculerAide(aide);
    const bouton = e.target.closest("[data-reduire]");
    if (bouton) reduire(bouton.closest(".fenetre"), bouton.getAttribute("aria-expanded") === "true");
  });
}
