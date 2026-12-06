/* SOURCE BUILD · GOD session preview. No authentication or system actions. */
"use strict";

const byId = (id) => document.getElementById(id);
const body = document.body;
const screens = ["lock", "login", "accounts", "desktop"];
const focusTarget = {lock: "open", login: "demo", accounts: "return-login", desktop: "relock"};
const motion = matchMedia("(prefers-reduced-motion: reduce)");
let mediaUrl = null;
let startY = null;

function show(name, focus = true) {
  body.dataset.screen = name;
  for (const screen of screens) byId(screen).hidden = screen !== name;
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
  body.dataset.clockPosition = byId("clock-position").value;
  if (motion.matches || byId("quality").value === "static") {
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
      return sin(p.x*1.6+p.y*1.9+t*.62)*.42
           + sin(p.x*2.9-p.y*2.1-t*.54)*.27
           + sin(p.x*.9+p.y*4.4+t*.81)*.20
           + sin(p.x*7.7+p.y*5.2-t*.94)*.09
           + sin(p.x*10.4-p.y*8.6+t*.67)*.04;
    }
    void main() {
      vec2 uv=gl_FragCoord.xy/size;
      float depth=1./max(.15,1.08-uv.y);
      vec2 p=vec2((uv.x-.5)*size.x/size.y*depth*5.,depth*4.);
      float h=wave(p);
      vec2 slope=vec2(wave(p+vec2(.045,0.))-h,wave(p+vec2(0.,.045))-h)/.045;
      vec3 n=normalize(vec3(-slope.x*.34,1.,-slope.y*.32));
      vec3 v=normalize(vec3((.5-uv.x)*.46,.51-uv.y*.35,-1.));
      vec3 r=reflect(-v,n);
      float streak=clamp(1.-abs(r.x-.31)*1.48-abs(r.y-.32)*1.12,0.,1.);
      float warm=pow(streak,9.)*exp(-pow((uv.x-.66)*2.65,2.));
      float sheen=pow(max(0.,1.-dot(n,v)),2.8);
      vec3 water=mix(vec3(.025,.027,.049),vec3(.11,.085,.17),sheen);
      water+=vec3(.12,.10,.19)*max(0.,h*.47+slope.y*.09+.06);
      water+=warm*vec3(1.,.51,.15)+pow(warm,3.)*vec3(.39,.28,.16);
      vec3 haze=mix(vec3(.12,.095,.15),vec3(.26,.17,.13),uv.x);
      water=mix(water,haze,smoothstep(.70,1.,uv.y)*.71);
      water*=.92-.26*pow(abs(uv.x-.5)*1.65,2.);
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
    if (document.hidden || canvas.hidden || gl.isContextLost()) return;
    const quality = byId("quality").value;
    const fixed = motion.matches || quality === "static";
    const low = quality === "low";
    const scale = low ? .45 : .75;
    const width = Math.max(1, Math.min(1200, Math.round(canvas.clientWidth * scale)));
    const height = Math.max(1, Math.round(width * canvas.clientHeight / Math.max(1, canvas.clientWidth)));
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
  draw();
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
byId("settings").addEventListener("input", applyOptions);
byId("media").addEventListener("change", loadMedia);
byId("defaults").addEventListener("click", () => {
  for (const [id, value] of Object.entries({
    quality: "medium", locale: "de-DE", zone: "", "clock-size": "100",
    "clock-position": "bottom", blur: "16", density: "52", media: "",
  })) byId(id).value = value;
  clearMedia();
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
  if (event.defaultPrevented || event.altKey || event.ctrlKey || event.metaKey ||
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
  else applyOptions();
});
window.addEventListener("pagehide", clearMedia);
show("lock", false);
applyOptions();
setInterval(clock, 1000);
initWater();
