const OWNER = "edrewitz";
const REPO = "WxViz";
const BRANCH = "main";

const chartTitle = document.getElementById("chartTitle");
const graphicSelect = document.getElementById("graphicType");
const modelSelect = document.getElementById("modelSelect");
const varSelect = document.getElementById("varSelect");
const levelSelect = document.getElementById("levelSelect");
const regionSelect = document.getElementById("regionSelect");
const runSelect = document.getElementById("runSelect");

const wxImage = document.getElementById("wxImage");
const prevBtn = document.getElementById("prevBtn");
const nextBtn = document.getElementById("nextBtn");
const playBtn = document.getElementById("playBtn");
const frameSlider = document.getElementById("frameSlider");
const frameLabel = document.getElementById("frameLabel");
const speedSelect = document.getElementById("speedSelect");

// Nested catalog: catalog[graphicType][model][variable][level][region][run] = [ { name, fHour, url }, ... ]
let catalog = {};
let frames = [];
let currentIndex = 0;
let playInterval = null;

async function initCatalog() {
  const apiHost = "https://" + ["api", "github", "com"].join(".");
  const rawHost = "https://" + ["raw", "githubusercontent", "com"].join(".");
  const treeUrl = `${apiHost}/repos/${OWNER}/${REPO}/git/trees/${BRANCH}?recursive=1`;

  try {
    const response = await fetch(treeUrl);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const data = await response.json();

    catalog = {};

    data.tree
      .filter(item => item.type === "blob" && item.path.startsWith("Graphics/") && item.path.endsWith(".png"))
      .forEach(item => {
        const parts = item.path.split("/");
        // Expected structure (minimum 9 parts):
        // Graphics / Type (Maps) / Model / Category... / Var / Level / Region / Date / Hour / file.png
        if (parts.length < 9) return;

        const graphicType = parts[1];                          // e.g. "Maps"
        const model = parts[2];                                // e.g. "ECMWF IFS"
        const fileName = parts[parts.length - 1];
        const runHour = parts[parts.length - 2];               // e.g. "00"
        const runDate = parts[parts.length - 3];               // e.g. "12 22 2026"
        const region = parts[parts.length - 4];                // e.g. "Global"
        const level = parts[parts.length - 5];                 // e.g. "200"
        const varLabel = parts[parts.length - 6];              // e.g. "Geopotential Height"

        // Format "12 22 2026" + "00" -> "12/22/2026 00Z"
        const runLabel = `${runDate.replace(/ /g, "/")} ${runHour}Z`;

        const match = fileName.match(/_f(\d+)\.png$/);
        const fHour = match ? parseInt(match[1], 10) : 0;
        const encodedPath = parts.map(encodeURIComponent).join("/");

        catalog[graphicType] ??= {};
        catalog[graphicType][model] ??= {};
        catalog[graphicType][model][varLabel] ??= {};
        catalog[graphicType][model][varLabel][level] ??= {};
        catalog[graphicType][model][varLabel][level][region] ??= {};
        catalog[graphicType][model][varLabel][level][region][runLabel] ??= [];

        catalog[graphicType][model][varLabel][level][region][runLabel].push({
          name: fileName,
          fHour: fHour,
          url: `${rawHost}/${OWNER}/${REPO}/${BRANCH}/${encodedPath}`
        });
      });

    // Sort frames chronologically inside each run
    Object.values(catalog).forEach(models =>
      Object.values(models).forEach(vars =>
        Object.values(vars).forEach(levels =>
          Object.values(levels).forEach(regions =>
            Object.values(regions).forEach(runs =>
              Object.values(runs).forEach(list => list.sort((a, b) => a.fHour - b.fHour))
            )
          )
        )
      )
    );

    const graphicTypes = Object.keys(catalog).sort();
    if (graphicTypes.length === 0) {
      frameLabel.textContent = "No images found";
      return;
    }

    populateSelect(graphicSelect, graphicTypes, "Maps");
    onGraphicTypeChange();
  } catch (err) {
    console.error(err);
    frameLabel.textContent = "Error loading images";
  }
}

function populateSelect(selectEl, options, preferredValue) {
  const previousValue = selectEl.value;
  selectEl.innerHTML = "";

  options.forEach(opt => {
    const el = document.createElement("option");
    el.value = opt;
    el.textContent = opt;
    selectEl.appendChild(el);
  });

  if (options.includes(previousValue)) {
    selectEl.value = previousValue;
  } else if (preferredValue && options.includes(preferredValue)) {
    selectEl.value = preferredValue;
  }
}

function sortLevels(a, b) {
  const isSurfaceA = /m$/i.test(a) || a.toLowerCase() === "surface";
  const isSurfaceB = /m$/i.test(b) || b.toLowerCase() === "surface";
  if (isSurfaceA && !isSurfaceB) return -1;
  if (!isSurfaceA && isSurfaceB) return 1;

  const numA = parseFloat(a);
  const numB = parseFloat(b);
  return !isNaN(numA) && !isNaN(numB) ? numB - numA : a.localeCompare(b);
}

function parseRunTimestamp(runStr) {
  const [datePart, hourPart] = runStr.split(" ");
  const [month, day, year] = datePart.split("/").map(Number);
  const hour = parseInt(hourPart, 10);
  return Date.UTC(year, month - 1, day, hour);
}

function onGraphicTypeChange() {
  const models = Object.keys(catalog[graphicSelect.value] || {}).sort();
  populateSelect(modelSelect, models, "ECMWF IFS");
  onModelChange();
}

function onModelChange() {
  const vars = Object.keys(catalog[graphicSelect.value]?.[modelSelect.value] || {}).sort();
  populateSelect(varSelect, vars, "Geopotential Height");
  onVarChange();
}

function onVarChange() {
  const levels = Object.keys(
    catalog[graphicSelect.value]?.[modelSelect.value]?.[varSelect.value] || {}
  ).sort(sortLevels);
  populateSelect(levelSelect, levels, "500");
  onLevelChange();
}

function onLevelChange() {
  const regions = Object.keys(
    catalog[graphicSelect.value]?.[modelSelect.value]?.[varSelect.value]?.[levelSelect.value] || {}
  ).sort();
  populateSelect(regionSelect, regions, "Global");
  onRegionChange();
}

function onRegionChange() {
  const runs = Object.keys(
    catalog[graphicSelect.value]?.[modelSelect.value]?.[varSelect.value]?.[levelSelect.value]?.[regionSelect.value] || {}
  ).sort((a, b) => parseRunTimestamp(b) - parseRunTimestamp(a)); // Sort newest run first

  populateSelect(runSelect, runs, runs[0]);
  onRunChange();
}

function onRunChange() {
  const graphicType = graphicSelect.value;
  const model = modelSelect.value;
  const variable = varSelect.value;
  const level = levelSelect.value;
  const region = regionSelect.value;
  const run = runSelect.value;

  const previousHour = frames[currentIndex]?.fHour ?? 0;
  frames = catalog[graphicType]?.[model]?.[variable]?.[level]?.[region]?.[run] || [];

  const levelText = /^\d+$/.test(level) ? `${level} mb` : level;
  chartTitle.textContent = `${model} (${run}) ${levelText} ${variable.split(" — ").pop()} — ${region}`;

  if (frames.length === 0) {
    frameLabel.textContent = "No images found";
    return;
  }

  frameSlider.max = frames.length - 1;

  frames.forEach(frame => {
    const img = new Image();
    img.src = frame.url;
  });

  const matchingIndex = frames.findIndex(f => f.fHour === previousHour);
  showFrame(matchingIndex >= 0 ? matchingIndex : 0);
}

function showFrame(index) {
  if (frames.length === 0) return;

  if (index < 0) index = frames.length - 1;
  if (index >= frames.length) index = 0;

  currentIndex = index;
  const frame = frames[currentIndex];

  wxImage.src = frame.url;
  frameSlider.value = currentIndex;
  frameLabel.textContent = `F${String(frame.fHour).padStart(3, "0")} (${currentIndex + 1}/${frames.length})`;
}

function togglePlay() {
  if (playInterval) {
    clearInterval(playInterval);
    playInterval = null;
    playBtn.innerHTML = "▶ Play";
    playBtn.classList.remove("playing");
  } else {
    playBtn.innerHTML = "❚❚ Pause";
    playBtn.classList.add("playing");
    const delay = parseInt(speedSelect.value, 10);
    playInterval = setInterval(() => {
      showFrame(currentIndex + 1);
    }, delay);
  }
}

// Dropdown listeners
graphicSelect.addEventListener("change", onGraphicTypeChange);
modelSelect.addEventListener("change", onModelChange);
varSelect.addEventListener("change", onVarChange);
levelSelect.addEventListener("change", onLevelChange);
regionSelect.addEventListener("change", onRegionChange);
runSelect.addEventListener("change", onRunChange);

// Playback listeners
speedSelect.addEventListener("change", () => {
  if (playInterval) {
    togglePlay();
    togglePlay();
  }
});

prevBtn.addEventListener("click", () => showFrame(currentIndex - 1));
nextBtn.addEventListener("click", () => showFrame(currentIndex + 1));
playBtn.addEventListener("click", togglePlay);
frameSlider.addEventListener("input", (e) => showFrame(parseInt(e.target.value, 10)));

document.addEventListener("keydown", (e) => {
  if (document.activeElement?.tagName === "SELECT") return;

  if (e.key === "ArrowLeft") {
    e.preventDefault();
    showFrame(currentIndex - 1);
  } else if (e.key === "ArrowRight") {
    e.preventDefault();
    showFrame(currentIndex + 1);
  } else if (e.key === " ") {
    e.preventDefault();
    togglePlay();
  }
});

initCatalog();
