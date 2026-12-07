/* SOURCE BUILD · GOD session preview. No authentication or system actions. */
"use strict";

const byId = (id) => document.getElementById(id);
const body = document.body;
const screens = ["lock", "login", "accounts", "desktop", "saver"];
const focusTarget = {lock: "open", login: "demo", accounts: "return-login", desktop: "start", saver: "wake"};
const motion = matchMedia("(prefers-reduced-motion: reduce)");
let mediaUrl = null;
let startY = null;
const previewOptions = new URLSearchParams(location.search);
const installedSession = previewOptions.get("session") === "xfce";
const remoteRendering = previewOptions.get("render") === "rdp";
const defaultQuality = remoteRendering ? "low" : "medium";
const corners = ["bottom-left", "top-left", "top-right", "bottom-right"];
let clockMode;
let corner = 0;
let positionSince = Date.now();
let lastActivity = Date.now();
let pointerPosition;
let saverPointer;
let refreshWater = () => {};

function positionClock(now) {
  const block = byId("clock-block");
  const mode = byId("clock-position").value;
  const dynamic = mode === "wander" || mode === "random";
  if (mode !== clockMode) {
    clockMode = mode;
    block.dataset.mode = mode;
    corner = dynamic ? 0 : corners.indexOf(mode);
    if (mode === "random" && !motion.matches) corner = Math.floor(Math.random() * corners.length);
    positionSince = now;
  }
  if (dynamic && !motion.matches && !block.hidden &&
      now - positionSince >= Number(byId("clock-interval").value) * 1000) {
    const offset = mode === "wander" ? 1 : 1 + Math.floor(Math.random() * (corners.length - 1));
    corner = (corner + offset) % corners.length;
    positionSince = now;
  }
  block.dataset.position = corners[Math.max(0, corner)];
}

function saverActive() {
  return body.dataset.screen === "saver";
}

function backgroundVisible() {
  return !saverActive() || ["water", "water-clock"].includes(body.dataset.saver);
}

function startSaver() {
  const mode = byId("saver-mode").value;
  if (mode === "off" || saverActive()) return;
  body.dataset.saver = mode;
  saverPointer = pointerPosition;
  byId("settings").open = false;
  show("saver");
}

function registerActivity() {
  lastActivity = Date.now();
  if (saverActive()) {
    show(installedSession ? "desktop" : "lock");
    return true;
  }
  return false;
}

function tick() {
  const now = Date.now();
  clock();
  positionClock(now);
  if (!document.hidden && !byId("settings").open &&
      now - lastActivity >= Number(byId("saver-delay").value) * 1000) {
    startSaver();
  }
}

function show(name, focus = true) {
  setStartMenu(false);
  setNotifications(false);
  if (name === "desktop") byId("desktop-account").textContent = installedSession ? "GOD Desktop (Xfce)" : byId("account").textContent;
  body.dataset.screen = name;
  for (const screen of screens) byId(screen).hidden = screen !== name;
  byId("clock-block").hidden = !(name === "lock" || name === "login" ||
    name === "saver" && ["clock", "water-clock"].includes(body.dataset.saver));
  applyOptions();
  refreshWater();
  if (focus) byId(focusTarget[name]).focus();
}

function clock() {
  const now = new Date();
  const locale = byId("locale").value;
  const timeZone = byId("zone").value.trim() || undefined;
  try {
    byId("clock").textContent = new Intl.DateTimeFormat(locale, {
      timeZone, hour: "2-digit", minute: "2-digit", hourCycle: "h23",
    }).format(now);
    byId("clock").dateTime = now.toISOString();
    byId("task-clock").textContent = byId("clock").textContent;
    byId("task-clock").dateTime = byId("clock").dateTime;
    byId("task-date").textContent = new Intl.DateTimeFormat(locale, {
      timeZone, day: "2-digit", month: "2-digit", year: "numeric",
    }).format(now);
    byId("task-language").textContent = locale.split("-")[0].toUpperCase();
    byId("date").textContent = new Intl.DateTimeFormat(locale, {
      timeZone, weekday: "long", day: "numeric", month: "long",
    }).format(now);
    byId("zone").removeAttribute("aria-invalid");
  } catch (error) {
    if (!(error instanceof RangeError)) throw error;
    byId("zone").setAttribute("aria-invalid", "true");
  }
}

function clearMedia() {
  byId("video").pause();
  for (const id of ["video", "image"]) {
    byId(id).hidden = true;
    byId(id).removeAttribute("src");
  }
  if (mediaUrl) URL.revokeObjectURL(mediaUrl);
  mediaUrl = null;
  byId("water").hidden = false;
}

function applyOptions() {
  body.style.setProperty("--blur", byId("blur").value + "px");
  body.style.setProperty("--density", byId("density").value / 100);
  body.style.setProperty("--clock-scale", byId("clock-size").value / 100);
  body.dataset.taskbar = byId("taskbar-style").value;
  byId("clock-interval").disabled = !["wander", "random"].includes(byId("clock-position").value);
  const saverEnabled = byId("saver-mode").value !== "off";
  byId("saver-delay").disabled = !saverEnabled;
  byId("preview-saver").disabled = !saverEnabled;
  positionClock(Date.now());
  if (!backgroundVisible() || motion.matches || byId("quality").value === "static") {
    byId("video").pause();
    const file = byId("media").files[0];
    if (file && file.type === "image/gif") clearMedia();
  } else if (!byId("video").hidden && !document.hidden) {
    byId("video").play().catch(() => {
      byId("message").textContent = "Das Video konnte nicht automatisch starten.";
    });
  }
  clock();
}

function loadMedia() {
  clearMedia();
  byId("message").textContent = "";
  const file = byId("media").files[0];
  if (!file) return;
  if (file.type === "image/gif" && (motion.matches || byId("quality").value === "static")) {
    byId("message").textContent = "Animierte GIFs sind in der statischen Darstellung deaktiviert.";
    return;
  }
  const imageTypes = ["image/jpeg", "image/png", "image/webp", "image/gif"];
  const videoTypes = ["video/mp4", "video/webm"];
  const id = imageTypes.includes(file.type) ? "image" : videoTypes.includes(file.type) ? "video" : null;
  if (!id) {
    byId("message").textContent = "Dieses Dateiformat wird nicht unterstützt.";
    return;
  }
  mediaUrl = URL.createObjectURL(file);
  const media = byId(id);
  media.onerror = () => {
    clearMedia();
    byId("message").textContent = "Datei nicht abspielbar. Der Standardhintergrund wurde wiederhergestellt.";
  };
  media.src = mediaUrl;
  media.hidden = false;
  byId("water").hidden = true;
  applyOptions();
}

function initWater() {
  const canvas = byId("water");
  const gl = canvas.getContext("webgl", {alpha: false, antialias: false});
  if (!gl) {
    canvas.style.visibility = "hidden";
    return;
  }
  const vertex = "attribute vec2 point; void main(){gl_Position=vec4(point,0.,1.);}";
  const fragment = `
    precision mediump float;
    uniform vec2 size;
    uniform float t;
    float wave(vec2 p) {
      // Interference of broad, curved swells and smaller surface ripples.
      vec2 warp=vec2(sin(p.y*.38+p.x*.25+t*.22),sin(p.x*.53-p.y*.31+t*.17));
      vec2 q=p+warp*.63;
      float swell=sin(dot(q,vec2(.72,1.43))+t*.72)*.52
                 +sin(dot(q,vec2(-.81,1.12))-t*.57)*.34
                 +sin(dot(q,vec2(1.48,1.67))+t*.44)*.19;
      float ripples=sin(dot(q,vec2(2.4,-3.9))+t*.89)*.09
                   +sin(dot(q,vec2(5.1,3.8))-t*.93)*.055
                   +sin(dot(q,vec2(-7.3,5.3))+t*1.12)*.024;
      return swell+ripples;
    }
    void main() {
      vec2 uv=gl_FragCoord.xy/size;
      float distanceToWater=1./(1.16-uv.y);
      vec2 p=vec2((uv.x-.5)*size.x/size.y*distanceToWater*5.,distanceToWater*4.);
      float h=wave(p);
      float stepSize=mix(.035,.14,smoothstep(.57,1.,uv.y));
      vec2 slope=vec2(wave(p+vec2(stepSize,0.))-h,wave(p+vec2(0.,stepSize))-h)/stepSize;
      vec3 n=normalize(vec3(-slope.x*.32,1.,-slope.y*.29));
      vec3 v=normalize(vec3((.5-uv.x)*.58,.48-uv.y*.33,-1.));
      vec3 r=reflect(-v,n);
      vec3 sunset=normalize(vec3(.28,.28,1.));
      float mirror=max(0.,dot(r,sunset));
      float path=exp(-pow((uv.x-.66)*2.65,2.));
      float warm=(pow(mirror,24.)*.20+pow(mirror,100.)*1.35)*path;
      float fresnel=.035+.965*pow(1.-clamp(dot(n,v),0.,1.),5.);
      vec3 water=mix(vec3(.018,.021,.037),vec3(.17,.133,.244),fresnel);
      water+=vec3(.095,.086,.14)*max(0.,h*.43+slope.y*.12+.10);
      water+=warm*vec3(1.,.51,.13)+pow(min(warm,1.),2.)*vec3(.3,.27,.15);
      vec3 haze=mix(vec3(.094,.071,.133),vec3(.20,.13,.105),uv.x);
      water=mix(water,haze,smoothstep(.66,1.,uv.y)*.96);
      water*=.96-.28*pow(abs(uv.x-.5)*1.6,2.);
      gl_FragColor=vec4(water,1.);
    }`;
  function shader(type, source) {
    const handle = gl.createShader(type);
    gl.shaderSource(handle, source);
    gl.compileShader(handle);
    if (!gl.getShaderParameter(handle, gl.COMPILE_STATUS)) throw new Error("Shader nicht verfügbar");
    return handle;
  }
  let program;
  try {
    program = gl.createProgram();
    gl.attachShader(program, shader(gl.VERTEX_SHADER, vertex));
    gl.attachShader(program, shader(gl.FRAGMENT_SHADER, fragment));
    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) throw new Error("WebGL-Programm nicht verfügbar");
  } catch (error) {
    canvas.style.visibility = "hidden";
    return;
  }
  const buffer = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1, 3,-1, -1,3]), gl.STATIC_DRAW);
  gl.useProgram(program);
  const point = gl.getAttribLocation(program, "point");
  gl.enableVertexAttribArray(point);
  gl.vertexAttribPointer(point, 2, gl.FLOAT, false, 0, 0);
  const size = gl.getUniformLocation(program, "size");
  const time = gl.getUniformLocation(program, "t");
  let timer;
  function draw() {
    clearTimeout(timer);
    if (document.hidden || !backgroundVisible() || canvas.hidden || gl.isContextLost()) return;
    const quality = byId("quality").value;
    const fixed = motion.matches || quality === "static";
    const low = quality === "low";
    const scale = low ? .45 : .75;
    const width = Math.max(1, Math.min(1200, Math.round(canvas.clientWidth * scale)));
    const height = Math.max(1, Math.min(900, Math.round(width * canvas.clientHeight / Math.max(1, canvas.clientWidth))));
    if (canvas.width !== width || canvas.height !== height) {
      canvas.width = width;
      canvas.height = height;
    }
    gl.viewport(0, 0, width, height);
    gl.uniform2f(size, width, height);
    gl.uniform1f(time, fixed ? 0 : (performance.now() / 1000) % 2048);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    if (!fixed) timer = setTimeout(draw, low ? 83 : 42);
  }
  canvas.addEventListener("webglcontextlost", () => { canvas.style.visibility = "hidden"; });
  for (const event of ["resize", "visibilitychange"]) window.addEventListener(event, draw);
  byId("quality").addEventListener("change", draw);
  byId("media").addEventListener("change", draw);
  byId("defaults").addEventListener("click", draw);
  byId("image").addEventListener("error", draw);
  byId("video").addEventListener("error", draw);
  motion.addEventListener("change", draw);
  document.addEventListener("visibilitychange", draw);
  refreshWater = draw;
  draw();
}

const folders = {
  home: ["Persönlich", ["Dokumente", "Bilder", "GOD-Projekte"]],
  documents: ["Dokumente", ["Willkommen.txt", "GOD-Roadmap.md"]],
  pictures: ["Bilder", ["Liquid Black Gold.jpg", "Apollo-Wallpaper.png"]],
};
const desktopApps = {files: "Dateien", system: "System", notes: "Notizen", calculator: "Rechner"};
let currentApp = "files";
const taskbarKey = "god-preview-taskbar";

function taskbarPreference(value) {
  try {
    if (value) localStorage.setItem(taskbarKey, value);
    return localStorage.getItem(taskbarKey);
  } catch (error) {
    return null;
  }
}

function updateAppSearch() {
  const term = byId("app-search").value.trim().toLocaleLowerCase("de");
  let found = false;
  for (const button of byId("start-menu").querySelectorAll("button")) {
    button.hidden = !button.textContent.toLocaleLowerCase("de").includes(term);
    found = found || !button.hidden;
  }
  byId("search-message").hidden = found;
}

function setNotifications(open) {
  byId("notification-panel").hidden = !open;
  byId("task-notifications").setAttribute("aria-expanded", String(open));
}

function setStartMenu(open) {
  byId("start-menu").hidden = !open;
  byId("start").setAttribute("aria-expanded", String(open));
  byId("task-search").setAttribute("aria-expanded", String(open));
  if (open) setNotifications(false);
  else if (byId("app-search").value) {
    byId("app-search").value = "";
    updateAppSearch();
  }
}

function showFolder(folder) {
  const [title, names] = folders[folder];
  byId("folder-title").textContent = title;
  const items = names.map((name) => {
    const item = document.createElement("li");
    item.textContent = name;
    return item;
  });
  byId("file-list").replaceChildren(...items);
  for (const button of byId("desktop").querySelectorAll("[data-folder]")) {
    if (button.dataset.folder === folder) button.setAttribute("aria-current", "true");
    else button.removeAttribute("aria-current");
  }
}

function updateDesktopWindow(visible) {
  byId("desktop-window").hidden = !visible;
  for (const button of byId("desktop").querySelectorAll(".task-apps [data-app]")) {
    button.setAttribute("aria-pressed", String(visible && button.dataset.app === currentApp));
  }
}

function openDesktopApp(app) {
  currentApp = app;
  byId("window-title").textContent = desktopApps[app];
  for (const name of Object.keys(desktopApps)) byId(name + "-content").hidden = name !== app;
  setStartMenu(false);
  updateDesktopWindow(true);
  byId("minimize-window").focus();
}

byId("start").addEventListener("click", () => {
  const open = byId("start-menu").hidden;
  setStartMenu(open);
  if (open) byId("start-menu").querySelector("button").focus();
});
byId("task-search").addEventListener("click", () => {
  setStartMenu(true);
  byId("app-search").focus();
});
byId("app-search").addEventListener("input", updateAppSearch);
byId("task-notifications").addEventListener("click", () => {
  const open = byId("notification-panel").hidden;
  setStartMenu(false);
  setNotifications(open);
});
byId("show-desktop").addEventListener("click", () => updateDesktopWindow(false));
byId("taskbar-style").addEventListener("change", () => {
  taskbarPreference(byId("taskbar-style").value);
  setStartMenu(false);
  setNotifications(false);
  applyOptions();
});
byId("calculate").addEventListener("click", () => {
  const left = byId("number-first").valueAsNumber;
  const right = byId("number-second").valueAsNumber;
  const operation = byId("calculation").value;
  const operations = {add: () => left + right, subtract: () => left - right,
    multiply: () => left * right, divide: () => left / right};
  let message = "Bitte zwei Zahlen eingeben.";
  if (Number.isFinite(left) && Number.isFinite(right)) {
    const result = operations[operation]();
    message = operation === "divide" && right === 0 ? "Division durch null ist nicht definiert."
      : Number.isFinite(result) ? String(result) : "Ergebnis außerhalb des Zahlenbereichs.";
  }
  byId("result").textContent = message;
});
byId("desktop").addEventListener("click", (event) => {
  const app = event.target.closest("[data-app]");
  const folder = event.target.closest("[data-folder]");
  if (app) openDesktopApp(app.dataset.app);
  else if (folder) showFolder(folder.dataset.folder);
  else if (!event.target.closest("#start, #start-menu, #task-search")) setStartMenu(false);
  if (!event.target.closest("#task-notifications, #notification-panel")) setNotifications(false);
});
byId("minimize-window").addEventListener("click", () => {
  updateDesktopWindow(false);
  byId("start").focus();
});
byId("close-window").addEventListener("click", () => {
  if (currentApp === "files") showFolder("home");
  updateDesktopWindow(false);
  byId("start").focus();
});
for (const id of ["desktop-display", "system-display", "start-display"]) {
  byId(id).addEventListener("click", () => {
    setStartMenu(false);
    byId("settings").open = true;
    byId("settings").querySelector("summary").focus();
  });
}

for (const [id, screen] of Object.entries({
  open: "login", switch: "accounts", "return-login": "login",
  "return-lock": "lock", demo: "desktop", relock: "lock",
})) byId(id).addEventListener("click", () => show(screen));

for (const button of document.querySelectorAll("[data-account]")) {
  button.addEventListener("click", () => {
    byId("account").textContent = button.dataset.account;
    byId("avatar").textContent = button.dataset.account.charAt(0);
    show("login");
  });
}
byId("settings").addEventListener("input", () => {
  lastActivity = Date.now();
  applyOptions();
});
byId("preview-saver").addEventListener("click", startSaver);
byId("saver").addEventListener("click", (event) => {
  event.stopPropagation();
  registerActivity();
});
document.addEventListener("pointermove", (event) => {
  pointerPosition = [event.clientX, event.clientY];
  if (saverActive()) {
    if (!saverPointer) saverPointer = pointerPosition;
    if (Math.hypot(event.clientX - saverPointer[0], event.clientY - saverPointer[1]) < 6) return;
  }
  registerActivity();
}, {passive: true});
document.addEventListener("pointerdown", () => { lastActivity = Date.now(); }, {passive: true});
byId("media").addEventListener("change", loadMedia);
byId("defaults").addEventListener("click", () => {
  for (const [id, value] of Object.entries({
    "taskbar-style": "simple", quality: defaultQuality, locale: "de-DE", zone: "", "clock-size": "100",
    "clock-position": "bottom-left", "clock-interval": "15",
    "saver-mode": "off", "saver-delay": "60", blur: "16", density: "52", media: "",
  })) byId(id).value = value;
  clearMedia();
  taskbarPreference("simple");
  byId("message").textContent = "";
  applyOptions();
});
byId("zone").addEventListener("change", () => {
  byId("message").textContent = byId("zone").getAttribute("aria-invalid") === "true"
    ? "Unbekannte Zeitzone. Beispiel: Europe/Berlin." : "";
});
document.querySelector("main").addEventListener("click", (event) => {
  if (body.dataset.screen === "lock" && !event.target.closest("button")) show("login");
});
document.addEventListener("keydown", (event) => {
  if (registerActivity()) {
    event.preventDefault();
    return;
  }
  if (event.key === "Escape" && body.dataset.screen === "desktop" && !byId("start-menu").hidden) {
    setStartMenu(false);
    byId("start").focus();
    return;
  }
  if (event.repeat || event.defaultPrevented || event.altKey || event.ctrlKey || event.metaKey ||
      event.target.closest("button, a, input, select, details") || event.key.length !== 1 && event.key !== "Enter") return;
  if (body.dataset.screen === "lock") show("login");
});
const main = document.querySelector("main");
main.addEventListener("touchstart", (event) => { startY = event.changedTouches[0].clientY; }, {passive: true});
main.addEventListener("touchend", (event) => {
  if (body.dataset.screen === "lock" && startY !== null &&
      (startY - event.changedTouches[0].clientY > 35 || !event.target.closest("button"))) show("login");
  startY = null;
}, {passive: true});
motion.addEventListener("change", applyOptions);
document.addEventListener("visibilitychange", () => {
  if (document.hidden) byId("video").pause();
  else {
    lastActivity = Date.now();
    applyOptions();
  }
});
window.addEventListener("pagehide", clearMedia);
byId("quality").value = defaultQuality;
const selectedTaskbar = previewOptions.get("taskbar") || taskbarPreference();
byId("taskbar-style").value = selectedTaskbar === "expanded" ? "expanded" : "simple";
byId("relock").hidden = installedSession;
show(installedSession || previewOptions.get("screen") === "desktop" ? "desktop" : "lock", false);
setInterval(tick, 1000);
initWater();
