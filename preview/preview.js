"use strict";

const { cast, expressions } = window.portraitArt;
const svg = document.querySelector("#portrait");
const drawing = document.querySelector("#drawing");
const layerSelect = document.querySelector("#layer");
const motionButton = document.querySelector("#motion");
const talkButton = document.querySelector("#talk");
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
const ns = "http://www.w3.org/2000/svg";
let current;
let parts = [];
let expression = "neutral";
let motion = !reducedMotion.matches;
let talk = false;
let start = performance.now();

function buttons(container, entries, change) {
  return entries.map(([value, title]) => {
    const button = document.createElement("button");
    button.type = "button";
    button.textContent = title;
    button.setAttribute("aria-pressed", "false");
    button.addEventListener("click", () => change(value));
    container.append(button);
    return [value, button];
  });
}

function pressed(entries, active) {
  for (const [value, button] of entries) {
    button.setAttribute("aria-pressed", value === active);
  }
}

const castButtons = buttons(document.querySelector("#cast"), cast.map(person => [person.id, person.name]), choose);
const expressionButtons = buttons(document.querySelector("#expressions"), Object.entries(expressions), setExpression);

function choose(id) {
  current = cast.find(person => person.id === id);
  pressed(castButtons, id);
  document.querySelector("#name").textContent = current.name;
  document.querySelector("#age").textContent = `${current.age} 岁 · ${current.age <= 18 ? "高中" : "大学"}生`;
  document.querySelector("#story").textContent = current.story;
  document.documentElement.style.setProperty("--accent", current.colors[3]);
  const swatches = current.colors.map(color => {
    const swatch = document.createElement("span");
    swatch.className = "swatch";
    swatch.title = color;
    swatch.style.backgroundColor = color;
    return swatch;
  });
  document.querySelector("#palette").replaceChildren(...swatches);
  svg.querySelector("defs").innerHTML = current.defs;
  layerSelect.replaceChildren(new Option("完整合成", ""));
  parts = current.layers.map(layer => {
    const node = document.createElementNS(ns, "g");
    node.dataset.layer = layer.id;
    layerSelect.add(new Option(layer.part, layer.id));
    return { ...layer, node };
  });
  drawing.replaceChildren(...parts.map(part => part.node));
  setExpression("neutral");
}

function setExpression(value) {
  expression = value;
  pressed(expressionButtons, value);
  document.querySelector("#portrait-name").textContent = `${current.name} · ${expressions[expression]}`;
  document.querySelector("#download").href = `../characters/${current.id}/expressions/${expression}.svg`;
  draw(performance.now());
}

function draw(now) {
  const seconds = (now - start) / 1000;
  const breathing = motion ? Math.sin(seconds * 1.6) : 0;
  const sway = motion ? Math.sin(seconds * 0.95) : 0;
  const blink = motion && expression !== "happy" && (seconds % 4.3) > 4.16;
  const closedEyes = blink || expression === "blink" || expression === "happy";
  const speech = ["ajar", "open", "ajar", expression][Math.floor(seconds * 8) % 4];
  const rise = -2 * breathing;

  for (const part of parts) {
    const { id, group, node, variants, art } = part;
    const eye = group.startsWith("eye_");
    const head = eye || group === "head";
    const selected = layerSelect.value;
    const inspect = selected !== "";
    const hiddenEye = closedEyes && eye && !id.startsWith("lid_upper_");
    node.style.display = (inspect ? id !== selected : hiddenEye) ? "none" : "";
    const variant = id === "mouth" && talk && !inspect ? speech :
      blink && !inspect && id.startsWith("lid_upper_") ? "blink" : expression;
    const content = variants[variant] ?? art;
    if (part.content !== content) {
      node.innerHTML = content;
      part.content = content;
    }
    const transform = inspect ? "" : head ? `translate(0 ${rise}) rotate(${sway * 1.7} 210 258)` :
      id === "bottom" ? "" : `translate(0 ${rise})`;
    node.setAttribute("transform", transform);
  }
}

let frameId = null;
function refresh(now) {
  frameId = null;
  draw(now);
  if (motion || talk) frameId = requestAnimationFrame(refresh);
}

function updateAnimation() {
  motionButton.setAttribute("aria-pressed", motion);
  talkButton.setAttribute("aria-pressed", talk);
  if (frameId !== null) cancelAnimationFrame(frameId);
  start = performance.now();
  refresh(start);
}

motionButton.addEventListener("click", () => { motion = !motion; updateAnimation(); });
talkButton.addEventListener("click", () => { talk = !talk; updateAnimation(); });
reducedMotion.addEventListener("change", event => { motion = !event.matches; updateAnimation(); });
layerSelect.addEventListener("change", () => draw(performance.now()));
choose(cast[0].id);
updateAnimation();
