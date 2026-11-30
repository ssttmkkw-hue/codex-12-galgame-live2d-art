"use strict";

const { cast, expressions, closedExpressions } = window.portraitArt;
const svg = document.querySelector("#portrait");
const drawing = document.querySelector("#drawing");
const layerSelect = document.querySelector("#layer");
const motionButton = document.querySelector("#motion");
const talkButton = document.querySelector("#talk");
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
const ns = "http://www.w3.org/2000/svg";
const expressionTilts = {
  shy: -2, puzzled: 4, tearful: -2.5, determined: 1.5, knowing: 2.5, squint: -1.5,
  sleepy: 3, awkward: -3, pout: -4, delighted: 2,
  skeptical: 3.5, flustered: -2, listening: 2, tearful_smile: -1.5,
  stifled_laugh: -2, sigh: 1, realization: -1, wry_smile: 2.5, hesitant: 1.4, proud: -2.8,
  called: 1.5, soft_laugh: -1.4, anticipation: -.9,
};
const blinkTimes = [2.8, 6.7, 7.14, 11.9];
const speech = ["expression", "ajar", "open", "ajar", "expression", "ajar", "expression", "expression"];
let current;
let parts = [];
let expression = "neutral";
let motion = !reducedMotion.matches;
let talk = false;
let start = performance.now();
let speechStart = start;
let expressionStart = start;
let lastDraw = start;
let pointer = null;
let gazeX = 0;
let gazeY = 0;
let tilt = 0;
let delayedHeadAngle = 0;
let headTurn = 0;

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
  tilt = 0;
  headTurn = 0;
  delayedHeadAngle = 0;
  gazeX = 0;
  gazeY = 0;
  setExpression("neutral");
}

function setExpression(value) {
  expression = value;
  expressionStart = performance.now();
  pressed(expressionButtons, value);
  document.querySelector("#portrait-name").textContent = `${current.name} · ${expressions[expression]}`;
  document.querySelector("#download").href = `../characters/${current.id}/expressions/${expression}.svg`;
  draw(expressionStart);
}

function smoothStep(progress) {
  const t = Math.max(0, Math.min(1, progress));
  return t * t * (3 - 2 * t);
}

function draw(now) {
  const seconds = (now - start) / 1000;
  const selected = layerSelect.value;
  const inspect = selected !== "";
  const breathing = motion ? (1 - Math.cos(seconds * 1.6)) / 2 : 0;
  const sway = motion ? Math.sin(seconds * 0.95) : 0;
  const animate = motion && !inspect;
  const blinkTime = seconds % 15;
  const blinkStart = animate && blinkTimes.find(time => blinkTime >= time && blinkTime < time + .26);
  const blinkPhase = blinkStart ? (blinkTime - blinkStart) / .26 : 0;
  const blink = blinkPhase < .36
    ? Math.sin(Math.PI / 2 * blinkPhase / .36) ** 2
    : Math.sin(Math.PI / 2 * (1 - blinkPhase) / .64) ** 2;
  const speechStep = Math.floor(Math.max(0, now - speechStart) / 100) % speech.length;
  const mouth = speech[speechStep] === "expression" ? expression : speech[speechStep];
  const [headX, headY] = current.groupPivots.head;
  const [waistX, waistY] = current.groupPivots.body;
  const reactionTime = Math.max(0, now - expressionStart);
  // Offset the authored sidelong gaze until it reaches the caller, then turn the head.
  const turnToCall = animate && expression === "called";
  const callGaze = turnToCall ? 7 * (smoothStep(reactionTime / 150) - 1) : 0;
  const callTurn = turnToCall
    ? 2.6 * (smoothStep((reactionTime - 120) / 280) - smoothStep((reactionTime - 490) / 490))
    : 0;
  const laughing = animate && expression === "soft_laugh";
  const laughBeat = laughing ? Math.max(0, Math.min(2, reactionTime / 210)) : 0;
  const chuckle = Math.sin(Math.PI * laughBeat) ** 2 * (1 - .28 * laughBeat);
  const settle = Math.min(1, reactionTime / 560);
  const hesitation = expression === "hesitant"
    ? Math.sin(Math.PI * Math.min(1, reactionTime / 980)) ** 2 : 0;
  const proudLift = expression === "proud"
    ? Math.sin(Math.PI * Math.min(1, reactionTime / 840) ** .72) ** 2 : 0;
  const realization = expression === "realization";
  const anticipating = animate && expression === "anticipation";
  // The eyes lift before the shoulders, which ease back into the breathing cycle.
  const anticipationGaze = anticipating ? 4 * (1 - smoothStep(reactionTime / 180)) : 0;
  const anticipationLift = anticipating
    ? .8 * (smoothStep((reactionTime - 100) / 230) - smoothStep((reactionTime - 450) / 450))
    : 0;
  // One deliberate nod, with the shoulders following the head.
  const agreeing = animate && expression === "assent";
  const assentDip = agreeing
    ? smoothStep((reactionTime - 65) / 195) - smoothStep((reactionTime - 315) / 335)
    : 0;
  const assentShoulders = agreeing
    ? smoothStep((reactionTime - 145) / 170) - smoothStep((reactionTime - 350) / 360)
    : 0;
  const lookingAway = animate && expression === "sheepish";
  const avertEyes = lookingAway ? 1 - smoothStep(reactionTime / 180) : 0;
  const avertHead = lookingAway
    ? smoothStep((reactionTime - 125) / 265) - smoothStep((reactionTime - 515) / 435)
    : 0;
  const encouraging = animate && expression === "encourage";
  const encourageGaze = encouraging ? 2 * (1 - smoothStep(reactionTime / 160)) : 0;
  const encourageLean = encouraging
    ? smoothStep((reactionTime - 120) / 240) - smoothStep((reactionTime - 490) / 450)
    : 0;
  const nod = agreeing ? 1.65 * assentDip : expression === "hesitant" ? hesitation * 1.15 :
    realization || expression === "proud" || expression === "called" || laughing || anticipating || lookingAway || encouraging ? 0 : Math.sin(Math.PI * settle) ** 2;
  const holdWords = animate && expression === "hesitant" && reactionTime >= 420 && reactionTime < 710;
  const mouthVariant = talk && !inspect ? mouth : holdWords ? "neutral" : expression;
  const liftTime = Math.min(1, Math.max(0, (now - expressionStart) / 760));
  const lift = realization ? Math.sin(Math.PI * liftTime ** .6) ** 2 :
    proudLift * .72 + chuckle + anticipationLift;
  const sighTime = Math.min(1, Math.max(0, (now - expressionStart) / 1250));
  const exhale = expression === "sigh" ? Math.sin(Math.PI * sighTime ** .7) ** 2 : 0;
  const stretch = .015 * breathing - .012 * exhale + .009 * lift - .007 * assentShoulders - .009 * encourageLean;
  const rise = (headY - waistY) * stretch;
  const shoulderSkew = .7 * Math.sin(seconds * .72) - .9 * encourageLean;
  const neckShift = (headY - waistY) * Math.tan(shoulderSkew * Math.PI / 180);
  const targetX = pointer ? pointer.x : 1.6 * Math.sin(seconds * .8);
  const targetY = pointer ? pointer.y : .7 * Math.sin(seconds * .58);
  const elapsed = Math.max(0, now - lastDraw);
  const follow = 1 - Math.exp(-elapsed / 95);
  gazeX = animate ? gazeX + (targetX - gazeX) * follow : 0;
  gazeY = animate ? gazeY + (targetY - gazeY) * follow : 0;
  const targetTilt = (expressionTilts[expression] ?? 0) * (turnToCall ? smoothStep((reactionTime - 120) / 280) : 1) + gazeX * .32;
  tilt = animate ? tilt + (targetTilt - tilt) * (1 - Math.exp(-elapsed / 180)) : 0;
  // Let the eyes lead before the head follows around the neck pivot.
  const turnFollow = 1 - Math.exp(-elapsed / 220);
  headTurn = animate ? headTurn + (gazeX + callTurn - avertHead * 2.6 - headTurn) * turnFollow : 0;
  const sideScale = 1 - .022 * Math.abs(headTurn) / 3.4;
  const headAngle = tilt + sway * 1.7 + callTurn * .65 - chuckle * 1.25 - avertHead * 2.2 + encourageLean * 2.1;
  delayedHeadAngle = animate
    ? delayedHeadAngle + (headAngle - delayedHeadAngle) * (1 - Math.exp(-elapsed / 230))
    : headAngle;
  lastDraw = now;

  for (const part of parts) {
    const { id, group, node, variants, art, hiddenIn, pivot } = part;
    const eye = group.startsWith("eye_");
    const head = eye || group === "head";
    const brow = id.startsWith("brow_");
    const upperLid = id.startsWith("lid_upper_");
    const staticClosed = closedExpressions.includes(expression) ||
      (expression === "wink" && group === "eye_right");
    const browSideClosed = expression === "wink" && id === "brow_right";
    const eyeBlink = eye && !staticClosed ? blink : 0;
    const useClosedLid = eyeBlink > .87;
    const hidden = hiddenIn.includes(expression) || (useClosedLid && !upperLid);
    node.style.display = (inspect ? id !== selected : hidden) ? "none" : "";
    const variant = id === "mouth" ? mouthVariant :
      useClosedLid && upperLid ? "blink" : expression;
    const content = variants[variant] ?? art;
    if (part.content !== content) {
      node.innerHTML = content;
      part.content = content;
    }
    if (id.startsWith("iris_") || id.startsWith("glint_")) {
      const gaze = node.firstElementChild.firstElementChild;
      if (motion && !inspect && !hidden) {
        gaze.setAttribute("transform", `translate(${gazeX + callGaze + avertEyes * 8} ${gazeY + anticipationGaze - assentDip * 1.8 - avertEyes * 3 + encourageGaze})`);
      } else {
        gaze.removeAttribute("transform");
      }
    }
    const transforms = [];
    if (animate && id !== "bottom") {
      if (head) {
        transforms.push(`translate(${neckShift} ${rise + assentDip * 2.8 + avertHead * 1.4})`);
        transforms.push(`rotate(${headAngle} ${headX} ${headY})`);
        transforms.push(
          `translate(${headX} ${headY})`,
          `skewX(${-headTurn * .7})`,
          `scale(${sideScale} ${1 - nod * .024 + lift * .019})`,
          `translate(${-headX} ${-headY})`,
        );
      } else {
        transforms.push(
          `translate(${waistX} ${waistY})`,
          `scale(1 ${1 + stretch}) skewX(${shoulderSkew})`,
          `translate(${-waistX} ${-waistY})`,
        );
      }
      const hairSway = current.hairSway[id];
      if (hairSway) {
        const [x, y] = pivot;
        const phase = id === "hair_left" ? .85 : .45;
        const trailingAngle = delayedHeadAngle - headAngle;
        const flutter = .38 * Math.sin(seconds * 1.3 - phase);
        transforms.push(`rotate(${(trailingAngle + flutter) * hairSway} ${x} ${y})`);
      }
      if (brow) {
        const dip = staticClosed || browSideClosed ? 0 : blink * 1.25;
        transforms.push(`translate(0 ${dip - nod * .95 - lift * 1.9 + gazeY * .2})`);
      }
      if (eyeBlink && !useClosedLid) {
        const y = pivot[1];
        transforms.push(`translate(0 ${y}) scale(1 ${1 - eyeBlink}) translate(0 ${-y})`);
      }
    }
    node.setAttribute("transform", transforms.join(" "));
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
  refresh(performance.now());
}

function setMotion(enabled) {
  motion = enabled;
  start = performance.now();
  updateAnimation();
}

motionButton.addEventListener("click", () => setMotion(!motion));
talkButton.addEventListener("click", () => {
  talk = !talk;
  if (talk) speechStart = performance.now();
  updateAnimation();
});
reducedMotion.addEventListener("change", event => setMotion(!event.matches));
layerSelect.addEventListener("change", () => draw(performance.now()));
svg.addEventListener("pointermove", event => {
  if (event.pointerType !== "mouse") return;
  const point = new DOMPoint(event.clientX, event.clientY)
    .matrixTransform(svg.getScreenCTM().inverse());
  const clamp = value => Math.max(-1, Math.min(1, value));
  pointer = {
    x: 3.4 * clamp((point.x - 210) / 170),
    y: 2 * clamp((point.y - 188) / 170),
  };
});
svg.addEventListener("pointerleave", () => { pointer = null; });
choose(cast[0].id);
updateAnimation();
