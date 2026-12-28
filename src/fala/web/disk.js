/* The disk section: scan, report, search and find.
 * La section du disque : analyse, rapport, recherche et filtres. */

const RISKS = ["vert", "orange", "rouge", "inconnu"];
const PACKAGES = ["apt", "snap", "flatpak", "npm", "pip"];

// What the user chose, kept while moving between sections.
// Ce que l'utilisateur a choisi, gardé d'une section à l'autre.
const disk = { group: "risk", risk: "", source: "", category: "", large: "", q: "", rows: PAGE_ROWS, chosen: null, filtersOpen: false };
let scanning = false;
let itemsRequest = 0;

/** Draw the disk: the answer, the groups, then the items.
 *  Dessine le disque : la réponse, les groupes, puis les éléments. */
async function drawDisk(show) {
  if (scanning) {
    show(build("section", "hero", ...heading(text.running, text.runningAbout), waitingBar()));
    return;
  }
  const [report, facts, cards] = await Promise.all([api("/report"), api("/system"), loadCards()]);
  document.getElementById("scanned").textContent = facts.scanned_at ? fill(text.scannedAt, { when: formatAge(facts.scanned_at) }) : "";
  scanButton.hidden = !report.total_items;
  if (!report.total_items) {
    show(build("section", "first", ...heading(`${text.tagline}.`, text.firstAbout), button(text.firstScan, runScan, "button button--main")));
    return;
  }
  const list = build("div");
  const aside = build("div");
  const refresh = () => drawItems(list, aside, cards);
  show(diskHero(report, facts), build("section", "split", build("div", "", ...diskTools(refresh), list), aside));
  await refresh();
}

/** Build the sentence, the bar and one button per group.
 *  Construit la phrase, la barre et un bouton par groupe. */
function diskHero(report, facts) {
  const title = build("h1");
  const [before, after] = fill(report.risks.vert ? text.usedBack : text.used, { used: formatSize(report.total_size), back: "\n" }).split("\n");
  title.append(before);
  if (after !== undefined) title.append(build("b", "", formatSize(report.risks.vert)), after);

  const byRisk = disk.group === "risk";
  const groups = byRisk
    ? RISKS.map((risk) => ({ key: risk, name: text.risks[risk], size: report.risks[risk] ?? 0, about: text.riskHints[risk] }))
    : report.sources.map((source) => ({ key: source.source, name: sourceName(source.source), size: source.size, about: fill(text.itemCount, { count: source.count }) }));
  const bar = build("div", "bar");
  const buttons = build("div", byRisk ? "groups" : "groups groups--many");
  groups.forEach((group) => {
    const chosen = disk[disk.group];
    const part = build("i", `tone--${group.key}`);
    part.style.flexGrow = group.size / 1024 ** 2;
    part.classList.toggle("bar__faded", Boolean(chosen) && chosen !== group.key);
    part.hidden = !group.size;
    bar.append(part);
    const choose = button("", () => {
      disk[disk.group] = chosen === group.key ? "" : group.key;
      draw();
    }, `group tone--${group.key}`);
    choose.append(build("span", "group__name", group.name), build("strong", "", formatSize(group.size)), build("small", "", group.about));
    choose.setAttribute("aria-pressed", chosen === group.key);
    buttons.append(choose);
  });

  const choice = build("div", "choice", ...[["risk", text.byRisk], ["source", text.bySource]].map(([key, label]) => {
    const element = button(label, () => {
      Object.assign(disk, { group: key, risk: "", source: "" });
      draw();
    }, "");
    element.setAttribute("aria-pressed", disk.group === key);
    return element;
  }));
  choice.setAttribute("role", "group");
  choice.setAttribute("aria-label", text.groupLabel);
  const about = fill(text.diskAbout, { total: formatSize(facts.disk_total), free: formatSize(facts.disk_free) });
  return build("section", "hero", title, build("p", "muted", about), choice, bar, buttons);
}

/** Build the search field and the filters of `fala find`.
 *  Construit la recherche et les filtres de `fala find`. */
function diskTools(refresh) {
  const search = build("input", "field");
  Object.assign(search, { type: "search", placeholder: text.search, value: disk.q });
  search.setAttribute("aria-label", text.search);
  search.addEventListener("input", () => {
    disk.q = search.value;
    refresh();
  });

  const category = build("select", "field", new Option(text.all, ""), ...Object.entries(text.categories).map(([value, label]) => new Option(label, value)));
  category.value = disk.category;
  category.addEventListener("change", () => {
    disk.category = category.value;
    refresh();
  });
  const size = numberField(text.minSize, disk.large, (value) => {
    disk.large = value;
    refresh();
  });
  const filters = build("div", "form", size, build("label", "labelled", text.category, category));
  filters.hidden = !disk.filtersOpen;
  const toggle = button(text.filters, () => {
    disk.filtersOpen = !disk.filtersOpen;
    filters.hidden = !disk.filtersOpen;
    toggle.setAttribute("aria-expanded", disk.filtersOpen);
  });
  toggle.setAttribute("aria-expanded", disk.filtersOpen);
  return [build("div", "tools", search, toggle), filters];
}

/** Load the items that match, then draw them.
 *  Charge les éléments qui correspondent, puis les dessine. */
async function drawItems(list, aside, cards) {
  const turn = ++itemsRequest;
  const params = new URLSearchParams();
  for (const key of ["q", "risk", "source", "category", "large"]) {
    if (disk[key]) params.set(key, disk[key]);
  }
  try {
    const items = await api(`/items?${params}`);
    // A slower, older answer must not replace a newer one.
    // Une réponse plus ancienne et plus lente ne doit pas remplacer la nouvelle.
    if (turn !== itemsRequest) return;
    disk.rows = PAGE_ROWS;
    disk.chosen = wideScreen.matches ? items[0]?.id : null;
    renderItems(list, aside, items, cards);
  } catch (error) {
    say(error.message, true);
  }
}

/** Draw the rows; the card opens beside them, or under the row on a phone.
 *  Dessine les lignes ; la fiche s'ouvre à côté, ou sous la ligne sur téléphone. */
function renderItems(list, aside, items, cards) {
  const redraw = () => renderItems(list, aside, items, cards);
  const chosen = items.find((item) => item.id === disk.chosen);
  aside.replaceChildren(...(wideScreen.matches && chosen ? [itemCard(chosen, cards)] : []));
  if (!items.length) {
    list.replaceChildren(build("p", "empty", text.noMatch));
    return;
  }
  const rows = items.slice(0, disk.rows).map((item) => {
    const isChosen = item === chosen;
    const row = button("", () => {
      disk.chosen = isChosen && !wideScreen.matches ? null : item.id;
      redraw();
      list.querySelector(`[data-id="${item.id}"]`).focus({ preventScroll: true });
    }, "row");
    row.dataset.id = item.id;
    row.setAttribute("aria-pressed", isChosen);
    row.append(
      build("span", "row__name", itemName(item), build("span", "row__place", itemPlace(item, cards))),
      track((item.size / (items[0].size || 1)) * 100),
      build("span", "size", formatSize(item.size)),
      riskTag(item.risk),
    );
    return build("li", "", row, ...(isChosen && !wideScreen.matches ? [itemCard(item, cards)] : []));
  });
  const actions = build("div", "tools tools--end");
  if (items.length > disk.rows) {
    actions.append(button(fill(text.more, { count: items.length - disk.rows }), () => {
      disk.rows += 50;
      redraw();
    }));
  }
  actions.append(
    button(text.html, () => download("/report.html", "fala-report.html"), "button button--quiet"),
    button(text.csv, () => download("/report.csv", "fala-report.csv"), "button button--quiet"),
  );
  list.replaceChildren(build("ul", "rows", ...rows), actions);
}

/** Name an item; the unexplained space has a translated name.
 *  Nomme un élément ; la place non expliquée a un nom traduit. */
function itemName(item) {
  return item.source === "unidentified" ? sourceName(item.source) : item.name;
}

/** Say where an item is, or what it is when its name already says where.
 *  Dit où est un élément, ou ce que c'est quand son nom le dit déjà. */
function itemPlace(item, cards) {
  if (item.source === "unidentified") return text.unexplained;
  const kind = cards[item.card]?.title ?? sourceName(item.source);
  if (PACKAGES.includes(item.source)) return item.version ? `${kind} · ${item.version}` : kind;
  const saysWhere = item.name === item.path || item.name.startsWith("~/");
  return saysWhere || !item.path.startsWith("/") ? kind : item.path;
}

/** Build the card that explains one item.
 *  Construit la fiche qui explique un élément. */
function itemCard(item, cards) {
  const card = cards[item.card];
  const element = build("aside", "card",
    build("div", "card__head", riskTag(item.risk), build("span", "size", formatSize(item.size))),
    build("h2", "", itemName(item)));
  if (!PACKAGES.includes(item.source) && item.path.startsWith("/") && item.path !== item.name) {
    element.append(build("p", "card__path", item.path));
  }
  if (!card) {
    element.append(build("p", "card__alone", item.source === "unidentified" ? text.unexplainedAbout : text.noCard));
    return element;
  }
  for (const key of ["what", "without", "check"]) {
    element.append(build("h3", "", text[key]), build("p", "", card[key]));
  }
  if (card.commands.length) {
    element.append(build("h3", "", text.commands), ...card.commands.map(commandLine), build("p", "card__note", text.commandsNote));
  }
  return element;
}

/** Show one command to copy; the page never runs it.
 *  Montre une commande à copier ; la page ne la lance jamais. */
function commandLine(command) {
  const copy = button(text.copy, async () => {
    try {
      await navigator.clipboard.writeText(command);
      copy.textContent = text.copied;
      setTimeout(() => { copy.textContent = text.copy; }, 1500);
    } catch (error) {
      say(fill(text.failed, { message: error.message }), true);
    }
  }, "button button--quiet");
  return build("div", "command", build("code", "", command), copy);
}

/** Build the moving bar shown during a long task.
 *  Construit la barre animée montrée pendant une tâche longue. */
function waitingBar() {
  return build("div", "waiting", build("i"));
}

/** Start a scan, wait for it, then show its result.
 *  Lance un scan, attend la fin, puis montre son résultat. */
async function runScan() {
  scanning = true;
  scanButton.disabled = true;
  scanButton.textContent = text.scanBusy;
  say("");
  openTab("disk");
  try {
    const { job_id: id } = await api("/scans", { method: "POST" });
    const job = await waitForJob(`/scans/${id}`);
    say(fill(text.done, { count: job.found }));
  } catch (error) {
    say(error.message, true);
  } finally {
    scanning = false;
    scanButton.disabled = false;
    scanButton.textContent = text.scan;
    if (currentTab === "disk") draw();
  }
}
