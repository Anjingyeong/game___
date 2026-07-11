"use strict";

const canvas = document.querySelector("#scene");
const context = canvas.getContext("2d");
const debug = {
  yaw: document.querySelector("#yaw"),
  pitch: document.querySelector("#pitch"),
  countdown: document.querySelector("#countdown"),
  mode: document.querySelector("#mode"),
  target: document.querySelector("#target"),
};

const camera = { yaw: 0, pitch: 0 };
const horizontalFov = 92;
const verticalFov = 58;
const schedule = [3, 6, 9, 12, 15];
const targets = [
  { id: "left-120", label: "LEFT TARGET", yaw: -120, pitch: 0, from: 0, to: 6, hitAt: 3, color: "#00c8ff" },
  { id: "right-120", label: "RIGHT TARGET", yaw: 120, pitch: 0, from: 0, to: 6, hitAt: 3, color: "#ff4fc3" },
  { id: "up-060", label: "UP TARGET", yaw: 0, pitch: 60, from: 3, to: 9, hitAt: 6, color: "#b28cff" },
  { id: "down-060", label: "DOWN TARGET", yaw: 0, pitch: -60, from: 3, to: 9, hitAt: 6, color: "#8cffb2" },
  { id: "cat-100", label: "CAT TARGET", yaw: -100, pitch: 0, from: 9, to: 12, hitAt: 9, color: "#ffd85a" },
  { id: "jelly-100", label: "JELLY TARGET", yaw: 100, pitch: 0, from: 9, to: 12, hitAt: 9, color: "#a8ff79" },
  { id: "boss-180", label: "BOSS TARGET", yaw: 180, pitch: 0, from: 12, to: 15, hitAt: 12, color: "#ff365e" },
];

const clamp = (value, low, high) => Math.min(high, Math.max(low, value));
const wrapYaw = (angle) => ((angle + 180) % 360 + 360) % 360 - 180;

function project(yaw, pitch) {
  const relativeYaw = wrapYaw(yaw - camera.yaw);
  const relativePitch = pitch - camera.pitch;
  if (Math.abs(relativeYaw) > horizontalFov / 2 || Math.abs(relativePitch) > verticalFov / 2) return null;
  const x = canvas.width / 2 + Math.tan(relativeYaw * Math.PI / 180) / Math.tan(horizontalFov * Math.PI / 360) * canvas.width / 2;
  const y = canvas.height / 2 - Math.tan(relativePitch * Math.PI / 180) / Math.tan(verticalFov * Math.PI / 360) * canvas.height / 2;
  return { x, y };
}

function phaseAt(seconds) {
  if (seconds < 3) return { mode: "정면 기준", firing: false };
  if (seconds < 6) return { mode: "좌우 동시 피격", firing: true };
  if (seconds < 9) return { mode: "상하 동시 피격", firing: true };
  if (seconds < 12) return { mode: "고양이 / 젤리 구분", firing: true };
  return { mode: "보스 피격 / 완료", firing: true };
}

function drawWorld(seconds) {
  const gradient = context.createLinearGradient(0, 0, 0, canvas.height);
  gradient.addColorStop(0, "#183d56");
  gradient.addColorStop(0.5, "#0b2735");
  gradient.addColorStop(0.501, "#102530");
  gradient.addColorStop(1, "#061116");
  context.fillStyle = gradient;
  context.fillRect(0, 0, canvas.width, canvas.height);

  for (let yaw = -180; yaw <= 180; yaw += 15) {
    const point = project(yaw, 0);
    if (!point) continue;
    context.strokeStyle = yaw % 45 === 0 ? "#5bc9e966" : "#3f92a933";
    context.beginPath();
    context.moveTo(point.x, 0);
    context.lineTo(point.x, canvas.height);
    context.stroke();
  }

  for (let pitch = -60; pitch <= 60; pitch += 15) {
    const point = project(camera.yaw, pitch);
    if (!point) continue;
    context.strokeStyle = pitch === 0 ? "#8ce7ffcc" : "#3f92a955";
    context.lineWidth = pitch === 0 ? 3 : 1;
    context.beginPath();
    context.moveTo(0, point.y);
    context.lineTo(canvas.width, point.y);
    context.stroke();
  }

  for (let yaw = -180; yaw <= 180; yaw += 24) {
    const base = project(yaw, 0);
    const top = project(yaw, 18 + ((yaw + 180) % 40) / 4);
    if (!base || !top) continue;
    context.fillStyle = "#123848";
    context.fillRect(base.x - 22, top.y, 44, base.y - top.y);
    context.fillStyle = "#87e1ff66";
    context.fillRect(base.x - 16, top.y + 15, 8, 8);
    context.fillRect(base.x + 6, top.y + 35, 8, 8);
  }

  const phase = phaseAt(seconds);
  const visible = [];
  for (const target of targets) {
    if (seconds < target.from || seconds >= target.to) continue;
    const point = project(target.yaw, target.pitch);
    if (!point) continue;
    visible.push(target.id);
    const fired = seconds >= target.hitAt;
    const size = fired ? 72 : 52;
    context.fillStyle = fired ? "#ff7a20" : target.color;
    context.fillRect(point.x - size / 2, point.y - size / 2, size, size);
    context.strokeStyle = "#ffffff";
    context.lineWidth = 3;
    context.strokeRect(point.x - size / 2, point.y - size / 2, size, size);
    context.fillStyle = "#ffffff";
    context.font = "bold 18px Malgun Gothic, sans-serif";
    context.textAlign = "center";
    context.fillText(fired ? `${target.label} HIT` : target.label, point.x, point.y + size / 2 + 24);
  }

  context.textAlign = "left";
  context.fillStyle = "#d9f7ff";
  context.font = "bold 24px Malgun Gothic, sans-serif";
  context.fillText(`MODE: ${phase.mode}`, 24, 38);
  context.font = "18px ui-monospace, monospace";
  context.fillText("A/D: yaw   W/S: pitch   mouse drag: yaw + pitch", 24, canvas.height - 26);
  return visible;
}

function updateDebug(seconds, visible) {
  const next = schedule.find((time) => time > seconds) ?? 15;
  const phase = phaseAt(seconds);
  debug.yaw.textContent = `${camera.yaw.toFixed(1)}°`;
  debug.pitch.textContent = `${camera.pitch.toFixed(1)}°`;
  debug.countdown.textContent = `${Math.max(0, next - seconds).toFixed(1)}s`;
  debug.mode.textContent = phase.mode;
  debug.target.textContent = visible.join(", ") || "없음";
}

let startedAt = performance.now();
function frame(now) {
  const seconds = ((now - startedAt) / 1000) % 15;
  const visible = drawWorld(seconds);
  updateDebug(seconds, visible);
  requestAnimationFrame(frame);
}

function moveFromKey(event) {
  const steps = { KeyA: [-8, 0], KeyD: [8, 0], KeyW: [0, 6], KeyS: [0, -6] };
  const step = steps[event.code];
  if (!step) return;
  event.preventDefault();
  camera.yaw = wrapYaw(camera.yaw + step[0]);
  camera.pitch = clamp(camera.pitch + step[1], -80, 80);
}

window.addEventListener("keydown", moveFromKey);

let drag = null;
canvas.addEventListener("pointerdown", (event) => {
  canvas.focus();
  drag = { x: event.clientX, y: event.clientY };
  canvas.setPointerCapture(event.pointerId);
});
canvas.addEventListener("pointermove", (event) => {
  if (!drag) return;
  camera.yaw = wrapYaw(camera.yaw - (event.clientX - drag.x) * 0.25);
  camera.pitch = clamp(camera.pitch - (event.clientY - drag.y) * 0.25, -80, 80);
  drag = { x: event.clientX, y: event.clientY };
});
canvas.addEventListener("pointerup", () => { drag = null; });
canvas.addEventListener("pointercancel", () => { drag = null; });

requestAnimationFrame(frame);
