const OWNER = "edrewitz";
const REPO = "WxViz";
const BRANCH = "main";

const chartTitle = document.getElementById("chartTitle");
const modelSelect = document.getElementById("modelSelect");
const varSelect = document.getElementById("varSelect");
const levelSelect = document.getElementById("levelSelect");
const regionSelect = document.getElementById("regionSelect");

const wxImage = document.getElementById("wxImage");
const prevBtn = document.getElementById("prevBtn");
const nextBtn = document.getElementById("nextBtn");
const playBtn = document.getElementById("playBtn");
const frameSlider = document.getElementById("frameSlider");
const frameLabel = document.getElementById("frameLabel");
const speedSelect = document.getElementById("speedSelect");

// Nested catalog: catalog[model][variable][level][region] = [ { name, fHour, url }, ... ]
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
        if (parts.length < 6) return;

        const model = parts[1];
        const fileName = parts[parts.length - 1];
        const region = parts[parts.length - 2];
        const level = parts[parts.length - 3];

        // Handles both:
        // 7 parts: Graphics / Model / Category / Variable / Level / Region / file.png
        // 6 parts: Graphics / Model / Variable / Level / Region / file.png
        const varParts = parts.slice(2, parts.length - 3);
        const varLabel = varParts.join(" — ");

        const match = fileName.match(/_f(\d+)\.png$/);
        const fHour = match ? parseInt(match[1], 10) : 0;
        const encodedPath = parts.map(encodeURIComponent).join("/");

        catalog[model] ??= {};
        catalog[model][varLabel] ??= {};
        catalog[model][varLabel][level] ??= {};
        catalog[model][varLabel][level][region] ??= [];

        catalog[model][varLabel][level][region].push({
          name: fileName,
          fHour: fHour,
          url: `${rawHost}/${OWNER}/${REPO}/${BRANCH}/${encodedPath}`
        });
      });

    // Sort frames in every bucket by forecast hour
    Object.values(catalog).forEach(vars =>
      Object.values(vars).forEach(levels =>
        Object.values(levels).forEach(regions =>
          Object.values(regions).forEach(list => list.sort((a, b) => a.fHour - b.fHour))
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
  // Keep surface levels (like "2m" or "10m") at the top before pressure levels
  const isSurfaceA = /m$/i.test(a) || a.toLowerCase() === "surface";
  const isSurfaceB = /m$/i.test(b) || b.toLowerCase() === "surface";
  if (isSurfaceA && !isSurfaceB) return -1;
  if (!isSurfaceA && isSurfaceB) return 1;

  const numA = parseFloat(a);
  const numB = parseFloat(b);
  return !isNaN(numA) && !isNaN(numB) ? numB - numA : a.localeCompare(b);
}

function onModelChange() {
  const vars = Object.keys(catalog[modelSelect.value] || {}).sort();
  populateSelect(varSelect, vars, "Dynamics — Geopotential Height");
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

function onRegionChange() {
  const model = modelSelect.value;
  const variable = varSelect.value;
  const level = levelSelect.value;
  const region = regionSelect.value;

  const previousHour = frames[currentIndex]?.fHour ?? 0;
  frames = catalog[model]?.[variable]?.[level]?.[region] || [];

  const levelText = /^\d+$/.test(level) ? `${level} mb` : level;
  chartTitle.textContent = `${model} ${levelText} ${variable.split(" — ").pop()} — ${region}`;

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
    playBtn.innerHTML = "&#9654; Play";
    playBtn.classList.remove("playing");
  } else {
    playBtn.innerHTML = "&#10074;&#10074; Pause";
    playBtn.classList.add("playing");
    const delay = parseInt(speedSelect.value, 10);
    playInterval = setInterval(() => {
      showFrame(currentIndex + 1);
    }, delay);
  }
}

// Dropdown listeners
modelSelect.addEventListener("change", onModelChange);
varSelect.addEventListener("change", onVarChange);
levelSelect.addEventListener("change", onLevelChange);
regionSelect.addEventListener("change", onRegionChange);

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