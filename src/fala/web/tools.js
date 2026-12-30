/* What every section uses: elements, formats and calls to the server.
 * Ce que toutes les sections utilisent : éléments, formats et appels au serveur. */

const savedLang = localStorage.getItem("fala-lang");
const browserLang = (navigator.language || "en").slice(0, 2) === "fr" ? "fr" : "en";
const lang = savedLang in TEXTS ? savedLang : browserLang;
const text = TEXTS[lang];

const PAGE_ROWS = 12;

const section = document.getElementById("section");
const notice = document.getElementById("notice");
const scanButton = document.getElementById("scan");
const wideScreen = window.matchMedia("(min-width: 1101px)");

/** Fill one message with values, like `Done: {count} items`.
 *  Remplit un message avec des valeurs, comme `Terminé : {count} éléments`. */
function fill(template, values) {
  return template.replace(/\{(\w+)\}/g, (_, key) => values[key] ?? "");
}

/** Build one element; strings are added as text, never as HTML.
 *  Construit un élément ; les textes sont ajoutés en texte, jamais en HTML. */
function build(tag, className = "", ...children) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  element.append(...children);
  return element;
}

/** Build a button with its action.
 *  Construit un bouton avec son action. */
function button(label, onClick, className = "button") {
  const element = build("button", className, label);
  element.type = "button";
  element.addEventListener("click", onClick);
  return element;
}

/** Build a number field with its visible label.
 *  Construit un champ de nombre avec son nom visible. */
function numberField(label, value, onChange, { min = 0, max = "", step = 1 } = {}) {
  const input = build("input", "field field--number");
  Object.assign(input, { type: "number", min, max, step, value });
  input.addEventListener("change", () => onChange(input.checkValidity() ? input.value : ""));
  return build("label", "labelled", label, input);
}

/** Turn bytes into readable units.
 *  Transforme des octets en unités lisibles. */
function formatSize(bytes) {
  const [kilo, mega, giga] = text.units;
  const value = bytes || 0;
  const rounded = (number, digits) => number.toLocaleString(lang, { maximumFractionDigits: digits });
  if (value >= 1024 ** 3) return `${rounded(value / 1024 ** 3, 1)}\u00a0${giga}`;
  if (value >= 1024 ** 2) return `${rounded(value / 1024 ** 2, 0)}\u00a0${mega}`;
  return `${rounded(value / 1024, 0)}\u00a0${kilo}`;
}

/** Write a share, such as 84 %.
 *  Écrit une part, comme 84 %. */
function formatPercent(value) {
  return (value / 100).toLocaleString(lang, { style: "percent", maximumFractionDigits: 0 });
}

/** Say how long ago something happened.
 *  Dit depuis combien de temps une chose est arrivée. */
function formatAge(value) {
  const minutes = Math.round((Date.now() - new Date(value)) / 60000);
  const words = new Intl.RelativeTimeFormat(lang);
  if (minutes < 1) return text.now;
  if (minutes < 60) return words.format(-minutes, "minute");
  if (minutes < 1440) return words.format(-Math.round(minutes / 60), "hour");
  return words.format(-Math.round(minutes / 1440), "day");
}

/** Name a source; apt, npm and pip keep their own name.
 *  Nomme une source ; apt, npm et pip gardent leur nom. */
function sourceName(source) {
  return text.sources[source] ?? source;
}

/** Show one message under the header; errors are red and say so.
 *  Affiche un message sous l'en-tête ; les erreurs sont en rouge. */
function say(message, isError = false) {
  notice.textContent = message;
  notice.classList.toggle("notice--error", isError);
}

/** Build the thin bar that compares sizes.
 *  Construit la fine barre qui compare les tailles. */
function track(percent) {
  const part = build("i");
  part.style.width = `${Math.min(Math.max(percent, 1), 100)}%`;
  return build("span", "track", part);
}

/** Show a risk with a dot and a word, never color alone.
 *  Montre un risque avec une pastille et un mot, jamais la couleur seule. */
function riskTag(risk) {
  return build("span", `risk tone--${risk}`, text.risks[risk]);
}

/** Build the heading of a section: the answer first.
 *  Construit le haut d'une section : la réponse d'abord. */
function heading(title, about) {
  return [build("h1", "", title), build("p", "muted", about)];
}

/* ---------- Server / Serveur ---------- */

/** Keep the token for this tab, then hide it from the address bar.
 *  Garde le jeton pour cet onglet, puis le retire de la barre d'adresse. */
function readToken() {
  const fromUrl = new URLSearchParams(location.search).get("token");
  if (fromUrl) {
    sessionStorage.setItem("fala-token", fromUrl);
    history.replaceState({}, "", "/");
    return fromUrl;
  }
  return sessionStorage.getItem("fala-token") || "";
}

const token = readToken();

/** Call the API with the token and turn errors into readable messages.
 *  Appelle l'API avec le jeton et transforme les erreurs en messages lisibles. */
async function request(path, options = {}) {
  const headers = { "X-Fala-Token": token, "X-Fala-Lang": lang, ...options.headers };
  const response = await fetch(`/api${path}`, { ...options, headers }).catch(() => {
    throw new Error(text.offline);
  });
  if (response.ok) return response;
  if (response.status === 401) throw new Error(text.badToken);
  const { detail } = await response.json().catch(() => ({}));
  throw new Error(typeof detail === "string" ? detail : fill(text.httpError, { status: response.status }));
}

/** Read JSON from the API.
 *  Lit du JSON depuis l'API. */
async function api(path, options) {
  return (await request(path, options)).json();
}

/** Ask for a job state every second until it finishes.
 *  Demande l'état d'une tâche chaque seconde, jusqu'à la fin. */
async function waitForJob(path) {
  while (true) {
    const job = await api(path);
    if (job.status === "done") return job;
    if (job.status === "error") throw new Error(fill(text.failed, { message: job.message }));
    await new Promise((resolve) => setTimeout(resolve, 1000));
  }
}

let cardsRequest = null;

/** Load the cards once; they do not change while the server runs.
 *  Charge les fiches une fois ; elles ne changent pas pendant que le serveur tourne. */
function loadCards() {
  cardsRequest ??= api("/cards").catch((error) => {
    cardsRequest = null;
    throw error;
  });
  return cardsRequest;
}

/** Download a report made by the local server.
 *  Télécharge un rapport produit par le serveur local. */
async function download(path, filename) {
  try {
    const response = await request(path);
    const link = build("a");
    link.href = URL.createObjectURL(await response.blob());
    link.download = filename;
    link.click();
    URL.revokeObjectURL(link.href);
  } catch (error) {
    say(error.message, true);
  }
}
