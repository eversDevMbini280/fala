/* The page asks the local server for data and draws one section at a time.
 * La page demande les données au serveur local et dessine une section à la fois. */

let currentTab = "disk";
let drawing = 0;

const TABS = { disk: drawDisk, cpu: drawCpu, duplicates: drawDuplicates, history: drawHistory };

/** Draw the open section; a slower, older drawing is ignored.
 *  Dessine la section ouverte ; un dessin plus ancien et plus lent est ignoré. */
async function draw() {
  const turn = ++drawing;
  const show = (...content) => {
    if (turn === drawing) section.replaceChildren(...content);
  };
  try {
    await TABS[currentTab](show);
  } catch (error) {
    if (turn !== drawing) return;
    section.querySelector(".loading")?.remove();
    say(error.message, true);
  }
}

/** Open one section and mark its tab.
 *  Ouvre une section et marque son onglet. */
function openTab(name) {
  currentTab = name;
  document.querySelectorAll("#tabs button").forEach((tab) => {
    if (tab.dataset.tab === name) tab.setAttribute("aria-current", "page");
    else tab.removeAttribute("aria-current");
  });
  section.replaceChildren(build("p", "empty loading", text.loading));
  draw();
}

/** Translate the fixed parts and build the tabs.
 *  Traduit les parties fixes et construit les onglets. */
function preparePage() {
  document.documentElement.lang = lang;
  document.querySelectorAll("[data-text]").forEach((element) => {
    element.textContent = text[element.dataset.text];
  });
  document.querySelectorAll("[data-label]").forEach((element) => {
    element.setAttribute("aria-label", text[element.dataset.label]);
  });
  document.getElementById("tabs").append(...Object.keys(TABS).map((name) => {
    const tab = button(text.tabs[name], () => {
      say("");
      openTab(name);
    }, "tab");
    tab.dataset.tab = name;
    return tab;
  }));
  const language = document.getElementById("language");
  language.value = lang;
  language.addEventListener("change", () => {
    localStorage.setItem("fala-lang", language.value);
    location.reload();
  });
  scanButton.addEventListener("click", runScan);
  wideScreen.addEventListener("change", () => {
    if (currentTab === "disk") draw();
  });
}

preparePage();
openTab("disk");
