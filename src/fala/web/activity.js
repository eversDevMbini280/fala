/* The processor, duplicates and history sections.
 * Les sections du processeur, des doublons et de l'historique. */

// What the user chose, kept while moving between sections.
// Ce que l'utilisateur a choisi, gardé d'une section à l'autre.
const cpu = { threshold: 20, count: 10, asking: null, closesWith: [] };
const duplicates = { minSize: 1, rows: PAGE_ROWS, running: false, job: null };

/* ---------- Processor / Processeur ---------- */

/** Measure the processor, then offer the actions of `fala cool`.
 *  Mesure le processeur, puis propose les actions de `fala cool`. */
async function drawCpu(show) {
  if (!section.querySelector(".process")) show(build("section", "plain", ...heading(text.measuring, text.cpuAbout), waitingBar()));
  renderCpu(show, await api(`/cpu?count=${cpu.count}`));
}

/** Draw the processes; `measure` holds the last answer of the server.
 *  Dessine les processus ; `measure` contient la dernière réponse du serveur. */
function renderCpu(show, measure) {
  const redraw = () => renderCpu(show, measure);
  const hottest = measure.processes[0];
  const title = hottest && hottest.cpu >= cpu.threshold ? fill(text.hot, { name: hottest.name, cpu: formatPercent(hottest.cpu) }) : text.calm;
  const degrees = measure.temperature == null ? "" : `${fill(text.temperature, { degrees: Math.round(measure.temperature) })} `;
  const form = build("div", "form",
    numberField(text.threshold, cpu.threshold, (value) => {
      cpu.threshold = Number(value) || 20;
      redraw();
    }, { min: 1 }),
    numberField(text.count, cpu.count, (value) => {
      cpu.count = Number(value) || 10;
      draw();
    }, { min: 1, max: 50 }),
    button(text.measure, () => {
      say("");
      draw();
    }));
  show(build("section", "plain", ...heading(title, degrees + text.cpuAbout), form, ...measure.processes.map((process) => processRow(process, redraw))));
}

/** Build one process with only the actions it accepts.
 *  Construit un processus avec seulement les actions qu'il accepte. */
function processRow(process, redraw) {
  const run = (action, label, className) => button(label, () => actOn(process, action), className);
  const actions = build("div", "actions");
  const canCalm = process.state === "slowed" || (process.state === "normal" && process.cpu >= cpu.threshold);
  if (process.state !== "normal" || !canCalm) {
    const state = build("span", "muted", text.processStates[process.state]);
    if (process.state === "protected") state.title = text.protectedAbout;
    actions.append(state);
  }
  if (process.state === "paused") actions.append(run("resume", text.resume));
  if (canCalm) {
    if (process.state === "normal") actions.append(run("slow", text.slow));
    actions.append(run("pause", text.pause), button(text.quit, () => askToQuit(process, redraw), "button button--danger"));
  }
  const row = build("div", "process",
    build("span", "process__name", process.name, build("span", "muted", ` PID ${process.pid}`)),
    track(process.cpu), build("span", "size", formatPercent(process.cpu)), actions);
  if (canCalm && cpu.asking === process.pid) {
    const warning = [fill(text.confirmQuit, { name: process.name })];
    if (cpu.closesWith.length) warning.push(fill(text.closesWith, { names: cpu.closesWith.join(", ") }));
    row.append(build("div", "confirm",
      build("p", "", warning.join(" ")),
      button(text.cancel, () => {
        cpu.asking = null;
        redraw();
      }),
      run("close", fill(text.quitName, { name: process.name }), "button button--danger")));
  }
  return row;
}

/** Read what may close with a process, then ask for the user's agreement.
 *  Lit ce qui peut se fermer avec un processus, puis demande l'accord. */
async function askToQuit(process, redraw) {
  try {
    const { closes_with: names } = await api(`/processes/${process.pid}/children?started=${process.started}`);
    if (currentTab !== "cpu") return;
    Object.assign(cpu, { asking: process.pid, closesWith: names });
    redraw();
    section.querySelector(".confirm button")?.focus();
  } catch (error) {
    say(error.message, true);
  }
}

/** Act on the process the user chose, then measure again.
 *  Agit sur le processus choisi, puis mesure à nouveau. */
async function actOn(process, action) {
  cpu.asking = null;
  try {
    await api(`/processes/${process.pid}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ started: process.started, action }),
    });
    say(fill(text.told[action], { name: process.name }));
  } catch (error) {
    say(error.message, true);
  }
  if (currentTab === "cpu") draw();
}

/* ---------- Duplicates / Doublons ---------- */

/** Draw the search for identical files and its last result.
 *  Dessine la recherche de fichiers identiques et son dernier résultat. */
function drawDuplicates(show) {
  const { job, running } = duplicates;
  const start = button(running ? text.duplicatesBusy : text.duplicatesStart, searchDuplicates, "button button--main");
  start.disabled = running;
  const form = build("div", "form", numberField(text.minSize, duplicates.minSize, (value) => {
    duplicates.minSize = value === "" ? 1 : Number(value);
  }, { step: "any" }), start);
  let content = heading(text.duplicatesTitle, text.duplicatesAbout);
  if (running) content = heading(text.duplicatesRunning, text.duplicatesRunningAbout);
  else if (job?.found) content = heading(fill(text.duplicatesFound, { size: formatSize(job.wasted) }), fill(text.duplicatesFoundAbout, { count: job.found }));
  else if (job) content = heading(text.duplicatesNone, text.duplicatesAbout);
  const groups = running || !job ? [] : job.groups.slice(0, duplicates.rows).map((group) => build("div", "same",
    build("div", "same__head", build("span", "", fill(text.copies, { count: group.paths.length })), build("span", "size", fill(text.each, { size: formatSize(group.size) }))),
    ...group.paths.map((path) => build("p", "", path))));
  const page = build("section", "plain", ...content, form, ...(running ? [waitingBar()] : groups));
  if (!running && job && job.groups.length > duplicates.rows) {
    page.append(build("div", "tools tools--end", button(fill(text.more, { count: job.groups.length - duplicates.rows }), () => {
      duplicates.rows += 50;
      draw();
    })));
  }
  show(page);
}

/** Compare the files, even if the user opens another section meanwhile.
 *  Compare les fichiers, même si l'utilisateur ouvre une autre section. */
async function searchDuplicates() {
  Object.assign(duplicates, { running: true, rows: PAGE_ROWS });
  say("");
  draw();
  try {
    const { job_id: id } = await api(`/duplicates?min_size=${duplicates.minSize}`, { method: "POST" });
    duplicates.job = await waitForJob(`/duplicates/${id}`);
  } catch (error) {
    say(error.message, true);
  } finally {
    duplicates.running = false;
    if (currentTab === "duplicates") draw();
  }
}

/* ---------- History / Historique ---------- */

/** Draw the package actions read by the last scan.
 *  Dessine les actions de paquets lues par le dernier scan. */
async function drawHistory(show) {
  const [events, facts] = await Promise.all([api("/timeline"), api("/system")]);
  const date = (value) => new Date(value).toLocaleDateString(lang);
  const installed = facts.installed_at ? ` ${fill(text.systemInstalled, { system: facts.system, date: date(facts.installed_at) })}` : "";
  const title = events.length ? fill(text.historyTitle, { count: events.length }) : text.historyNone;
  show(build("section", "plain", ...heading(title, text.historyAbout + installed), ...events.map((event) => {
    const versions = [event.old_version, event.new_version].filter((version) => version && version !== "<none>");
    return build("div", "event",
      build("span", "muted", date(event.occurred_at)),
      build("span", "", text.actions[event.action] ?? event.action),
      build("span", "event__name", event.package),
      build("span", "event__name muted", versions.join(" → ")));
  })));
}
