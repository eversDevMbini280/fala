// Page logic: read the token, ask the API, draw the list.
// Logique de la page : lire le jeton, interroger l'API, dessiner la liste.

const TEXTS = {
  fr: {
    tagline: "Comprends ton disque avant de le nettoyer",
    scan: "Lancer un scan",
    search: "Rechercher…",
    searchLabel: "Rechercher un élément",
    running: "Scan en cours…",
    done: "Terminé : {count} éléments",
    failed: "Erreur : {message}",
    empty: "Lance un scan pour commencer.",
    risk: "à évaluer",
    badToken: "Jeton invalide. Relance fala serve et rouvre l'URL complète.",
    httpError: "Erreur {status}",
  },
  en: {
    tagline: "Understand your disk before you clean it",
    scan: "Run a scan",
    search: "Search…",
    searchLabel: "Search an item",
    running: "Scanning…",
    done: "Done: {count} items",
    failed: "Error: {message}",
    empty: "Run a scan to get started.",
    risk: "to review",
    badToken: "Invalid token. Run fala serve again and open the full URL.",
    httpError: "Error {status}",
  },
};

const lang = (navigator.language || "en").slice(0, 2) === "fr" ? "fr" : "en";
const text = TEXTS[lang];

const list = document.getElementById("liste");
const state = document.getElementById("etat");
const search = document.getElementById("q");
const scanButton = document.getElementById("scan");

/** Fill one message with values, like `Done: {count} items`.
 *  Remplit un message avec des valeurs, comme `Terminé : {count} éléments`. */
function fill(template, values) {
  return template.replace(/\{(\w+)\}/g, (_, key) => values[key] ?? "");
}

/** Translate the static parts of the page.
 *  Traduit les parties fixes de la page. */
function translatePage() {
  document.documentElement.lang = lang;
  document.title = "Fala";
  document.querySelector(".tagline").textContent = text.tagline;
  scanButton.textContent = text.scan;
  search.placeholder = text.search;
  search.setAttribute("aria-label", text.searchLabel);
}

/** Keep the token for this tab, then hide it from the address bar.
 *  Garde le jeton pour cet onglet, puis le retire de la barre d'adresse. */
function readToken() {
  const params = new URLSearchParams(location.search);
  const fromUrl = params.get("token");
  if (fromUrl) {
    sessionStorage.setItem("fala-token", fromUrl);
    history.replaceState({}, "", "/");
    return fromUrl;
  }
  return sessionStorage.getItem("fala-token");
}

const token = readToken();

/** Call the API with the token and turn errors into readable messages.
 *  Appelle l'API avec le jeton et transforme les erreurs en messages lisibles. */
async function api(path, options = {}) {
  const response = await fetch(`/api${path}`, {
    ...options,
    headers: {
      "X-Fala-Token": token,
      "X-Fala-Lang": lang,
      ...(options.headers || {}),
    },
  });
  if (!response.ok) {
    if (response.status === 401) throw new Error(text.badToken);
    throw new Error(fill(text.httpError, { status: response.status }));
  }
  return response.json();
}

/** Show a line of text under the toolbar.
 *  Affiche une ligne de texte sous la barre d'outils. */
function showState(message, kind = "") {
  state.textContent = message;
  state.className = kind ? `state state--${kind}` : "state";
}

/** Turn bytes into readable units.
 *  Transforme des octets en unités lisibles. */
function formatSize(bytes) {
  const value = bytes || 0;
  const gb = Math.round(value / 1024 ** 2);
  if (value >= 1024 ** 3) return `${(value / 1024 ** 3).toFixed(1)} Go`;
  if (value >= 1024 ** 2) return `${gb} Mo`;
  return `${Math.round(value / 1024)} Ko`;
}

/** Build one card for an item, using text only.
 *  Construit une carte pour un élément, en texte seulement. */
function renderItem(item) {
  const row = document.createElement("li");
  row.className = "card";

  const name = document.createElement("span");
  name.className = "card__name";
  name.textContent = item.name;

  const source = document.createElement("span");
  source.className = "badge";
  source.textContent = item.source;

  const risk = document.createElement("span");
  risk.className = "risk";
  risk.textContent = text.risk;

  const size = document.createElement("span");
  size.className = "card__size";
  size.textContent = formatSize(item.size);

  row.append(name, source, risk, size);
  return row;
}

/** Replace the list with the given items, or an empty state.
 *  Remplace la liste par les éléments reçus, ou par un état vide. */
function renderItems(items) {
  if (items.length === 0) {
    const empty = document.createElement("li");
    empty.className = "empty";
    empty.textContent = text.empty;
    list.replaceChildren(empty);
    return;
  }
  const fragment = document.createDocumentFragment();
  for (const item of items.slice(0, 100)) {
    fragment.appendChild(renderItem(item));
  }
  list.replaceChildren(fragment);
}

/** Load the items that match the search field.
 *  Charge les éléments qui correspondent à la recherche. */
async function refresh() {
  try {
    const items = await api(`/items?q=${encodeURIComponent(search.value)}`);
    renderItems(items);
  } catch (error) {
    showState(error.message, "error");
  }
}

/** Ask the server for a scan state until it finishes.
 *  Demande l'état du scan au serveur jusqu'à la fin. */
function waitForScan(jobId) {
  return new Promise((resolve) => {
    const timer = setInterval(async () => {
      try {
        const job = await api(`/scans/${jobId}`);
        if (job.status === "running") return;
        clearInterval(timer);
        if (job.status === "done") {
          showState(fill(text.done, { count: job.found }), "done");
          await refresh();
        } else {
          showState(fill(text.failed, { message: job.message }), "error");
        }
        resolve();
      } catch (error) {
        clearInterval(timer);
        showState(error.message, "error");
        resolve();
      }
    }, 1000);
  });
}

/** Start a scan and follow its progress.
 *  Lance un scan et suit son avancement. */
async function runScan() {
  scanButton.disabled = true;
  showState(text.running, "");
  try {
    const started = await api("/scans", { method: "POST" });
    await waitForScan(started.job_id);
  } catch (error) {
    showState(error.message, "error");
  } finally {
    scanButton.disabled = false;
  }
}

translatePage();
scanButton.addEventListener("click", runScan);
search.addEventListener("input", refresh);
refresh();
