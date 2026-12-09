// olbap — interface du terminal. Tout le texte reçu est affiché avec textContent,
// jamais innerHTML : une note contenant du HTML s'affiche comme du texte.
const COMMANDS = JSON.parse(document.getElementById("commands").textContent);
const input = document.getElementById("cmd");
const list = document.getElementById("suggest");
const out = document.getElementById("out");

const history = JSON.parse(localStorage.getItem("olbap.historique") || "[]");
let hpos = history.length;
let matches = [];
let sel = 0;

function el(tag, cls, text) {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}

// --- suggestions : 3 au maximum, filtrées tant que la commande n'a pas d'espace
function suggest() {
  const v = input.value.toLowerCase();
  matches = v.startsWith("/") && !v.includes(" ")
    ? COMMANDS.filter(c => c.name.startsWith(v)).sort((a, b) => a.name.length - b.name.length).slice(0, 3)
    : [];
  sel = 0;
  drawSuggest();
}

function drawSuggest() {
  list.replaceChildren(...matches.map((c, i) => {
    const li = el("li");
    li.id = "sug" + i;
    li.setAttribute("role", "option");
    li.setAttribute("aria-selected", i === sel);
    li.append(el("b", "", c.usage), "  " + c.help);
    // pointerdown + preventDefault : le champ garde le focus, le clavier du téléphone reste ouvert
    li.addEventListener("pointerdown", e => { e.preventDefault(); pick(i); });
    return li;
  }));
  list.hidden = !matches.length;
  input.setAttribute("aria-expanded", !list.hidden);
  if (matches.length) input.setAttribute("aria-activedescendant", "sug" + sel);
  else input.removeAttribute("aria-activedescendant");
}

function pick(i) {
  const c = matches[i];
  input.value = c.name + " ";
  matches = [];
  drawSuggest();
  input.focus();
  if (!c.usage.includes(" ")) run(c.name);  // commande sans argument (/info) : on l'exécute directement
}

// --- affichage du résultat de la commande en cours (remplace le précédent)
function show(line, data, cls) {
  const items = el("ul");
  for (const it of data.items || []) {
    const li = el("li");
    if (it.title) li.append(el("span", "titre", it.title));
    li.append(it.body);
    items.append(li);
  }
  out.replaceChildren(el("p", "dim", "> " + line), el("p", cls, data.text), items);
}

async function run(line) {
  line = line.trim();
  if (!line) return;
  if (history[history.length - 1] !== line) history.push(line);
  history.splice(0, history.length - 50);
  localStorage.setItem("olbap.historique", JSON.stringify(history));
  hpos = history.length;
  input.value = "";
  suggest();
  show(line, { text: "…" }, "dim");
  try {
    const r = await fetch("api/cmd", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ line }),
    });
    const data = await r.json();
    show(line, data, data.ok ? "ok" : "err");
    if (!data.ok && r.status >= 500) input.value = line;
  } catch {
    // pas de réponse lisible : on ne prétend pas que c'est enregistré, et on rend le texte pour ne pas le perdre
    show(line, { text: "pas de réponse du serveur : rien n'est confirmé. Vérifie avec /i avant de renvoyer." }, "err");
    input.value = line;
  }
}

input.addEventListener("input", suggest);

input.addEventListener("keydown", e => {
  const open = matches.length > 0;
  if (e.key === "Tab" && open) {
    e.preventDefault();
    pick(sel);
  } else if ((e.key === "ArrowDown" || e.key === "ArrowUp") && open) {
    e.preventDefault();
    sel = (sel + (e.key === "ArrowDown" ? 1 : matches.length - 1)) % matches.length;
    drawSuggest();
  } else if (e.key === "ArrowUp" && hpos > 0) {
    e.preventDefault();
    input.value = history[--hpos];  // pas d'événement « input » : les suggestions restent fermées
  } else if (e.key === "ArrowDown" && hpos < history.length) {
    e.preventDefault();
    input.value = history[++hpos] ?? "";
  } else if (e.key === "Escape") {
    if (open) { matches = []; drawSuggest(); }
    else out.replaceChildren();
  }
});

// Entrée passe par l'envoi du formulaire : fiable aussi avec les claviers de téléphone
document.getElementById("prompt").addEventListener("submit", e => {
  e.preventDefault();
  const typed = input.value.trim().toLowerCase();
  if (matches.length && matches[sel].name !== typed) pick(sel);  // « /inf » + Entrée → complète
  else run(input.value);
});
