// Page logic: read the token, ask the API, draw the list.
// Logique de la page : lire le jeton, interroger l'API, dessiner la liste.

const TEXTS = {
  fr: {
    tagline: "Comprends ton disque avant de le nettoyer",
    browserLink: "Ouvrir dans le navigateur",
    scan: "Lancer un scan",
    top: "Top CPU",
    cool: "Calmer le PC",
    timeline: "Chronologie",
    report: "Rapport",
    html: "Télécharger HTML",
    csv: "Télécharger CSV",
    duplicates: "Doublons",
    duplicatesAbout: "Fichiers personnels au contenu identique, à partir de 1 Mo. Rien n'est supprimé.",
    duplicatesRunning: "Comparaison des fichiers en cours, cela peut durer…",
    duplicatesDone: "{count} groupes · les copies occupent {size}",
    duplicatesHeaders: ["Groupe", "Taille", "Fichier"],
    find: "Filtrer",
    search: "Rechercher…",
    searchLabel: "Rechercher un élément",
    running: "Scan en cours…",
    done: "Terminé : {count} éléments",
    failed: "Erreur : {message}",
    empty: "Lance un scan pour commencer.",
    risks: { vert: "se recrée", orange: "à vérifier", rouge: "à garder", inconnu: "à évaluer" },
    itemHeaders: ["Nom", "Source", "Catégorie", "Version", "Taille", "Risque"],
    cpuHeaders: ["Processus", "PID", "CPU"],
    unidentified: "Non identifié",
    without: "Si tu l'enlèves : ",
    check: "À vérifier : ",
    commands: "Commandes propres (Fala ne les lance pas) :",
    explain: "Expliquer {name}",
    close: "Fermer",
    badToken: "Jeton invalide. Relance fala serve et rouvre l'URL complète.",
    httpError: "Erreur {status}",
  },
  en: {
    tagline: "Understand your disk before you clean it",
    browserLink: "Open in the browser",
    scan: "Run a scan",
    top: "Top CPU",
    cool: "Cool the PC",
    timeline: "Timeline",
    report: "Report",
    html: "Download HTML",
    csv: "Download CSV",
    duplicates: "Duplicates",
    duplicatesAbout: "Personal files with identical content, from 1 MB. Nothing is deleted.",
    duplicatesRunning: "Comparing files, this can take a while…",
    duplicatesDone: "{count} groups · copies take {size}",
    duplicatesHeaders: ["Group", "Size", "File"],
    find: "Filter",
    search: "Search…",
    searchLabel: "Search an item",
    running: "Scanning…",
    done: "Done: {count} items",
    failed: "Error: {message}",
    empty: "Run a scan to get started.",
    risks: { vert: "can come back", orange: "check first", rouge: "keep", inconnu: "to review" },
    itemHeaders: ["Name", "Source", "Category", "Version", "Size", "Risk"],
    cpuHeaders: ["Process", "PID", "CPU"],
    unidentified: "Unidentified",
    without: "Without it: ",
    check: "Check: ",
    commands: "Clean commands (Fala does not run them):",
    explain: "Explain {name}",
    close: "Close",
    badToken: "Invalid token. Run fala serve again and open the full URL.",
    httpError: "Error {status}",
  },
};

const lang = (navigator.language || "en").slice(0, 2) === "fr" ? "fr" : "en";
const text = TEXTS[lang];

const tablePanel = document.getElementById("table-panel");
const tableTitle = document.getElementById("table-title");
const tableDescription = document.getElementById("table-description");
const tableSearch = document.getElementById("table-search");
const tableCount = document.getElementById("table-count");
const tableHead = document.getElementById("table-head");
const tableBody = document.getElementById("table-body");
const state = document.getElementById("etat");
const search = document.getElementById("q");
const scanButton = document.getElementById("scan");
const topButton = document.getElementById("top");
const coolButton = document.getElementById("cool");
const browserLink = document.getElementById("browser-link");
const reportButton = document.getElementById("report");
const htmlButton = document.getElementById("export-html");
const csvButton = document.getElementById("export-csv");
const navigationButtons = [...document.querySelectorAll(".nav-button")];
const findButton = document.getElementById("find");
const large = document.getElementById("large");
const category = document.getElementById("category");
const cardDialog = document.getElementById("card");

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
  browserLink.textContent = text.browserLink;
  browserLink.href = "/";
  scanButton.textContent = text.scan;
  topButton.textContent = text.top;
  coolButton.textContent = text.cool;
  reportButton.textContent = text.report;
  htmlButton.textContent = text.html;
  csvButton.textContent = text.csv;
  navigationButtons.forEach((button) => {
    const key = button.dataset.view;
    if (key === "timeline") button.firstChild.textContent = `${text.timeline} `;
    if (key === "duplicates") button.firstChild.textContent = `${text.duplicates} `;
  });
  findButton.textContent = text.find;
  document.getElementById("card-close").textContent = text.close;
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

/** Format an ISO date for the selected language.
 *  Formate une date ISO dans la langue choisie. */
function formatDate(value) {
  return value ? new Date(value).toLocaleDateString(lang) : "—";
}

const SOURCE_STYLES = {
  apt: { label: "APT", color: "green", view: "all" },
  developer: { label: "Outils / frameworks", color: "blue", view: "all" },
  snap: { label: "Snap", color: "red", view: "all" },
  npm: { label: "npm", color: "yellow", view: "all" },
  pip: { label: "pip", color: "orange", view: "all" },
  flatpak: { label: "Flatpak", color: "violet", view: "all" },
  docker: { label: "Docker", color: "slate", view: "all" },
  home: { label: "Dossier personnel", color: "blue", view: "personal" },
  trash: { label: "Corbeille", color: "dark", view: "trash" },
  system: { label: "/opt, /usr/local, /var", color: "cyan", view: "all" },
  unidentified: { label: text.unidentified, color: "gray", view: "all" },
};

/** Render the stacked source bar and its legend.
 *  Affiche la barre empilée par source et sa légende. */
function renderSourceBreakdown(sources, total) {
  const bar = document.getElementById("source-bar");
  const legend = document.getElementById("source-legend");
  bar.replaceChildren();
  legend.replaceChildren();
  const values = new Map(sources.map((source) => [source.source, source]));
  const allSources = Object.keys(SOURCE_STYLES).map((source) => ({
    source,
    count: values.get(source)?.count || 0,
    size: values.get(source)?.size || 0,
  }));
  for (const source of allSources) {
    const style = SOURCE_STYLES[source.source];
    const segment = document.createElement("button");
    segment.className = `source-segment source-segment--${style.color}`;
    segment.style.width = source.size ? `${Math.max((source.size / total) * 100, 1)}%` : "0";
    segment.title = `${style.label} · ${formatSize(source.size)}`;
    segment.addEventListener("click", () => showSection(style.view));
    bar.appendChild(segment);

    const entry = document.createElement("button");
    entry.className = `legend-entry legend-entry--${style.color}`;
    entry.addEventListener("click", () => showSection(style.view));
    const marker = document.createElement("i");
    marker.className = "legend-marker";
    const label = document.createElement("span");
    label.textContent = style.label;
    const value = document.createElement("strong");
    value.textContent = `${formatSize(source.size)} · ${source.count} éléments`;
    entry.append(marker, label, value);
    legend.appendChild(entry);
  }
}

/** Load the facts displayed in the audit header.
 *  Charge les informations affichées dans l'en-tête de l'audit. */
async function loadSystemFacts() {
  try {
    const facts = await api("/system");
    document.getElementById("fact-system").textContent = facts.system;
    document.getElementById("fact-installed").textContent = formatDate(facts.installed_at);
    document.getElementById("fact-generated").textContent = new Date(facts.generated_at).toLocaleString(lang);
    document.getElementById("fact-disk").textContent = `${formatSize(facts.disk_used)} utilisés sur ${formatSize(facts.disk_total)} · ${formatSize(facts.disk_free)} libres`;
    document.getElementById("fact-trash").textContent = `${formatSize(facts.trash_size)} · ${facts.trash_count} éléments`;
    const report = await api("/report");
    renderSourceBreakdown(report.sources, report.total_size || 1);
    setNavCount("summary", report.sources.length);
    setNavCount("all", report.total_items);
    setNavCount("largest", Math.min(report.total_items, 100));
    const timeline = await api("/timeline");
    setNavCount("timeline", timeline.length);
  } catch (error) {
    showState(error.message, "error");
  }
}

function setNavCount(view, count) {
  const button = navigationButtons.find((entry) => entry.dataset.view === view);
  if (button) button.querySelector("b").textContent = count;
}

/** Show a risk with a colored dot and a word, never color alone.
 *  Montre un risque avec une pastille et un mot, jamais la couleur seule. */
function markRisk(element, risk) {
  element.className = `risk risk--${risk}`;
  element.textContent = text.risks[risk];
}

/** Open the card that explains one item.
 *  Ouvre la fiche qui explique un élément. */
function openCard(name, card) {
  document.getElementById("card-name").textContent = name;
  document.getElementById("card-title").textContent = card.title;
  markRisk(document.getElementById("card-risk"), card.risk);
  document.getElementById("card-what").textContent = card.what;
  document.getElementById("card-without").textContent = text.without + card.without;
  document.getElementById("card-check").textContent = text.check + card.check;
  document.getElementById("card-commands-title").textContent = card.commands.length ? text.commands : "";
  document.getElementById("card-commands").textContent = card.commands.join("\n");
  cardDialog.showModal();
}

/** Build the risk cell: a button when a card explains the item.
 *  Construit la case du risque : un bouton quand une fiche explique l'élément. */
function riskCell(item, cards) {
  const card = cards[item.card];
  const cell = document.createElement(card ? "button" : "span");
  markRisk(cell, card ? card.risk : "inconnu");
  if (card) {
    cell.type = "button";
    cell.title = fill(text.explain, { name: item.name });
    cell.addEventListener("click", () => openCard(item.name, card));
  }
  return cell;
}

let cardsRequest = null;

/** Replace the table with the given items, each with its risk.
 *  Remplace le tableau par les éléments reçus, chacun avec son risque. */
async function renderItems(items) {
  cardsRequest ??= api("/cards");
  const cards = await cardsRequest;
  renderTable(items.map((item) => {
    const known = item.source !== "unidentified";
    return [known ? item.name : text.unidentified, known ? item.source : "—", known ? item.category : "—", item.version || "—", formatSize(item.size), riskCell(item, cards)];
  }), text.itemHeaders);
}

/** Render one colored report table.
 *  Affiche un tableau de rapport coloré. */
function renderTable(rows, headers) {
  tableHead.replaceChildren();
  tableBody.replaceChildren();
  headers.forEach((header) => {
    const cell = document.createElement("th");
    cell.textContent = header;
    tableHead.appendChild(cell);
  });
  rows.slice(0, 500).forEach((values) => {
    const row = document.createElement("tr");
    values.forEach((value) => {
      const cell = document.createElement("td");
      if (value instanceof Node) cell.appendChild(value);
      else cell.textContent = value == null ? "—" : String(value);
      row.appendChild(cell);
    });
    tableBody.appendChild(row);
  });
  tableCount.textContent = `${rows.length} lignes`;
  if (!rows.length) {
    const row = document.createElement("tr");
    const cell = document.createElement("td");
    cell.colSpan = headers.length;
    cell.textContent = text.empty;
    row.appendChild(cell);
    tableBody.appendChild(row);
  }
}

function setTable(view, title, description) {
  tablePanel.className = `table-panel table-panel--${view}`;
  tableTitle.textContent = title;
  tableDescription.textContent = description;
}

tableSearch.addEventListener("input", () => {
  const query = tableSearch.value.toLowerCase();
  [...tableBody.rows].forEach((row) => {
    row.hidden = query && !row.textContent.toLowerCase().includes(query);
  });
});

/** Load the items that match the search field.
 *  Charge les éléments qui correspondent à la recherche. */
async function refresh() {
  try {
    const params = new URLSearchParams({ q: search.value });
    if (large.value) params.set("large", large.value);
    if (category.value) params.set("category", category.value);
    const items = await api(`/items?${params}`);
    await renderItems(items);
  } catch (error) {
    showState(error.message, "error");
  }
}

/** Show CPU information returned by a read-only CPU action.
 *  Affiche les informations CPU renvoyées par une action en lecture seule. */
async function showCpu(path, message) {
  try {
    showState(message);
    const report = await api(path);
    const temperature = report.temperature == null ? "—" : `${Math.round(report.temperature)} °C`;
    showState(`${message} · ${temperature}`);
    renderTable(report.processes.map((process) => [process.name, process.pid, `${Math.round(process.cpu)} %`]), text.cpuHeaders);
  } catch (error) {
    showState(error.message, "error");
  }
}

/** Show recent APT actions from the last scan.
 *  Affiche les actions APT récentes du dernier scan. */
async function showTimeline() {
  try {
    showState(text.timeline);
    const events = await api("/timeline");
    setTable("timeline", "Chronologie complète", "Installations, mises à jour et suppressions.");
    renderTable(events.map((event) => [formatDate(event.occurred_at), event.action, event.source, event.package, `${event.old_version} → ${event.new_version}`]), ["Date", "Action", "Source", "Nom", "Version"]);
    showState(`${text.timeline} · ${events.length}`);
  } catch (error) {
    showState(error.message, "error");
  }
}

/** Show the summary returned by the last scan.
 *  Affiche le résumé renvoyé par le dernier scan. */
async function showReport() {
  try {
    const report = await api("/report");
    setTable("summary", "Résumé par source", "Ce que chaque famille occupe sur le disque.");
    renderTable(report.sources.map((source) => [source.source === "unidentified" ? text.unidentified : source.source, source.count, formatSize(source.size), `${((source.size / report.total_size) * 100).toFixed(1)} %`]), ["Source", "Éléments", "Taille totale", "Part"]);
    showState(`${text.report} · ${report.total_items}`);
  } catch (error) {
    showState(error.message, "error");
  }
}

/** Download a report generated by the local server.
 *  Télécharge un rapport produit par le serveur local. */
async function downloadReport(path, filename) {
  try {
    const response = await fetch(`/api${path}`, {
      headers: { "X-Fala-Token": token, "X-Fala-Lang": lang },
    });
    if (!response.ok) throw new Error(fill(text.httpError, { status: response.status }));
    const blob = await response.blob();
    const link = document.createElement("a");
    link.href = URL.createObjectURL(blob);
    link.download = filename;
    link.click();
    URL.revokeObjectURL(link.href);
  } catch (error) {
    showState(error.message, "error");
  }
}

let duplicatesSearch = null;

/** Search identical files, or join the search already running.
 *  Cherche les fichiers identiques, ou rejoint la recherche déjà en cours. */
function searchDuplicates() {
  duplicatesSearch ??= api("/duplicates", { method: "POST" })
    .then((started) => waitForJob(`/duplicates/${started.job_id}`))
    .finally(() => {
      duplicatesSearch = null;
    });
  return duplicatesSearch;
}

/** Show files with identical content, once compared by the server.
 *  Affiche les fichiers au contenu identique, une fois comparés par le serveur. */
async function showDuplicates() {
  setTable("duplicates", text.duplicates, text.duplicatesAbout);
  renderTable([], text.duplicatesHeaders);
  tableBody.rows[0].cells[0].textContent = text.duplicatesRunning;
  showState(text.duplicatesRunning);
  try {
    const job = await searchDuplicates();
    // The user may have opened another section during the search.
    // L'utilisateur a pu ouvrir une autre section pendant la recherche.
    if (!tablePanel.classList.contains("table-panel--duplicates")) return;
    if (job.status === "error") throw new Error(fill(text.failed, { message: job.message }));
    const done = fill(text.duplicatesDone, { count: job.found, size: formatSize(job.wasted) });
    renderTable(job.groups.flatMap((group, index) => group.paths.map((path) => [index + 1, formatSize(group.size), path])), text.duplicatesHeaders);
    if (!job.found) tableBody.rows[0].cells[0].textContent = done;
    setNavCount("duplicates", job.found);
    showState(done, "done");
  } catch (error) {
    showState(error.message, "error");
  }
}

/** Load one section of the audit report.
 *  Charge une section du rapport d'audit. */
async function showSection(view) {
  navigationButtons.forEach((button) => {
    button.classList.toggle("nav-button--active", button.dataset.view === view);
  });
  if (view === "summary") return showReport();
  if (view === "timeline") return showTimeline();
  if (view === "duplicates") return showDuplicates();
  const params = new URLSearchParams();
  if (view === "largest") params.set("large", "100");
  if (view === "reconstructible") params.set("category", "reconstructible");
  if (view === "large-files") params.set("category", "large-file");
  if (view === "personal" || view === "folders") params.set("category", "personal");
  if (view === "trash") params.set("category", "trash");
  if (view === "hidden") params.set("q", ".");
  const items = await api(`/items?${params}`);
  const button = navigationButtons.find((entry) => entry.dataset.view === view);
  setTable(view, button.textContent.replace("—", ""), "Éléments trouvés dans le dernier scan.");
  await renderItems(items);
  showState(`${view} · ${items.length}`);
}

/** Ask the server for a job state every second until it finishes.
 *  Demande l'état d'une tâche au serveur chaque seconde, jusqu'à la fin. */
async function waitForJob(path) {
  while (true) {
    const job = await api(path);
    if (job.status !== "running") return job;
    await new Promise((resolve) => setTimeout(resolve, 1000));
  }
}

/** Wait for a scan, then show its result.
 *  Attend la fin d'un scan, puis affiche son résultat. */
async function waitForScan(jobId) {
  const job = await waitForJob(`/scans/${jobId}`);
  if (job.status === "done") {
    showState(fill(text.done, { count: job.found }), "done");
    await Promise.all([refresh(), loadSystemFacts()]);
  } else {
    showState(fill(text.failed, { message: job.message }), "error");
  }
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
loadSystemFacts();
scanButton.addEventListener("click", runScan);
search.addEventListener("input", refresh);
findButton.addEventListener("click", refresh);
topButton.addEventListener("click", () => showCpu("/cpu", text.top));
coolButton.addEventListener("click", () => showCpu("/cool", text.cool));
reportButton.addEventListener("click", showReport);
htmlButton.addEventListener("click", () => downloadReport("/report.html", "fala-report.html"));
csvButton.addEventListener("click", () => downloadReport("/report.csv", "fala-report.csv"));
navigationButtons.forEach((button) => {
  button.addEventListener("click", () => {
    showSection(button.dataset.view).catch((error) => showState(error.message, "error"));
  });
});
showReport();
