const OWNER = "edrewitz";
const REPO = "WxViz";
const BRANCH = "main";
const FOLDER_PATH = "Graphics/ECMWF IFS/Dynamics/Geopotential Height/500/Global";

const wxImage = document.getElementById("wxImage");
const prevBtn = document.getElementById("prevBtn");
const nextBtn = document.getElementById("nextBtn");
const playBtn = document.getElementById("playBtn");
const frameSlider = document.getElementById("frameSlider");
const frameLabel = document.getElementById("frameLabel");
const speedSelect = document.getElementById("speedSelect");

let frames = [];
let currentIndex = 0;
let playInterval = null;

async function loadFrames() {
  const apiHost = "https://" + ["api", "github", "com"].join(".");
  const rawHost = "https://" + ["raw", "githubusercontent", "com"].join(".");
  const treeUrl = `${apiHost}/repos/${OWNER}/${REPO}/git/trees/${BRANCH}?recursive=1`;

  try {
    const response = await fetch(treeUrl);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const data = await response.json();

    const prefix = FOLDER_PATH + "/";
    frames = data.tree
      .filter(item => item.type === "blob" && item.path.startsWith(prefix) && item.path.endsWith(".png"))
      .map(item => {
        const fileName = item.path.slice(prefix.length);
        const match = fileName.match(/_f(\d+)\.png$/);
        const fHour = match ? parseInt(match[1], 10) : 0;
        const encodedPath = item.path.split("/").map(encodeURIComponent).join("/");
        return {
          name: fileName,
          fHour: fHour,
          url: `${rawHost}/${OWNER}/${REPO}/${BRANCH}/${encodedPath}`
        };
      })
      .sort((a, b) => a.fHour - b.fHour);

    if (frames.length === 0) {
      frameLabel.textContent = "No images found";
      return;
    }

    frameSlider.max = frames.length - 1;

    frames.forEach(frame => {
      const img = new Image();
      img.src = frame.url;
    });

    showFrame(0);
  } catch (err) {
    console.error(err);
    frameLabel.textContent = "Error loading images";
  }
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

loadFrames();