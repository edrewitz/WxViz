const OWNER = "edrewitz";
const REPO = "WxViz";
const BRANCH = "main";

const chartTitle = document.getElementById("chartTitle");
const modelSelect = document.getElementById("modelSelect");
const varSelect = document.getElementById("varSelect");
const levelSelect = document.getElementById("levelSelect");
const regionSelect = document.getElementById("regionSelect");
const runSelect = document.getElementById("runSelect"); // 1. Grab the new dropdown

const wxImage = document.getElementById("wxImage");
const prevBtn = document.getElementById("prevBtn");
const nextBtn = document.getElementById("nextBtn");
const playBtn = document.getElementById("playBtn");
const frameSlider = document.getElementById("frameSlider");
const frameLabel = document.getElementById("frameLabel");
const speedSelect = document.getElementById("speedSelect");

// 2. Updated nested catalog: catalog[model][variable][level][region][run] = [ { name, fHour, url }, ... ]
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
        // Minimum parts is now 8: Graphics / Model / Var / Level / Region / Date / Hour / file.png
        if (parts.length < 8) return;

        // 3. Extract folders from the end using updated offsets
        const model = parts[1];
        const fileName = parts[parts.length - 1];
        const runHour = parts[parts.length - 2];               // e.g. "00"
        const runDate = parts[parts.length - 3];               // e.g. "12 22 2026"
        const region = parts[parts.length - 4];                // e.g. "CONUS"
        const level = parts[parts.length - 5];                 // e.g. "200"

        // Format "12 22 2026" + "00" -> "12/22/2026 00Z"
        const runLabel = `${runDate.replace(/ /g, "/")} ${runHour}Z`;

        // Slice stops at -5 now instead of -3
        const varParts = parts.slice(2, parts.length - 5);
        const varLabel = varParts.join(" — ");

        const match = fileName.match(/_f(\d+)\.png$/);
        const fHour = match ? parseInt(match[1], 10) : 0;
        const encodedPath = parts.map(encodeURIComponent).join("/");

        // 4. Build the extra nesting layer for [runLabel]
        catalog[model] ??= {};
        catalog[model][varLabel] ??= {};
        catalog[model][varLabel][level] ??= {};
        catalog[model][varLabel][level][region] ??= {};
        catalog[model][varLabel][level][region][runLabel] ??= [];

        catalog[model][varLabel][level][region][runLabel].push({
          name: fileName,
          fHour: fHour,
          url: `${rawHost}/${OWNER}/${REPO}/${BRANCH}/${encodedPath}`
        });
      });

    // 5. Add one extra Object.values() loop to sort frames inside each run
    Object.values(catalog).forEach(vars =>
      Object.values(vars).forEach(levels =>
        Object.values(levels).forEach(regions =>
          Object.values(regions).forEach(runs =>
            Object.values(runs).forEach(list => list.sort((a, b) => a.fHour - b.fHour))
          )
        )
      )
    );

    const models = Object.keys(catalog).sort();
    if (models.length === 0) {
      frameLabel.textContent = "No images found";
      return;
    }

    populateSelect(modelSelect, models, "ECMWF IFS");
    onModelChange();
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

// 6. Helper to convert "MM/DD/YYYY HHZ" into a comparable timestamp
function parseRunTimestamp(runStr) {
  const [datePart, hourPart] = runStr.split(" ");
  const [month, day, year] = datePart.split("/").map(Number);
  const hour = parseInt(hourPart, 10);
  return Date.UTC(year, month - 1, day, hour);
}

function onModelChange() {
  const vars = Object.keys(catalog[modelSelect.value] || {}).sort();
  populateSelect(varSelect, vars, "Geopotential Height");
  onVarChange();
}

function onVarChange() {
  const levels = Object.keys(catalog[modelSelect.value]?.[varSelect.value] || {}).sort(sortLevels);
  populateSelect(levelSelect, levels, "500");
  onLevelChange();
}

function onLevelChange() {
  const regions = Object.keys(catalog[modelSelect.value]?.[varSelect.value]?.[levelSelect.value] || {}).sort();
  populateSelect(regionSelect, regions, "Global");
  onRegionChange();
}

// 7. Region change now populates the Run dropdown instead of loading images directly
function onRegionChange() {
  const runs = Object.keys(
    catalog[modelSelect.value]?.[varSelect.value]?.[levelSelect.value]?.[regionSelect.value] || {}
  ).sort((a, b) => parseRunTimestamp(b) - parseRunTimestamp(a)); // Sort newest run first

  // Default to runs[0] (the latest available model cycle)
  populateSelect(runSelect, runs, runs[0]);
  onRunChange();
}

// 8. Run change now loads the frames and updates the chart title
function onRunChange() {
  const model = modelSelect.value;
  const variable = varSelect.value;
  const level = levelSelect.value;
  const region = regionSelect.value;
  const run = runSelect.value;

  const previousHour = frames[currentIndex]?.fHour ?? 0;
  frames = catalog[model]?.[variable]?.[level]?.[region]?.[run] || [];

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

// 9. Attach listener for the new runSelect dropdown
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