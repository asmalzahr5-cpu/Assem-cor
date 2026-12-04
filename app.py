from flask import Flask, render_template_string, jsonify, Response
import datetime
import random

app = Flask(__name__)

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#05070c">
<link rel="manifest" href="/manifest.json">
<title>ASSEM ZAHER // NEXUS COMMAND HUD</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=Noto+Naskh+Arabic:wght@600;700&display=swap');

  :root {
    --black: #05070c;
    --panel: rgba(8, 12, 22, 0.92);
    --blue: #29a8ff;
    --red: #ff3b5c;
    --green: #00ff66;
    --white: #f5f9ff;
    --blue-soft: rgba(41, 168, 255, 0.25);
    --red-soft: rgba(255, 59, 92, 0.24);
    --green-glow: rgba(0, 255, 102, 0.42);
    --white-soft: rgba(245, 249, 255, 0.16);
  }

  body.sharp-mode {
    --black: #020305;
    --panel: rgba(5, 8, 15, 0.96);
    --blue: #00d2ff;
    --red: #ff2449;
    --green: #00ff55;
    --white: #ffffff;
  }

  * {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
    font-family: 'Courier New', monospace;
  }

  body {
    background: var(--black);
    color: var(--white);
    min-height: 100vh;
    position: relative;
    overflow-x: hidden;
  }

  #skyStars {
    position: fixed;
    inset: 0;
    width: 100%;
    height: 100%;
    z-index: 0;
    pointer-events: none;
  }

  .boot-overlay {
    position: fixed;
    inset: 0;
    z-index: 50;
    background: rgba(3, 5, 10, 0.98);
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 18px;
  }

  .boot-box {
    width: 100%;
    max-width: 440px;
    background: var(--panel);
    border: 1.5px solid var(--green);
    box-shadow: 0 0 26px rgba(0, 255, 102, 0.35), 0 0 28px rgba(41, 168, 255, 0.22);
    padding: 18px;
    display: flex;
    flex-direction: column;
    gap: 12px;
  }

  .boot-naskh {
    font-family: 'Noto Naskh Arabic', serif;
    font-size: 1.25rem;
    font-weight: 700;
    text-align: center;
    color: #7dffb0;
    text-shadow: 0 0 14px rgba(0, 255, 102, 0.65), 0 0 18px rgba(255, 59, 92, 0.35);
    animation: slowPulseNaskh 3.2s ease-in-out infinite;
  }

  @keyframes slowPulseNaskh {
    0%, 100% { opacity: 0.45; transform: scale(0.98); }
    50% { opacity: 1; transform: scale(1.02); }
  }

  .boot-title {
    font-size: 0.85rem;
    font-weight: bold;
    color: var(--white);
    text-align: center;
    letter-spacing: 0.8px;
  }

  .boot-lines {
    font-size: 0.7rem;
    line-height: 1.65;
    color: #b7ffcf;
    min-height: 108px;
  }

  .boot-bar-bg {
    width: 100%;
    height: 9px;
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(0, 255, 102, 0.5);
    overflow: hidden;
  }

  .boot-bar-fill {
    height: 100%;
    width: 0%;
    background: linear-gradient(90deg, var(--green), var(--red), var(--blue));
    transition: width 0.55s ease;
  }

  .container {
    position: relative;
    z-index: 1;
    max-width: 1140px;
    margin: 0 auto;
    padding: 10px;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }

  .top-bar {
    background: var(--panel);
    border: 1px solid var(--green);
    box-shadow: 0 0 14px var(--green-glow), 0 0 18px rgba(41, 168, 255, 0.14);
    padding: 9px 12px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    flex-wrap: wrap;
  }

  .top-title {
    font-size: 0.88rem;
    font-weight: bold;
    color: var(--white);
    text-shadow: 0 0 10px rgba(41, 168, 255, 0.7);
  }

  .top-meta {
    display: flex;
    gap: 6px;
    align-items: center;
    flex-wrap: wrap;
    font-size: 0.7rem;
  }

  .chip {
    border: 1px solid var(--blue-soft);
    background: rgba(41, 168, 255, 0.1);
    color: var(--white);
    padding: 3px 7px;
  }

  .chip.alert {
    border-color: var(--red-soft);
    background: var(--red-soft);
    color: #ff94a6;
  }

  .vol-range {
    width: 64px;
    accent-color: var(--green);
    cursor: pointer;
  }

  .alert-strip {
    background: var(--panel);
    border: 1px solid var(--green);
    box-shadow: 0 0 10px rgba(0, 255, 102, 0.22);
    padding: 6px 10px;
    font-size: 0.65rem;
    color: #b7ffcf;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
  }

  .alert-badge {
    color: #ff7b92;
    font-weight: bold;
    white-space: nowrap;
  }

  .grid-boxes {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px;
  }

  @media (min-width: 820px) {
    .grid-boxes {
      grid-template-columns: repeat(3, minmax(0, 1fr));
    }
  }

  .tile {
    background: var(--panel);
    border: 1.5px solid var(--green);
    box-shadow: 0 0 12px rgba(0, 255, 102, 0.24), inset 0 0 16px rgba(41, 168, 255, 0.06);
    padding: 9px;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    min-height: 255px;
  }

  .tile-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 0.68rem;
    padding-bottom: 5px;
    margin-bottom: 7px;
    border-bottom: 1px solid rgba(0, 255, 102, 0.28);
    color: var(--white);
  }

  .tile-tag {
    padding: 1px 6px;
    font-size: 0.62rem;
    border: 1px solid var(--blue);
    color: var(--blue);
    background: rgba(41, 168, 255, 0.12);
  }

  .tile-tag.red {
    border-color: var(--red);
    color: #ff7b92;
    background: var(--red-soft);
  }

  /* المربع الأول: تنقل أسرع قليلاً وحروف خضراء وحمراء */
  .morph-stage {
    flex: 1;
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 158px;
    cursor: pointer;
    overflow: hidden;
  }

  .morph-view {
    position: absolute;
    inset: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 6px;
    opacity: 0;
    transform: scale(0.95);
    transition: opacity 0.26s ease, transform 0.26s ease;
    pointer-events: none;
    padding: 4px;
  }

  .morph-view.active {
    opacity: 1;
    transform: scale(1);
    pointer-events: auto;
  }

  .sphere-wrap {
    width: 124px;
    height: 124px;
    border-radius: 50%;
    border: 2px solid var(--green);
    box-shadow: 0 0 20px rgba(0, 255, 102, 0.35), 0 0 14px rgba(255, 59, 92, 0.25);
    position: relative;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #03050a;
  }

  #globeStars {
    position: absolute;
    inset: 0;
    width: 124px;
    height: 124px;
    z-index: 0;
  }

  .ring-one {
    position: absolute;
    inset: 5px;
    border-radius: 50%;
    border: 1px dashed rgba(0, 255, 102, 0.65);
    animation: spinRing 6s linear infinite;
    z-index: 1;
  }

  .ring-two {
    position: absolute;
    width: 100%;
    height: 34px;
    border-top: 1px solid rgba(255, 59, 92, 0.75);
    border-bottom: 1px solid rgba(0, 255, 102, 0.55);
    border-radius: 50%;
    animation: tiltRing 4s ease-in-out infinite alternate;
    z-index: 1;
  }

  @keyframes spinRing {
    from { transform: rotate(0deg) scaleX(0.6); }
    to { transform: rotate(360deg) scaleX(0.6); }
  }

  @keyframes tiltRing {
    from { transform: rotate(-20deg); }
    to { transform: rotate(20deg); }
  }

  .glass-name {
    position: relative;
    z-index: 2;
    padding: 5px 10px;
    border-radius: 8px;
    background: rgba(5, 8, 16, 0.55);
    backdrop-filter: blur(3px);
    border: 1px solid rgba(0, 255, 102, 0.45);
    text-align: center;
    line-height: 1.25;
  }

  .glass-role {
    display: block;
    font-size: 0.58rem;
    color: #ff4d6d;
    letter-spacing: 0.8px;
    font-weight: bold;
  }

  .glass-title {
    display: block;
    font-size: 0.84rem;
    font-weight: bold;
    color: #6bffa8;
    text-shadow: 0 0 10px rgba(0, 255, 102, 0.65), 0 0 8px rgba(255, 59, 92, 0.45);
  }

  .flow-box {
    width: 100%;
    height: 132px;
    background: rgba(3, 7, 15, 0.92);
    border: 1px solid rgba(0, 255, 102, 0.45);
    padding: 7px;
    font-size: 0.62rem;
    line-height: 1.4;
    overflow: hidden;
    white-space: pre-wrap;
  }

  .typer-frame {
    width: 100%;
    height: 132px;
    background: rgba(4, 8, 16, 0.94);
    border: 1.5px solid var(--green);
    box-shadow: inset 0 0 16px rgba(0, 255, 102, 0.14);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    gap: 6px;
    padding: 8px;
    text-align: center;
  }

  .typer-badge {
    font-size: 0.6rem;
    color: #ff4d6d;
    letter-spacing: 1px;
    font-weight: bold;
  }

  .typer-phrase {
    font-size: 0.98rem;
    font-weight: bold;
    min-height: 28px;
  }

  .ch-g { color: #5cff9d; text-shadow: 0 0 8px rgba(0, 255, 102, 0.5); }
  .ch-r { color: #ff4d6d; text-shadow: 0 0 8px rgba(255, 59, 92, 0.5); }

  .typer-cursor {
    display: inline-block;
    width: 8px;
    height: 14px;
    background: #ff4d6d;
    margin-right: 3px;
    vertical-align: middle;
    animation: blinkCur 0.75s infinite;
  }

  @keyframes blinkCur {
    0%, 49% { opacity: 1; }
    50%, 100% { opacity: 0; }
  }

  .globe-sub {
    font-size: 0.61rem;
    color: #7dffb0;
    opacity: 0.9;
  }

  .code-area {
    flex: 1;
    font-size: 0.63rem;
    line-height: 1.38;
    color: var(--white);
    max-height: 155px;
    overflow-y: auto;
    white-space: pre-wrap;
    word-break: break-word;
  }

  .code-area span.b { color: var(--blue); }
  .code-area span.r { color: #ff6b84; }
  .code-area span.g { color: #8dffb8; }

  .targets-list {
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 5px;
    max-height: 155px;
    overflow-y: auto;
  }

  .target-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 5px 7px;
    background: rgba(41, 168, 255, 0.08);
    border: 1px solid rgba(0, 255, 102, 0.32);
    cursor: pointer;
    font-size: 0.62rem;
    transition: 0.15s ease;
  }

  .target-item:hover, .target-item.selected {
    background: rgba(255, 59, 92, 0.18);
    border-color: var(--red);
  }

  @keyframes specialTargetPulse {
    0%, 100% {
      box-shadow: 0 0 4px rgba(0, 255, 102, 0.35), inset 0 0 6px rgba(255, 59, 92, 0.25);
      border-color: #00ff66;
      background: rgba(0, 255, 102, 0.14);
    }
    50% {
      box-shadow: 0 0 14px rgba(255, 59, 92, 0.85), inset 0 0 10px rgba(0, 255, 102, 0.45);
      border-color: #ff3b5c;
      background: rgba(255, 59, 92, 0.24);
    }
  }

  .target-item.pulsing-new {
    animation: specialTargetPulse 1.1s ease-in-out infinite;
  }

  .target-ip {
    color: #ff7b92;
    font-size: 0.57rem;
  }

  .target-card {
    flex: 1;
    font-size: 0.62rem;
    line-height: 1.42;
    padding: 6px;
    background: rgba(255, 59, 92, 0.07);
    border: 1px solid rgba(255, 59, 92, 0.45);
    max-height: 155px;
    overflow-y: auto;
  }

  .target-card strong {
    color: var(--blue);
  }

  .tool-stack {
    display: flex;
    flex-direction: column;
    gap: 5px;
    margin-top: 2px;
  }

  .ip-action-row {
    display: flex;
    gap: 5px;
    align-items: center;
  }

  .ip-action-row input {
    flex: 1;
  }

  .plus-perimeter-btn {
    flex: none !important;
    min-width: 30px !important;
    width: 30px;
    height: 26px;
    padding: 0 !important;
    font-size: 0.95rem !important;
    font-weight: bold;
    line-height: 1;
    border-color: #ff3b5c !important;
    background: rgba(255, 59, 92, 0.22) !important;
    color: #ff8ca0 !important;
  }

  .plus-perimeter-btn:hover {
    background: #ff3b5c !important;
    color: #ffffff !important;
  }

  .tool-stack input {
    width: 100%;
    background: rgba(3, 6, 12, 0.92);
    border: 1px solid rgba(0, 255, 102, 0.45);
    color: var(--white);
    padding: 4px 6px;
    font-size: 0.62rem;
    outline: none;
  }

  .ip-result-box {
    font-size: 0.61rem;
    line-height: 1.42;
    padding: 6px;
    border: 1px solid rgba(41, 168, 255, 0.45);
    background: rgba(41, 168, 255, 0.08);
    min-height: 68px;
    max-height: 115px;
    overflow-y: auto;
    word-break: break-word;
  }

  canvas.mini-canvas {
    width: 100%;
    height: 125px;
    display: block;
    background: rgba(4, 7, 14, 0.88);
    border: 1px solid rgba(0, 255, 102, 0.28);
    cursor: pointer;
  }

  .mini-metrics {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 5px;
  }

  .metric-box {
    border: 1px solid var(--white-soft);
    padding: 5px;
    background: rgba(255, 255, 255, 0.03);
  }

  .metric-k {
    font-size: 0.58rem;
    color: var(--blue);
  }

  .metric-k.red-k {
    color: #ff6b84;
  }

  .metric-v {
    font-size: 0.85rem;
    font-weight: bold;
    color: var(--white);
    margin-top: 2px;
  }

  .btn-row {
    display: flex;
    gap: 5px;
    margin-top: 6px;
    flex-wrap: wrap;
  }

  button {
    flex: 1;
    min-width: 60px;
    background: rgba(41, 168, 255, 0.14);
    color: var(--white);
    border: 1px solid var(--blue);
    padding: 5px 6px;
    font-size: 0.61rem;
    cursor: pointer;
    transition: 0.15s ease;
  }

  button:hover {
    background: var(--blue);
    color: var(--black);
    font-weight: bold;
  }

  button.red-btn {
    border-color: var(--red);
    background: var(--red-soft);
  }

  button.red-btn:hover {
    background: var(--red);
    color: var(--white);
  }

  button.scan-btn {
    border-color: var(--green);
    background: rgba(0, 255, 102, 0.14);
    color: #b7ffcf;
  }

  button.scan-btn:hover {
    background: var(--green);
    color: var(--black);
    font-weight: bold;
  }

  body.present-mode .input-controls {
    display: none !important;
  }
</style>
</head>
<body>

<style>
@keyframes azSkullPulse {
  0%, 100% { transform: scale(1); filter: drop-shadow(0 0 14px rgba(16,185,129,0.55)); }
  50% { transform: scale(1.06); filter: drop-shadow(0 0 28px rgba(56,189,248,0.85)); }
}
@keyframes azTextBeat {
  0%, 100% { opacity: 0.78; transform: scale(0.99); text-shadow: 0 0 10px rgba(56,189,248,0.6); }
  50% { opacity: 1; transform: scale(1.03); text-shadow: 0 0 22px rgba(16,185,129,0.95); }
}
@keyframes azXGlow {
  0%, 100% { stroke-opacity: 0.85; }
  50% { stroke-opacity: 1; }
}
@keyframes azBarFill {
  0% { width: 0%; }
  100% { width: 100%; }
}
#azCyberBootScreen {
  position: fixed; inset: 0; z-index: 999999;
  background: radial-gradient(circle at center, #061326 0%, #020617 75%, #000000 100%);
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  padding: 20px; text-align: center; direction: rtl;
  font-family: "Cairo", "Tajawal", system-ui, -apple-system, sans-serif;
  transition: opacity 0.55s ease, visibility 0.55s ease;
}
#azCyberBootScreen.az-hide {
  opacity: 0; visibility: hidden; pointer-events: none;
}
.az-boot-title {
  font-size: clamp(22px, 5vw, 32px);
  font-weight: 800;
  letter-spacing: 0.5px;
  color: #e0f2fe;
  margin-bottom: 18px;
  animation: azTextBeat 1.5s infinite ease-in-out;
}
.az-skull-wrap {
  width: 175px; height: 175px;
  margin: 6px 0 18px;
  animation: azSkullPulse 1.8s infinite ease-in-out;
}
.az-boot-bar {
  width: min(320px, 82vw); height: 5px;
  background: rgba(148,163,184,0.18);
  border-radius: 999px; overflow: hidden;
  border: 1px solid rgba(56,189,248,0.35);
  margin-bottom: 14px;
}
.az-boot-bar > div {
  height: 100%;
  background: linear-gradient(90deg, #10b981, #38bdf8, #f59e0b);
  animation: azBarFill 3.1s cubic-bezier(.22,.9,.36,1) forwards;
}
.az-boot-sub {
  font-size: 12px; color: #7dd3fc; line-height: 1.7;
  max-width: 360px; min-height: 44px;
}
.az-boot-logs {
  margin-top: 8px; font-family: monospace; font-size: 11px;
  color: #34d399; opacity: 0.9; line-height: 1.6;
}
</style>

<div id="azCyberBootScreen">
  <div class="az-boot-title">جاري الدخول لنظام عاصم</div>

  <div class="az-skull-wrap">
    <svg viewBox="0 0 200 200" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
      <defs>
        <linearGradient id="azSkullGrad" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#e2e8f0"/>
          <stop offset="55%" stop-color="#94a3b8"/>
          <stop offset="100%" stop-color="#475569"/>
        </linearGradient>
        <linearGradient id="azXGrad" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#ef4444"/>
          <stop offset="50%" stop-color="#f59e0b"/>
          <stop offset="100%" stop-color="#38bdf8"/>
        </linearGradient>
      </defs>
      <!-- هالة دائرية خلفية -->
      <circle cx="100" cy="100" r="90" fill="none" stroke="rgba(56,189,248,0.25)" stroke-width="2" stroke-dasharray="8 6"/>
      <!-- الجمجمة -->
      <path d="M100 24 C58 24 34 52 34 88 C34 111 45 128 58 138 L62 164 C63 170 68 174 74 174 L126 174 C132 174 137 170 138 164 L142 138 C155 128 166 111 166 88 C166 52 142 24 100 24 Z"
            fill="url(#azSkullGrad)" stroke="#38bdf8" stroke-width="2.5"/>
      <!-- تجويف العينين -->
      <ellipse cx="74" cy="94" rx="17" ry="20" fill="#020617" stroke="#10b981" stroke-width="2"/>
      <ellipse cx="126" cy="94" rx="17" ry="20" fill="#020617" stroke="#10b981" stroke-width="2"/>
      <!-- بؤبؤ متوهج -->
      <circle cx="74" cy="94" r="5" fill="#38bdf8"/>
      <circle cx="126" cy="94" r="5" fill="#38bdf8"/>
      <!-- الأنف -->
      <path d="M100 110 L90 130 L110 130 Z" fill="#020617"/>
      <!-- الأسنان -->
      <rect x="74" y="146" width="52" height="22" rx="4" fill="#020617" stroke="#64748b" stroke-width="1.5"/>
      <line x1="87" y1="146" x2="87" y2="168" stroke="#94a3b8" stroke-width="2"/>
      <line x1="100" y1="146" x2="100" y2="168" stroke="#94a3b8" stroke-width="2"/>
      <line x1="113" y1="146" x2="113" y2="168" stroke="#94a3b8" stroke-width="2"/>
      <!-- علامة X الكبيرة المتقاطعة فوق الجمجمة -->
      <g style="animation: azXGlow 1.1s infinite ease-in-out;">
        <line x1="26" y1="26" x2="174" y2="174" stroke="url(#azXGrad)" stroke-width="11" stroke-linecap="round"/>
        <line x1="174" y1="26" x2="26" y2="174" stroke="url(#azXGrad)" stroke-width="11" stroke-linecap="round"/>
      </g>
    </svg>
  </div>

  <div class="az-boot-bar"><div></div></div>
  <div id="azBootStatusLine" class="az-boot-sub">تهيئة نواة القيادة السيبرانية وفحص وحدات الاستطلاع...</div>
  <div class="az-boot-logs">
    [SYS] ASSEM-HUD CORE • ACTIVE<br>
    [NET] LOCAL RECON • PORT PROFILER • SEC AUDIT • OSINT READY
  </div>
  <button onclick="document.getElementById('azCyberBootScreen').classList.add('az-hide')"
          style="margin-top:14px;padding:4px 12px;border-radius:6px;border:1px solid rgba(148,163,184,0.35);background:rgba(15,23,42,0.7);color:#94a3b8;font-size:11px;cursor:pointer;">
    دخول فوري
  </button>
</div>

<script>
window.addEventListener("DOMContentLoaded",()=>{
  const scr=document.getElementById("azCyberBootScreen");
  const st=document.getElementById("azBootStatusLine");
  const steps=[
    "تحميل وحدة فحص المنافذ والترويسات الأمنية...",
    "تفعيل رادار البصمات والحارس التلقائي...",
    "تم التحقق — فتح غرفة القيادة الآن..."
  ];
  steps.forEach((txt,idx)=>{
    setTimeout(()=>{ if(st) st.textContent=txt; }, (idx+1)*850);
  });
  setTimeout(()=>{ if(scr) scr.classList.add("az-hide"); }, 3300);
});
</script>

  <canvas id="skyStars"></canvas>

  <div class="boot-overlay" id="bootScreen">
    <div class="boot-box">
      <div class="boot-naskh">جاري الدخول لنظام عاصم</div>
      <div class="boot-title">[ ASSEM ZAHER // SOVEREIGN CORE BOOT ]</div>
      <div class="boot-lines" id="bootLines"></div>
      <div class="boot-bar-bg">
        <div class="boot-bar-fill" id="bootBar"></div>
      </div>
      <div class="btn-row">
        <button class="scan-btn" onclick="finishBoot()">دخول مباشر</button>
      </div>
    </div>
  </div>

  <div class="container">
    <header class="top-bar">
      <div class="top-title">[ ASSEM ZAHER // NEXUS COMMAND HUD ]</div>
      <div class="top-meta">
        <span class="chip" id="clock">--:--:--</span>
        <span class="chip alert" id="soundStatus">AUDIO: ON</span>
        <input type="range" class="vol-range" id="volRange" min="0" max="100" value="75" onchange="updateVolume(this.value)">
        <button onclick="toggleSound()" style="flex:none; min-width:auto; padding:3px 7px;">صوت</button>
        <button onclick="toggleThemeSharp()" style="flex:none; min-width:auto; padding:3px 7px;">ثيم</button>
        <button onclick="togglePresentMode()" style="flex:none; min-width:auto; padding:3px 7px;" id="presentBtn">عرض</button>
        <button onclick="replayBoot()" style="flex:none; min-width:auto; padding:3px 7px;">إقلاع</button>
      </div>
    </header>

    <div class="alert-strip">
      <span class="alert-badge">[LIVE ALERT]</span>
      <span id="liveAlertText">منظومة عاصم زاهر جاهزة — جميع القنوات والعقد نشطة.</span>
    </div>

    <section class="grid-boxes">
      <!-- مربع 1: انتقال أسرع قليلاً بين الكرة والنصوص وعبارة نظام عاصم زاهر بألوان خضراء وحمراء -->
      <div class="tile">
        <div class="tile-header">
          <span id="morphHeader">CORE ORB</span>
          <span class="tile-tag" id="morphTag">STAGE 1/3</span>
        </div>

        <div class="morph-stage" onclick="cycleMorphStage()">
          <div class="morph-view active" id="morphStage0">
            <div class="sphere-wrap">
              <canvas id="globeStars" width="124" height="124"></canvas>
              <div class="ring-one"></div>
              <div class="ring-two"></div>
              <div class="glass-name">
                <span class="glass-role">HACKER</span>
                <span class="glass-title">عاصم زاهر</span>
              </div>
            </div>
            <div class="globe-sub">ASSEM ZAHER // CORE NODE</div>
          </div>

          <div class="morph-view" id="morphStage1">
            <div class="flow-box" id="morphFlowBox"></div>
            <div class="globe-sub">STREAM FLOW // ACTIVE</div>
          </div>

          <div class="morph-view" id="morphStage2">
            <div class="typer-frame">
              <span class="typer-badge">SYSTEM IDENTITY</span>
              <div class="typer-phrase"><span id="systemTypedText"></span><span class="typer-cursor"></span></div>
              <div class="globe-sub">ASSEM ZAHER COMMAND</div>
            </div>
          </div>
        </div>
      </div>

      <!-- مربع 2: شاشة المراقبة والأهداف -->
      <div class="tile">
        <div class="tile-header">
          <span id="centerTitle">LIVE STREAM</span>
          <span class="tile-tag" id="streamTag">ACTIVE</span>
        </div>

        <div class="code-area" id="codeLog"></div>
        <div class="targets-list" id="targetsList" style="display:none;"></div>
        <div class="target-card" id="targetCard" style="display:none;"></div>

        <div class="btn-row">
          <button class="scan-btn" onclick="analyzePerimeter()">تحليل المحيط</button>
          <button onclick="resumeCodeView()">وضع الكود</button>
          <button class="red-btn" onclick="exportSelectedTarget()">تصدير</button>
        </div>
      </div>

      <!-- مربع 3: شبكة العقد الحية فوق خارطة اليمن الخضراء الشفافة الدوّارة -->
      <div class="tile">
        <div class="tile-header">
          <span>MESH NODES</span>
          <span class="tile-tag">YEMEN MESH</span>
        </div>
        <canvas class="mini-canvas" id="meshBox" width="300" height="125" onclick="pulseMesh()"></canvas>
      </div>

      <!-- مربع 4: الرادار التفاعلي فوق خارطة اليمن الخضراء الشفافة الدوّارة -->
      <div class="tile">
        <div class="tile-header">
          <span>TACTICAL RADAR</span>
          <span class="tile-tag red" id="radarLockTag">TRACKING</span>
        </div>
        <canvas class="mini-canvas" id="radarBox" width="300" height="125" onclick="handleRadarClick(event)"></canvas>
      </div>

      <!-- مربع 5: مؤشرات النظام والأهداف -->
      <div class="tile">
        <div class="tile-header">
          <span>TELEMETRY</span>
          <span class="tile-tag">DIRECT</span>
        </div>
        <div class="mini-metrics">
          <div class="metric-box">
            <div class="metric-k">CORE LOAD</div>
            <div class="metric-v" id="cpuNum">84%</div>
          </div>
          <div class="metric-box">
            <div class="metric-k red-k">TARGETS</div>
            <div class="metric-v" id="alertsNum">04</div>
          </div>
          <div class="metric-box">
            <div class="metric-k">LATENCY</div>
            <div class="metric-v" id="pingNum">9ms</div>
          </div>
          <div class="metric-box">
            <div class="metric-k">COMMAND</div>
            <div class="metric-v">AZ-CORE</div>
          </div>
        </div>
        <div class="btn-row input-controls">
          <button onclick="syncStats()">مراقبة وبحث</button>
          <button class="scan-btn" onclick="regenerateTargets()">دفعة جديدة</button>
        </div>
      </div>

      <!-- مربع 6: فاحص IP حقيقي مع زر + لإضافته للمحيط -->
      <div class="tile">
        <div class="tile-header">
          <span>IP & TARGETS</span>
          <span class="tile-tag red">INTEL</span>
        </div>

        <div class="tool-stack input-controls">
          <div class="ip-action-row">
            <input type="text" id="ipInput" placeholder="أدخل IP (أو اتركه فارغاً لفحص IP الحالي)">
            <button class="plus-perimeter-btn" title="إضافة الفحص إلى المحيط" onclick="addCheckedIpToPerimeter()">+</button>
          </div>
          <div class="btn-row" style="margin-top:0;">
            <button class="scan-btn" onclick="lookupRealIP(false)">فحص IP</button>
            <button onclick="openAddTargetPrompt()">+ هدف</button>
          </div>
          <div id="addTargetBox" style="display:none;">
            <input type="text" id="newTargetName" placeholder="اسم الهدف (مثال: UNIT-X9)" style="margin-bottom:4px;">
            <input type="text" id="newTargetIp" placeholder="عنوان IP (مثال: 192.168.10.55)" style="margin-bottom:4px;">
            <button class="red-btn" style="width:100%;" onclick="addCustomTarget()">تأكيد إضافة الهدف</button>
          </div>
        </div>

        <div class="ip-result-box" id="ipResultBox">أدخل عنوان IP أو اضغط فحص IP لعرض بياناته الحقيقية.</div>
      </div>
    </section>
  </div>

<script>
  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.getRegistrations().then(rs=>rs.forEach(r=>r.unregister())).catch(() => {});
  }

  let audioCtx = null;
  let soundEnabled = true;
  let masterVol = 0.75;
  let lastIpIntel = null;
  let pulsingTargetId = null;

  function updateVolume(val) {
    masterVol = Math.max(0, Math.min(1, Number(val) / 100));
  }

  function ensureAudio() {
    if (!soundEnabled || masterVol <= 0.001) return null;
    try {
      if (!audioCtx) {
        audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      }
      if (audioCtx.state === "suspended") {
        audioCtx.resume();
      }
      return audioCtx;
    } catch (e) {
      return null;
    }
  }

  function tone(freqStart, freqEnd, dur, type = "sine", delay = 0, peak = 0.08) {
    const ctx = ensureAudio();
    if (!ctx) return;
    const now = ctx.currentTime + delay;
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freqStart, now);
    if (freqEnd !== null) {
      osc.frequency.exponentialRampToValueAtTime(freqEnd, now + dur);
    }
    const gVal = peak * masterVol;
    gain.gain.setValueAtTime(0.001, now);
    gain.gain.linearRampToValueAtTime(gVal, now + 0.025);
    gain.gain.exponentialRampToValueAtTime(0.001, now + dur);
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start(now);
    osc.stop(now + dur + 0.01);
  }

  function playSonarSweep() {
    tone(310, 660, 0.36, "sine", 0, 0.09);
    tone(660, 440, 0.22, "triangle", 0.32, 0.05);
  }

  function playMonitorTone() {
    tone(528, 528, 0.16, "sine", 0, 0.075);
    tone(704, 704, 0.22, "sine", 0.12, 0.075);
  }

  function playOpenTone() {
    tone(440, 880, 0.18, "triangle", 0, 0.075);
  }

  function playCloseTone() {
    tone(620, 290, 0.17, "sine", 0, 0.07);
  }

  function toggleSound() {
    soundEnabled = !soundEnabled;
    document.getElementById("soundStatus").textContent = soundEnabled ? "AUDIO: ON" : "AUDIO: OFF";
    if (soundEnabled) playMonitorTone();
  }

  function toggleThemeSharp() {
    document.body.classList.toggle("sharp-mode");
    playMonitorTone();
    pushAlert("تم تبديل نمط الألوان في منظومة عاصم زاهر.");
  }

  function togglePresentMode() {
    document.body.classList.toggle("present-mode");
    const btn = document.getElementById("presentBtn");
    const isP = document.body.classList.contains("present-mode");
    btn.textContent = isP ? "تحرير" : "عرض";
    playOpenTone();
    pushAlert(isP ? "تم تفعيل وضع العرض التقديمي النظيف." : "تم إظهار أدوات التحكم والإدخال.");
  }

  function pushAlert(msg) {
    document.getElementById("liveAlertText").textContent = msg;
  }

  // إقلاع أبطأ وأكثر هيبة مع تحرك الشريط وعبارات مهيبة
  const bootSteps = [
    "[01] استدعاء السيادة الرقمية لمنظومة عاصم زاهر...",
    "[02] تفعيل عقد الشبكة ورادار القطاع اليمني...",
    "[03] ضبط قنوات الاستخبارات وتثبيت الأهداف الحية...",
    "[04] اكتمل التهيئة — النظام جاهز للعمل."
  ];
  let bootTimer = null;

  function runBootSequence() {
    const overlay = document.getElementById("bootScreen");
    const linesEl = document.getElementById("bootLines");
    const barEl = document.getElementById("bootBar");
    overlay.style.display = "flex";
    linesEl.textContent = "";
    barEl.style.width = "6%";

    let idx = 0;
    clearInterval(bootTimer);
    bootTimer = setInterval(() => {
      if (idx < bootSteps.length) {
        linesEl.textContent += bootSteps[idx] + "\n";
        barEl.style.width = ((idx + 1) / bootSteps.length * 100) + "%";
        tone(340 + idx * 85, null, 0.14, "sine", 0, 0.055);
        idx++;
      } else {
        clearInterval(bootTimer);
        setTimeout(() => {
          overlay.style.display = "none";
        }, 900);
      }
    }, 950);
  }

  function finishBoot() {
    clearInterval(bootTimer);
    document.getElementById("bootScreen").style.display = "none";
    playOpenTone();
  }

  function replayBoot() {
    runBootSequence();
  }

  // خلفية النجوم
  const sky = document.getElementById("skyStars");
  const sCtx = sky.getContext("2d");
  let skyStars = [];

  function initSky() {
    sky.width = window.innerWidth || 360;
    sky.height = window.innerHeight || 720;
    skyStars = Array.from({ length: 110 }, () => ({
      x: Math.random() * sky.width,
      y: Math.random() * sky.height,
      r: Math.random() * 1.7 + 0.4,
      v: Math.random() * 0.4 + 0.1,
      c: Math.random() > 0.75 ? "#29a8ff" : (Math.random() > 0.88 ? "#ff3b5c" : "#ffffff")
    }));
  }
  initSky();
  window.addEventListener("resize", initSky);

  setInterval(() => {
    sCtx.clearRect(0, 0, sky.width, sky.height);
    skyStars.forEach(st => {
      st.y += st.v;
      if (st.y > sky.height) { st.y = 0; st.x = Math.random() * sky.width; }
      sCtx.fillStyle = st.c;
      sCtx.beginPath();
      sCtx.arc(st.x, st.y, st.r, 0, Math.PI * 2);
      sCtx.fill();
    });
  }, 35);

  // نجوم داخل الكرة
  const gCanvas = document.getElementById("globeStars");
  const gCtx = gCanvas.getContext("2d");
  const orbStars = Array.from({ length: 40 }, () => ({
    x: Math.random() * 124,
    y: Math.random() * 124,
    r: Math.random() * 1.6 + 0.5,
    dx: (Math.random() - 0.5) * 0.7,
    dy: (Math.random() - 0.5) * 0.7
  }));

  setInterval(() => {
    gCtx.clearRect(0, 0, 124, 124);
    orbStars.forEach(o => {
      o.x += o.dx;
      o.y += o.dy;
      if (o.x < 0 || o.x > 124) o.dx *= -1;
      if (o.y < 0 || o.y > 124) o.dy *= -1;
      gCtx.fillStyle = o.r > 1.3 ? "#ff4d6d" : "#6bffa8";
      gCtx.beginPath();
      gCtx.arc(o.x, o.y, o.r, 0, Math.PI * 2);
      gCtx.fill();
    });
  }, 40);

  // انتقال أسرع قليلاً في المربع الأول مع حروف خضراء وحمراء
  let morphIndex = 0;
  const morphMeta = [
    { title: "CORE ORB", tag: "STAGE 1/3" },
    { title: "DATA FLOW", tag: "STAGE 2/3" },
    { title: "SYSTEM DECK", tag: "STAGE 3/3" }
  ];

  function applyMorphStage(idx) {
    morphIndex = idx % 3;
    [0, 1, 2].forEach(i => {
      const el = document.getElementById("morphStage" + i);
      if (i === morphIndex) el.classList.add("active");
      else el.classList.remove("active");
    });
    document.getElementById("morphHeader").textContent = morphMeta[morphIndex].title;
    document.getElementById("morphTag").textContent = morphMeta[morphIndex].tag;
    if (morphIndex === 2) {
      startSystemPhraseTyping();
    }
  }

  function cycleMorphStage() {
    playMonitorTone();
    applyMorphStage((morphIndex + 1) % 3);
  }

  setInterval(() => {
    applyMorphStage((morphIndex + 1) % 3);
  }, 4200);

  const morphFlowBox = document.getElementById("morphFlowBox");
  const flowSamples = [
    ["#5cff9d", ">> AZ_CORE :: STREAM SYNCED"],
    ["#ff4d6d", "0x4E9A: vector_lock [ALERT]"],
    ["#5cff9d", "route.trace --node='ASSEM_ZAHER'"],
    ["#ff4d6d", "pulse.verify :: priority_link"]
  ];
  setInterval(() => {
    const [col, txt] = flowSamples[Math.floor(Math.random() * flowSamples.length)];
    const div = document.createElement("div");
    div.style.color = col;
    div.textContent = txt;
    morphFlowBox.appendChild(div);
    while (morphFlowBox.children.length > 8) {
      morphFlowBox.removeChild(morphFlowBox.firstChild);
    }
  }, 380);

  const phraseTarget = "نظام عاصم زاهر";
  let typeTimer = null;

  function startSystemPhraseTyping() {
    clearInterval(typeTimer);
    const out = document.getElementById("systemTypedText");
    out.innerHTML = "";
    let pos = 0;
    typeTimer = setInterval(() => {
      if (pos < phraseTarget.length) {
        const ch = phraseTarget[pos];
        const sp = document.createElement("span");
        sp.className = (pos % 2 === 0) ? "ch-g" : "ch-r";
        sp.textContent = ch;
        out.appendChild(sp);
        pos++;
      } else {
        clearInterval(typeTimer);
      }
    }, 70);
  }

  // الأهداف وشاشة المراقبة
  let targetsData = [
    {
      id: "TGT-104",
      name: "NODE-ALPHA-09",
      ip: "192.168.42.18",
      os: "Linux 6.8 x86_64",
      zone: "القطاع الشمالي - نقطة ارتباط نشطة",
      signal: "-51 dBm (مرتفعة)",
      status: "متصل ومراقب",
      angle: 0.55,
      dist: 0.58,
      note: "جسر بيانات نشط مرتبط بالبوابة الرئيسية مع تدفق مستقر."
    },
    {
      id: "TGT-208",
      name: "WKSTN-DELTA-03",
      ip: "10.14.88.102",
      os: "Android 15 / ARM64",
      zone: "النطاق الغربي - قناة متنقلة",
      signal: "-60 dBm (قوية)",
      status: "تحت الرصد المباشر",
      angle: 2.1,
      dist: 0.46,
      note: "طرفية متنقلة ضمن نطاق التغطية مع تبادل نبضات دوري."
    },
    {
      id: "TGT-315",
      name: "SRV-RELAY-77",
      ip: "172.20.11.5",
      os: "Ubuntu Server 24.04",
      zone: "القطاع الشرقي - عقدة ترحيل",
      signal: "-47 dBm (قصوى)",
      status: "جاهز ومؤكد",
      angle: 3.8,
      dist: 0.68,
      note: "عقدة ترحيل عالية الكفاءة بزمن استجابة منخفض للغاية."
    },
    {
      id: "TGT-419",
      name: "CAM-IOT-12",
      ip: "192.168.1.214",
      os: "Embedded RTOS",
      zone: "القطاع الجنوبي - مستشعر طرفي",
      signal: "-69 dBm (متوسطة)",
      status: "قيد التتبع",
      angle: 5.2,
      dist: 0.38,
      note: "وحدة مراقبة طرفية ترسل إشارات حالة مستمرة."
    }
  ];

  let selectedTargetId = null;
  let radarAngle = 0;
  let lockedRadarAngle = null;
  let yemenMapAngle = 0;

  const codeLog = document.getElementById("codeLog");
  const targetsList = document.getElementById("targetsList");
  const targetCard = document.getElementById("targetCard");
  const centerTitle = document.getElementById("centerTitle");
  const streamTag = document.getElementById("streamTag");

  let streaming = true;
  let viewMode = "code";

  function appendLine(cls, text) {
    const span = document.createElement("span");
    span.className = cls;
    span.textContent = text + "\n";
    codeLog.appendChild(span);
    codeLog.scrollTop = codeLog.scrollHeight;
  }

  function renderTargetsList() {
    targetsList.innerHTML = "";
    targetsData.forEach(t => {
      const row = document.createElement("div");
      const isPulse = (t.id === pulsingTargetId);
      row.className = "target-item" +
        (selectedTargetId === t.id ? " selected" : "") +
        (isPulse ? " pulsing-new" : "");
      row.innerHTML = `
        <span><strong>${t.name}</strong> (${t.id})</span>
        <span class="target-ip">${t.ip}</span>
      `;
      row.onclick = () => selectAndInspectTarget(t);
      targetsList.appendChild(row);
    });
    document.getElementById("alertsNum").textContent = String(targetsData.length).padStart(2, "0");
  }

  function injectTargetIntoMonitorWithPulse(targetObj, openPerimeterNow = true) {
    targetsData.unshift(targetObj);
    selectedTargetId = targetObj.id;
    pulsingTargetId = targetObj.id;
    lockedRadarAngle = targetObj.angle;

    appendLine("g", "[MONITOR_PULSE] تم رصد وتثبيت الهدف " + targetObj.name + " (" + targetObj.ip + ")");

    if (openPerimeterNow) {
      analyzePerimeter();
    } else {
      renderTargetsList();
    }

    setTimeout(() => {
      if (pulsingTargetId === targetObj.id) {
        pulsingTargetId = null;
        if (viewMode === "targets") renderTargetsList();
      }
    }, 9000);
  }

  function analyzePerimeter() {
    streaming = false;
    viewMode = "targets";
    playSonarSweep();
    pushAlert("عرض أهداف المحيط على شاشة المراقبة مع التتبع النشط.");

    centerTitle.textContent = "PERIMETER MONITOR";
    streamTag.textContent = "LOCKED";
    streamTag.className = "tile-tag red";

    codeLog.style.display = "none";
    targetCard.style.display = "none";
    targetsList.style.display = "flex";
    renderTargetsList();
  }

  function selectAndInspectTarget(t) {
    selectedTargetId = t.id;
    lockedRadarAngle = t.angle;
    document.getElementById("radarLockTag").textContent = t.id;

    viewMode = "detail";
    playOpenTone();
    pushAlert("تم فتح ملف الهدف " + t.name + " (" + t.ip + ").");

    centerTitle.textContent = t.id;
    streamTag.textContent = "DOSSIER";
    streamTag.className = "tile-tag";

    targetsList.style.display = "none";
    targetCard.style.display = "block";
    targetCard.innerHTML = `
      <div><strong>الهدف:</strong> ${t.name}</div>
      <div><strong>العنوان (IP):</strong> ${t.ip}</div>
      <div><strong>النظام:</strong> ${t.os}</div>
      <div><strong>الموقع:</strong> ${t.zone}</div>
      <div><strong>الإشارة:</strong> ${t.signal}</div>
      <div><strong>الحالة:</strong> ${t.status}</div>
      <div style="margin-top:4px; color:#b7ffcf;">${t.note}</div>
      <div class="btn-row">
        <button onclick="analyzePerimeter()">رجوع للمحيط</button>
      </div>
    `;
  }

  function resumeCodeView() {
    viewMode = "code";
    streaming = true;
    lockedRadarAngle = null;
    document.getElementById("radarLockTag").textContent = "TRACKING";
    playCloseTone();
    pushAlert("استئناف تدفق الكود المباشر.");

    centerTitle.textContent = "LIVE STREAM";
    streamTag.textContent = "ACTIVE";
    streamTag.className = "tile-tag";

    targetsList.style.display = "none";
    targetCard.style.display = "none";
    codeLog.style.display = "block";
    appendLine("b", "[ASSEM_ZAHER] stream.engage() -> active telemetry");
  }

  function exportSelectedTarget() {
    const targetObj = targetsData.find(x => x.id === selectedTargetId) || targetsData[0];
    if (!targetObj) return;
    playOpenTone();
    const content = [
      "ASSEM ZAHER COMMAND REPORT",
      "---------------------------",
      "ID: " + targetObj.id,
      "Target: " + targetObj.name,
      "IP: " + targetObj.ip,
      "OS: " + targetObj.os,
      "Zone: " + targetObj.zone,
      "Signal: " + targetObj.signal,
      "Status: " + targetObj.status,
      "Notes: " + targetObj.note,
      "Timestamp: " + new Date().toISOString()
    ].join("\n");

    const blob = new Blob([content], { type: "text/plain;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = targetObj.id + "_report.txt";
    a.click();
    URL.revokeObjectURL(url);
    pushAlert("تم تصدير تقرير الهدف " + targetObj.id + " بنجاح.");
  }

  function openAddTargetPrompt() {
    const box = document.getElementById("addTargetBox");
    box.style.display = box.style.display === "none" ? "block" : "none";
    playMonitorTone();
  }

  function addCustomTarget() {
    const nameInput = document.getElementById("newTargetName");
    const ipInput = document.getElementById("newTargetIp");
    const name = (nameInput.value || "").trim() || ("UNIT-" + Math.floor(Math.random() * 90 + 10));
    const ip = (ipInput.value || "").trim() || ("10.0." + Math.floor(Math.random() * 25 + 1) + "." + Math.floor(Math.random() * 240 + 10));
    const id = "TGT-" + Math.floor(Math.random() * 899 + 100);

    const newObj = {
      id: id,
      name: name,
      ip: ip,
      os: "Linux 6.10 / NetSec",
      zone: "قطاع مضاف - رصد مباشر",
      signal: "-" + Math.floor(Math.random() * 22 + 46) + " dBm (نشطة)",
      status: "تم التثبيت",
      angle: Math.random() * Math.PI * 2,
      dist: Math.random() * 0.45 + 0.32,
      note: "هدف جديد مضاف إلى منظومة عاصم زاهر مع تتبع فوري."
    };

    nameInput.value = "";
    ipInput.value = "";
    document.getElementById("addTargetBox").style.display = "none";
    playOpenTone();
    injectTargetIntoMonitorWithPulse(newObj, true);
  }

  function regenerateTargets() {
    const pool = [
      ["NODE-OMEGA-11", "192.168.55.14", "Linux 6.8 x86_64", "القطاع الأوسط"],
      ["WKSTN-ZETA-07", "10.22.19.84", "Android 15 / ARM64", "النطاق الشرقي"],
      ["SRV-CORE-91", "172.16.8.20", "Debian 12 LTS", "القطاع الشمالي"],
      ["GATE-NET-04", "192.168.100.1", "RouterOS v7", "القطاع الغربي"]
    ];
    targetsData = pool.map((item, i) => ({
      id: "TGT-" + (500 + i * 37 + Math.floor(Math.random() * 9)),
      name: item[0],
      ip: item[1],
      os: item[2],
      zone: item[3] + " - رصد نشط",
      signal: "-" + Math.floor(Math.random() * 20 + 48) + " dBm (قوية)",
      status: "متصل على الشبكة",
      angle: (i * 1.55) + Math.random() * 0.4,
      dist: 0.36 + (i % 3) * 0.16,
      note: "قائمة أهداف محدّثة ضمن منظومة عاصم زاهر."
    }));
    selectedTargetId = null;
    pulsingTargetId = null;
    lockedRadarAngle = null;
    playSonarSweep();
    analyzePerimeter();
  }

  // فحص IP حقيقي مع إضافته للمراقبة والنبض الخاص، وزر + لإضافته للمحيط
  async function lookupRealIP(pushToPerimeter = false) {
    const box = document.getElementById("ipResultBox");
    const rawIp = (document.getElementById("ipInput").value || "").trim();
    playSonarSweep();
    box.innerHTML = "<span style='color:#8dffb8;'>جاري الفحص الحقيقي لعنوان IP...</span>";

    const cleanIp = rawIp.replace(/[^0-9a-fA-F:.]/g, "");
    const endpoints = cleanIp
      ? [
          "https://ipwho.is/" + encodeURIComponent(cleanIp),
          "https://ipapi.co/" + encodeURIComponent(cleanIp) + "/json/"
        ]
      : [
          "https://ipwho.is/",
          "https://ipapi.co/json/"
        ];

    for (const url of endpoints) {
      try {
        const res = await fetch(url, { cache: "no-store" });
        if (!res.ok) continue;
        const d = await res.json();

        let ipAddr = null, country = null, city = null, isp = null, lat = null, lon = null;

        if (typeof d.success === "boolean") {
          if (!d.success) {
            box.innerHTML = "<span style='color:#ff7b92;'>لم يتم العثور على بيانات لهذا العنوان.</span>";
            return;
          }
          ipAddr = d.ip || cleanIp;
          country = d.country || "-";
          city = d.city || "-";
          isp = (d.connection && (d.connection.isp || d.connection.org)) || "غير متوفر";
          lat = d.latitude ?? "-";
          lon = d.longitude ?? "-";
        } else if (d.ip && !d.error) {
          ipAddr = d.ip;
          country = d.country_name || d.country || "-";
          city = d.city || "-";
          isp = d.org || d.asn || "غير متوفر";
          lat = d.latitude ?? "-";
          lon = d.longitude ?? "-";
        } else {
          continue;
        }

        lastIpIntel = { ip: ipAddr, country, city, isp, lat, lon };
        box.innerHTML = `
          <div><strong>IP:</strong> ${ipAddr}</div>
          <div><strong>الدولة:</strong> ${country} (${city})</div>
          <div><strong>المزود:</strong> ${isp}</div>
          <div dir="ltr" style="text-align:right;"><strong>الإحداثيات:</strong> ${lat}, ${lon}</div>
        `;

        const autoTarget = {
          id: "IP-" + Math.floor(Math.random() * 899 + 100),
          name: "INTEL-" + ipAddr.split(".").slice(-2).join("-"),
          ip: ipAddr,
          os: isp,
          zone: country + " (" + city + ")",
          signal: "-49 dBm (مفحوص)",
          status: "مضاف للمراقبة بنبض خاص",
          angle: Math.random() * Math.PI * 2,
          dist: Math.random() * 0.45 + 0.3,
          note: "إحداثيات الفحص: " + lat + ", " + lon + " | المزود: " + isp
        };

        playOpenTone();
        injectTargetIntoMonitorWithPulse(autoTarget, pushToPerimeter);
        pushAlert("تم فحص " + ipAddr + " وإضافته للمراقبة مع نبض خاص.");
        return;
      } catch (err) {
        // جرب المصدر التالي
      }
    }

    box.innerHTML = "<span style='color:#ff7b92;'>تعذر الوصول إلى خدمة معلومات IP (تأكد من الاتصال بالإنترنت).</span>";
  }

  function addCheckedIpToPerimeter() {
    if (lastIpIntel) {
      const targetObj = {
        id: "PRM-" + Math.floor(Math.random() * 899 + 100),
        name: "PERIM-" + lastIpIntel.ip.split(".").slice(-2).join("-"),
        ip: lastIpIntel.ip,
        os: lastIpIntel.isp,
        zone: lastIpIntel.country + " (" + lastIpIntel.city + ")",
        signal: "-46 dBm (محيط)",
        status: "مثبت في المحيط",
        angle: Math.random() * Math.PI * 2,
        dist: Math.random() * 0.45 + 0.32,
        note: "أُضيف للمحيط عبر زر (+) | إحداثيات: " + lastIpIntel.lat + ", " + lastIpIntel.lon
      };
      playOpenTone();
      injectTargetIntoMonitorWithPulse(targetObj, true);
      pushAlert("تمت إضافة " + lastIpIntel.ip + " مباشرة إلى المحيط.");
    } else {
      lookupRealIP(true);
    }
  }

  // رسم خارطة اليمن الخضراء الشفافة الدوّارة داخل الرادار والنوديز
  const yemenPolygon = [
    [-0.95, -0.35], [-0.55, -0.45], [-0.1, -0.58], [0.42, -0.52],
    [0.92, -0.36], [1.02, -0.05], [0.78, 0.25], [0.45, 0.32],
    [0.12, 0.56], [-0.28, 0.44], [-0.68, 0.16], [-0.96, -0.1]
  ];

  function drawRotatingYemenMap(ctx, w, h, angle, scaleRadius) {
    const cx = w / 2, cy = h / 2;
    ctx.save();
    ctx.translate(cx, cy);
    ctx.rotate(angle);

    ctx.beginPath();
    yemenPolygon.forEach(([px, py], idx) => {
      const x = px * scaleRadius;
      const y = py * scaleRadius;
      if (idx === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    });
    ctx.closePath();

    ctx.fillStyle = "rgba(0, 255, 102, 0.11)";
    ctx.fill();
    ctx.strokeStyle = "rgba(0, 255, 102, 0.34)";
    ctx.lineWidth = 1.2;
    ctx.stroke();

    // نقطة مركزية تمثل صنعاء
    ctx.fillStyle = "rgba(0, 255, 102, 0.45)";
    ctx.beginPath();
    ctx.arc(-0.08 * scaleRadius, -0.12 * scaleRadius, 2.2, 0, Math.PI * 2);
    ctx.fill();

    ctx.restore();
  }

  // شبكة العقد الحية
  const meshCanvas = document.getElementById("meshBox");
  const meshCtx = meshCanvas.getContext("2d");
  let meshPulse = 0;
  const meshNodes = [
    { x: 0.2, y: 0.28, c: "#29a8ff" },
    { x: 0.5, y: 0.2,  c: "#00ff66" },
    { x: 0.8, y: 0.32, c: "#ff3b5c" },
    { x: 0.28, y: 0.76, c: "#00ff66" },
    { x: 0.74, y: 0.74, c: "#29a8ff" },
    { x: 0.5, y: 0.54, c: "#ffffff" }
  ];

  function pulseMesh() {
    meshPulse = 1;
    playMonitorTone();
    pushAlert("إرسال نبضة تحقق عبر عقد الشبكة فوق قطاع اليمن.");
  }

  setInterval(() => {
    const w = meshCanvas.width, h = meshCanvas.height;
    meshCtx.clearRect(0, 0, w, h);
    yemenMapAngle += 0.008;
    drawRotatingYemenMap(meshCtx, w, h, yemenMapAngle, Math.min(w, h) * 0.44);

    const pts = meshNodes.map(n => ({ x: n.x * w, y: n.y * h, c: n.c }));

    for (let i = 0; i < pts.length; i++) {
      for (let j = i + 1; j < pts.length; j++) {
        if ((i + j) % 2 === 0 || i === 5) {
          meshCtx.strokeStyle = meshPulse > 0.1 ? "rgba(0, 255, 102, 0.65)" : "rgba(41, 168, 255, 0.32)";
          meshCtx.lineWidth = meshPulse > 0.1 ? 1.7 : 1;
          meshCtx.beginPath();
          meshCtx.moveTo(pts[i].x, pts[i].y);
          meshCtx.lineTo(pts[j].x, pts[j].y);
          meshCtx.stroke();
        }
      }
    }

    pts.forEach((p, idx) => {
      const r = 3.5 + Math.sin(Date.now() / 220 + idx) * 1.1 + meshPulse * 2.5;
      meshCtx.fillStyle = p.c;
      meshCtx.beginPath();
      meshCtx.arc(p.x, p.y, r, 0, Math.PI * 2);
      meshCtx.fill();
    });

    if (meshPulse > 0) meshPulse = Math.max(0, meshPulse - 0.05);
  }, 50);

  // الرادار التفاعلي مع خارطة اليمن الخضراء الشفافة الدوّارة
  const rCanvas = document.getElementById("radarBox");
  const rCtx = rCanvas.getContext("2d");

  function getTargetCoords(t, w, h) {
    const cx = w / 2, cy = h / 2;
    const rad = Math.min(w, h) * 0.42;
    return {
      x: cx + Math.cos(t.angle) * rad * t.dist,
      y: cy + Math.sin(t.angle) * rad * t.dist,
      cx, cy, rad
    };
  }

  function handleRadarClick(ev) {
    const rect = rCanvas.getBoundingClientRect();
    const scaleX = rCanvas.width / rect.width;
    const scaleY = rCanvas.height / rect.height;
    const px = (ev.clientX - rect.left) * scaleX;
    const py = (ev.clientY - rect.top) * scaleY;

    for (const t of targetsData) {
      const pt = getTargetCoords(t, rCanvas.width, rCanvas.height);
      if (Math.hypot(px - pt.x, py - pt.y) <= 14) {
        selectAndInspectTarget(t);
        return;
      }
    }
  }

  setInterval(() => {
    const w = rCanvas.width, h = rCanvas.height;
    const cx = w / 2, cy = h / 2;
    const rad = Math.min(w, h) * 0.42;

    rCtx.clearRect(0, 0, w, h);
    drawRotatingYemenMap(rCtx, w, h, -yemenMapAngle * 0.85, rad * 0.92);

    rCtx.strokeStyle = "rgba(41, 168, 255, 0.35)";
    [0.35, 0.7, 1].forEach(m => {
      rCtx.beginPath();
      rCtx.arc(cx, cy, rad * m, 0, Math.PI * 2);
      rCtx.stroke();
    });

    if (lockedRadarAngle !== null) {
      const diff = Math.atan2(Math.sin(lockedRadarAngle - radarAngle), Math.cos(lockedRadarAngle - radarAngle));
      radarAngle += diff * 0.18;
    } else {
      radarAngle += 0.075;
    }

    rCtx.strokeStyle = "#00ff66";
    rCtx.lineWidth = 2;
    rCtx.beginPath();
    rCtx.moveTo(cx, cy);
    rCtx.lineTo(cx + Math.cos(radarAngle) * rad, cy + Math.sin(radarAngle) * rad);
    rCtx.stroke();

    targetsData.forEach(t => {
      const pt = getTargetCoords(t, w, h);
      const isSel = t.id === selectedTargetId;
      rCtx.fillStyle = isSel ? "#ffffff" : "#ff3b5c";
      rCtx.beginPath();
      rCtx.arc(pt.x, pt.y, isSel ? 4.8 : 3.4, 0, Math.PI * 2);
      rCtx.fill();
      if (isSel) {
        rCtx.strokeStyle = "#00ff66";
        rCtx.lineWidth = 1.4;
        rCtx.beginPath();
        rCtx.arc(pt.x, pt.y, 8.5, 0, Math.PI * 2);
        rCtx.stroke();
      }
    });
  }, 45);

  async function syncStats() {
    playSonarSweep();
    try {
      const res = await fetch("/api/stats");
      const d = await res.json();
      document.getElementById("cpuNum").textContent = d.cpu + "%";
      document.getElementById("pingNum").textContent = d.ping + "ms";
      pushAlert("تحديث القراءات: LOAD " + d.cpu + "% | PING " + d.ping + "ms");
      if (viewMode === "code") {
        appendLine("b", "[" + d.time + "] scan -> LOAD:" + d.cpu + "% PING:" + d.ping + "ms");
      }
    } catch (e) {}
  }

  setInterval(() => {
    document.getElementById("clock").textContent = new Date().toLocaleTimeString("en-GB");
    if (streaming && viewMode === "code") {
      const hex = Math.floor(Math.random() * 9000 + 1000).toString(16).toUpperCase();
      appendLine("b", "0x" + hex + " :: nexus_link [ASSEM ZAHER]");
    }
  }, 1200);

  runBootSequence();
  appendLine("g", "[ASSEM_ZAHER] nexus hud armed -> yemen mesh, radar & pulse monitor ready");
</script>

<script>
window.addEventListener("load",()=>{
  try{
    const saved=localStorage.getItem("AZ_TARGETS");
    if(saved && typeof targetsData!=="undefined"){
      const arr=JSON.parse(saved);
      if(Array.isArray(arr)&&arr.length){targetsData=arr;if(typeof renderTargetsList==="function")renderTargetsList();}
    }
    const origSave=window.injectTargetIntoMonitorWithPulse;
    if(typeof origSave==="function"){
      window.injectTargetIntoMonitorWithPulse=function(t,op){
        origSave(t,op);
        try{localStorage.setItem("AZ_TARGETS",JSON.stringify(targetsData.slice(0,25)));}catch(e){}
      };
    }
  }catch(e){}
});
</script>


<style>
body.low-motion *,body.low-motion *::before,body.low-motion *::after{animation:none!important;transition:none!important}
.az-bar{display:flex;gap:6px;flex-wrap:wrap;align-items:center;background:rgba(8,12,22,.94);border:1px solid #00ff66;padding:7px;margin-top:8px}
.az-bar input{flex:1;min-width:160px;background:#03060c;color:#fff;border:1px solid #29a8ff;padding:5px 8px;font-size:.68rem}
.az-panel{background:rgba(8,12,22,.94);border:1px solid #29a8ff;padding:8px;margin-top:8px;font-size:.65rem;line-height:1.45}
</style>
<script>
function toggleLowMotion(){
  document.body.classList.toggle("low-motion");
  const on=document.body.classList.contains("low-motion");
  localStorage.setItem("AZ_LOW_MOTION",on?"1":"0");
  if(typeof pushAlert==="function")pushAlert(on?"وضع توفير البطارية والبيانات: مفعل":"وضع الحركة الكاملة: مفعل");
}
window.addEventListener("DOMContentLoaded",()=>{
  if(localStorage.getItem("AZ_LOW_MOTION")==="1")document.body.classList.add("low-motion");
  const top=document.querySelector(".top-meta");
  if(top&&!document.getElementById("azNetChip")){
    const b=document.createElement("button");
    b.textContent="بطارية/بيانات";b.style.cssText="flex:none;min-width:auto;padding:3px 7px;";
    b.onclick=toggleLowMotion;top.appendChild(b);
    const sp=document.createElement("span");sp.id="azNetChip";sp.className="chip";
    const upd=()=>{const c=navigator.connection;sp.textContent=(navigator.onLine?"NET:ON":"NET:OFF")+(c&&c.effectiveType?" ("+c.effectiveType+")":"");};
    upd();window.addEventListener("online",upd);window.addEventListener("offline",upd);top.appendChild(sp);
  }
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  const cont=document.querySelector(".container");
  if(!cont||document.getElementById("azCmdBar"))return;
  const bar=document.createElement("div");
  bar.id="azCmdBar";bar.className="az-bar";
  bar.innerHTML=`<input id="azCmdIn" placeholder="أمر سريع: /ip 1.1.1.1 أو /dns tawasol.com أو /perimeter أو /clear">
    <button onclick="runAzCmd()" style="flex:none;">تنفيذ</button>
    <button onclick="toggleAzTools()" class="scan-btn" style="flex:none;">أدوات DNS/تشفير</button>`;
  const panel=document.createElement("div");
  panel.id="azToolsPanel";panel.className="az-panel";panel.style.display="none";
  panel.innerHTML=`<div><b>فحص نطاق / عناوين متعددة:</b> <input id="azMultiIn" placeholder="مثال: tawasol.com أو 1.1.1.1, 8.8.8.8" style="width:65%;background:#03060c;color:#fff;border:1px solid #00ff66;padding:3px 6px;">
    <button onclick="runMultiOrDns()" style="flex:none;">فحص</button> <button onclick="exportAzLog()" class="red-btn" style="flex:none;">تصدير</button></div>
    <div style="margin-top:6px;"><b>Base64 / Hex:</b> <input id="azEncIn" placeholder="نص للتحويل..." style="width:55%;background:#03060c;color:#fff;border:1px solid #29a8ff;padding:3px 6px;">
    <button onclick="azB64(1)" style="flex:none;">تشفير B64</button> <button onclick="azB64(0)" style="flex:none;">فك B64</button> <button onclick="azHex()" style="flex:none;">Hex</button></div>
    <div id="azOut" style="margin-top:6px;color:#8dffb8;">جاهز — جرّب /dns أو /ip أو التشفير.</div>`;
  cont.appendChild(bar);cont.appendChild(panel);
  document.getElementById("azCmdIn").addEventListener("keydown",e=>{if(e.key==="Enter")runAzCmd();});
  fetch("/api/rtt").then(r=>r.json()).then(d=>{const p=document.getElementById("pingNum");if(p&&d.rtt_ms)p.textContent=d.rtt_ms+"ms";}).catch(()=>{});
});
function toggleAzTools(){const p=document.getElementById("azToolsPanel");p.style.display=p.style.display==="none"?"block":"none";}
function azLog(m){localStorage.setItem("AZ_LOG",(localStorage.getItem("AZ_LOG")||"")+"\n"+m);const o=document.getElementById("azOut");if(o)o.textContent=m;}
function runAzCmd(){
  const raw=(document.getElementById("azCmdIn").value||"").trim();
  if(!raw)return;
  if(raw==="/clear"){localStorage.removeItem("AZ_LOG");azLog("تم مسح السجل.");return;}
  if(raw==="/perimeter"){if(typeof analyzePerimeter==="function")analyzePerimeter();return;}
  if(raw.startsWith("/ip ")){const ip=raw.slice(4).trim();const inp=document.getElementById("ipInput");if(inp){inp.value=ip;if(typeof lookupRealIP==="function")lookupRealIP(false);}}
  else if(raw.startsWith("/dns ")){document.getElementById("azToolsPanel").style.display="block";document.getElementById("azMultiIn").value=raw.slice(5).trim();runMultiOrDns();}
  else azLog("أمر غير معروف: "+raw);
}
async function runMultiOrDns(){
  const val=(document.getElementById("azMultiIn").value||"").trim();
  if(!val)return;
  if(/[a-zA-Z]/.test(val)&&!val.includes(",")){
    const r=await fetch("/api/dns?domain="+encodeURIComponent(val));const d=await r.json();
    azLog(d.ok?("DNS ["+d.domain+"]: "+(d.ips||[]).join(", ")):"DNS خطأ: "+d.error);
  }else{
    const list=val.split(/[\s,]+/).filter(Boolean).slice(0,8);
    const out=[];
    for(const ip of list){try{const r=await fetch("https://ipwho.is/"+encodeURIComponent(ip));const j=await r.json();out.push(ip+" -> "+(j.country||"?")+" ("+(j.connection?.isp||"?")+")");}catch(e){out.push(ip+" -> خطأ");}}
    azLog(out.join(" | "));
  }
}
function azB64(enc){const v=document.getElementById("azEncIn").value||"";try{azLog(enc?btoa(unescape(encodeURIComponent(v))):decodeURIComponent(escape(atob(v))));}catch(e){azLog("خطأ في Base64");}}
function azHex(){const v=document.getElementById("azEncIn").value||"";azLog([...new TextEncoder().encode(v)].map(b=>b.toString(16).padStart(2,"0")).join(" "));}
function exportAzLog(){const b=new Blob([localStorage.getItem("AZ_LOG")||""],{type:"text/plain;charset=utf-8"});const a=document.createElement("a");a.href=URL.createObjectURL(b);a.download="assem_zaher_log.txt";a.click();}
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  const oldCmd=window.runAzCmd;
  window.runAzCmd=async function(){
    const inp=document.getElementById("azCmdIn");
    const raw=(inp&&inp.value||"").trim();
    if(raw.startsWith("/probe ")){
      const parts=raw.slice(7).trim().split(/\s+/);
      const h=parts[0],p=parts[1]||"80";
      const r=await fetch("/api/probe?host="+encodeURIComponent(h)+"&port="+encodeURIComponent(p));
      const d=await r.json();
      if(typeof azLog==="function")azLog("PROBE "+h+":"+p+" -> "+d.status+" ("+d.ms+"ms)");
      return;
    }
    if(raw.startsWith("/headers ")){
      const u=raw.slice(9).trim();
      const r=await fetch("/api/headers?url="+encodeURIComponent(u));
      const d=await r.json();
      if(typeof azLog==="function")azLog(d.ok?("HTTP "+d.code+" | "+JSON.stringify(d.headers)):"HEADERS خطأ: "+d.error);
      return;
    }
    if(typeof oldCmd==="function")oldCmd();
  };
  const oldInj=window.injectTargetIntoMonitorWithPulse;
  if(typeof oldInj==="function"){
    window.injectTargetIntoMonitorWithPulse=function(t,op){
      if(typeof lastIpIntel==="object"&&lastIpIntel&&Number.isFinite(Number(lastIpIntel.lat))&&Number.isFinite(Number(lastIpIntel.lon))){
        const dLat=Number(lastIpIntel.lat)-15.3694,dLon=Number(lastIpIntel.lon)-44.191;
        t.angle=Math.atan2(dLat,dLon);
        t.dist=Math.min(0.85,Math.max(0.18,Math.hypot(dLat,dLon)/90));
      }
      oldInj(t,op);
    };
  }
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  window.azScannedGeo=null;
  const govs=[
    ["صنعاء",44.21,15.35],["عدن",45.02,12.78],["تعز",44.02,13.58],["الحديدة",42.95,14.80],
    ["إب",44.18,13.97],["حضرموت",49.10,15.93],["مأرب",45.32,15.46],["ذمار",44.40,14.55],
    ["حجة",43.60,15.69],["شبوة",46.83,14.54],["المهرة",52.18,16.21],["عمران",43.94,16.66],
    ["البيضاء",45.57,13.98],["صعدة",43.76,16.94],["الجوف",45.50,16.70],["لحج",44.88,13.06],
    ["أبين",45.36,13.01],["الضالع",44.73,13.70],["ريمة",43.71,14.64],["المحويت",43.54,15.47],
    ["سقطرى",53.82,12.46]
  ];
  const poly=[[42.5,16.4],[43.3,16.9],[44.6,17.2],[46.8,17.3],[50.5,16.6],[52.6,16.6],[52.3,15.4],[49.2,14.1],[45.5,12.7],[43.4,12.6],[42.8,14.5]];
  window.drawRotatingYemenMap=function(ctx,w,h,ang,rad){
    const cx=w/2,cy=h/2;
    ctx.save();ctx.translate(cx,cy);ctx.rotate(ang);
    const pt=(lon,lat)=>{const x=((lon-47.5)/7.5)*rad;const y=-((lat-15.0)/3.6)*rad;return [x,y];};
    ctx.beginPath();
    poly.slice(0,9).forEach(([lo,la],i)=>{const [x,y]=pt(lo,la);if(i===0)ctx.moveTo(x,y);else ctx.lineTo(x,y);});
    ctx.strokeStyle="rgba(0,255,102,0.42)";ctx.lineWidth=1.2;ctx.stroke();
    ctx.fillStyle="rgba(0,255,102,0.12)";ctx.fill();
    govs.forEach(([nm,lo,la])=>{
      const [x,y]=pt(lo,la);
      ctx.fillStyle="rgba(0,255,102,0.75)";ctx.beginPath();ctx.arc(x,y,1.8,0,Math.PI*2);ctx.fill();
      if(rad>45){ctx.fillStyle="rgba(160,255,195,0.65)";ctx.font="7px monospace";ctx.fillText(nm,x+2.5,y+2);}
    });
    if(window.azScannedGeo&&Number.isFinite(window.azScannedGeo.lat)&&Number.isFinite(window.azScannedGeo.lon)){
      const [gx,gy]=pt(window.azScannedGeo.lon,window.azScannedGeo.lat);
      const pulseR=4+Math.sin(Date.now()/140)*2.5;
      ctx.strokeStyle="#ff3b5c";ctx.lineWidth=1.6;
      ctx.beginPath();ctx.arc(gx,gy,pulseR+3,0,Math.PI*2);ctx.stroke();
      ctx.fillStyle="#ff3b5c";ctx.beginPath();ctx.arc(gx,gy,3.2,0,Math.PI*2);ctx.fill();
    }
    ctx.restore();
  };
  const oldInj=window.injectTargetIntoMonitorWithPulse;
  if(typeof oldInj==="function"){
    window.injectTargetIntoMonitorWithPulse=function(t,op){
      if(typeof lastIpIntel==="object"&&lastIpIntel){
        const la=Number(lastIpIntel.lat),lo=Number(lastIpIntel.lon);
        if(Number.isFinite(la)&&Number.isFinite(lo)){window.azScannedGeo={lat:la,lon:lo,ip:lastIpIntel.ip};}
      }
      oldInj(t,op);
    };
  }
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  const p=document.getElementById("azToolsPanel");
  if(p&&!document.getElementById("azExtraBox")){
    const d=document.createElement("div");d.id="azExtraBox";d.style.marginTop="6px";
    d.innerHTML=`<b>CIDR / SHA-256 / Jitter:</b> <input id="azExtraIn" placeholder="مثال: 192.168.1.10/24 أو نص أو نطاق" style="width:55%;background:#03060c;color:#fff;border:1px solid #00ff66;padding:3px 6px;">
      <button onclick="runCidr()" style="flex:none;">CIDR</button>
      <button onclick="runShaIps()" style="flex:none;">SHA/IPs</button>
      <button onclick="runJitter()" class="scan-btn" style="flex:none;">Jitter</button>`;
    p.appendChild(d);
  }
  const prevCmd=window.runAzCmd;
  window.runAzCmd=async function(){
    const raw=(document.getElementById("azCmdIn")?.value||"").trim();
    if(raw.startsWith("/ports ")){
      const [h,pts]=raw.slice(7).trim().split(/\s+/);
      const r=await fetch("/api/ports?host="+encodeURIComponent(h)+"&ports="+encodeURIComponent(pts||"21,22,80,443,8080"));
      const d=await r.json();
      if(typeof azLog==="function")azLog("PORTS "+h+": "+(d.results||[]).filter(x=>x.open).map(x=>x.port+"("+x.ms+"ms)").join(", ")||"لا توجد منافذ مفتوحة");
      return;
    }
    if(raw.startsWith("/ssl ")){
      const h=raw.slice(5).trim();
      const r=await fetch("/api/ssl?host="+encodeURIComponent(h));
      const d=await r.json();
      if(typeof azLog==="function")azLog(d.ok?("SSL "+d.host+" ["+d.proto+"] -> "+d.issuer+" | Exp: "+d.expires):"SSL خطأ: "+d.error);
      return;
    }
    if(typeof prevCmd==="function")prevCmd();
  };
});
function runCidr(){
  const v=(document.getElementById("azExtraIn")?.value||"").trim();
  const m=v.match(/^(\d+\.\d+\.\d+\.\d+)\/(\d+)$/);
  if(!m||Number(m[2])>32){if(typeof azLog==="function")azLog("صيغة CIDR مثل: 192.168.1.0/24");return;}
  const ipN=m[1].split(".").reduce((a,b)=>(a<<8)+Number(b),0)>>>0;
  const mask=(0xffffffff<<(32-Number(m[2])))>>>0;
  const net=(ipN&mask)>>>0, bcast=(net|(~mask>>>0))>>>0;
  const fmt=n=>[24,16,8,0].map(s=>(n>>>s)&255).join(".");
  if(typeof azLog==="function")azLog("CIDR "+v+" | Net: "+fmt(net)+" | Mask: "+fmt(mask)+" | Bcast: "+fmt(bcast)+" | Hosts: "+Math.max(0,(2**(32-Number(m[2])))-2));
}
async function runShaIps(){
  const v=document.getElementById("azExtraIn")?.value||"";
  const ips=(v.match(/\b(?:\d{1,3}\.){3}\d{1,3}\b/g)||[]).join(", ");
  const buf=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(v));
  const hex=[...new Uint8Array(buf)].map(b=>b.toString(16).padStart(2,"0")).join("").slice(0,24);
  if(typeof azLog==="function")azLog("SHA256: "+hex+"... | IPs: "+(ips||"لا يوجد"));
}
async function runJitter(){
  const times=[];
  for(let i=0;i<4;i++){const t0=performance.now();await fetch("/api/rtt",{cache:"no-store"});times.push(performance.now()-t0);}
  const avg=(times.reduce((a,b)=>a+b,0)/times.length).toFixed(1);
  const jit=(Math.max(...times)-Math.min(...times)).toFixed(1);
  if(typeof azLog==="function")azLog("JITTER AVG: "+avg+"ms | JITTER: "+jit+"ms");
}
</script>


<style>
.az-map-modal{position:fixed;inset:0;z-index:80;background:rgba(3,6,12,.96);display:none;flex-direction:column;align-items:center;justify-content:center;padding:12px;gap:10px}
.az-map-modal.open{display:flex}
.az-map-modal canvas{width:100%;max-width:560px;height:300px;border:1.5px solid #00ff66;background:#050811}
</style>
<script>
window.addEventListener("DOMContentLoaded",()=>{
  const govs=[
    ["صنعاء",44.21,15.35],["عدن",45.02,12.78],["تعز",44.02,13.58],["الحديدة",42.95,14.80],
    ["إب",44.18,13.97],["حضرموت",49.10,15.93],["مأرب",45.32,15.46],["ذمار",44.40,14.55],
    ["حجة",43.60,15.69],["شبوة",46.83,14.54],["المهرة",52.18,16.21],["عمران",43.94,16.66],
    ["البيضاء",45.57,13.98],["صعدة",43.76,16.94],["الجوف",45.50,16.70],["لحج",44.88,13.06],
    ["أبين",45.36,13.01],["الضالع",44.73,13.70],["ريمة",43.71,14.64],["المحويت",43.54,15.47],
    ["سقطرى",53.82,12.46]
  ];
  const poly=[[42.5,16.4],[43.3,16.9],[44.6,17.2],[46.8,17.3],[50.5,16.6],[52.6,16.6],[52.3,15.4],[49.2,14.1],[45.5,12.7],[43.4,12.6],[42.8,14.5]];
  function nearestGov(lat,lon){
    let best=govs[0],dMin=1e9;
    for(const g of govs){const d=Math.hypot(g[1]-lon,g[2]-lat);if(d<dMin){dMin=d;best=g;}}
    return best[0];
  }
  window.drawYemenDetailed=function(ctx,w,h,ang,rad,zoomed){
    const cx=w/2,cy=h/2;
    ctx.save();ctx.translate(cx,cy);ctx.rotate(ang);
    const pt=(lon,lat)=>[((lon-47.5)/7.5)*rad,-((lat-15.0)/3.6)*rad];
    ctx.beginPath();
    poly.slice(0,9).forEach(([lo,la],i)=>{const [x,y]=pt(lo,la);if(i===0)ctx.moveTo(x,y);else ctx.lineTo(x,y);});
    ctx.strokeStyle="rgba(0,255,102,0.55)";ctx.lineWidth=zoomed?1.8:1.2;ctx.stroke();
    ctx.fillStyle="rgba(0,255,102,0.14)";ctx.fill();
    govs.forEach(([nm,lo,la])=>{
      const [x,y]=pt(lo,la);
      ctx.fillStyle="#00ff66";ctx.beginPath();ctx.arc(x,y,zoomed?2.8:1.8,0,Math.PI*2);ctx.fill();
      if(zoomed||rad>45){
        ctx.fillStyle=zoomed?"#eafff2":"rgba(170,255,205,0.72)";
        ctx.font=zoomed?"bold 11px monospace":"7px monospace";
        ctx.fillText(nm,x+4,y+3);
      }
    });
    const g=window.azScannedGeo;
    if(g&&Number.isFinite(g.lat)&&Number.isFinite(g.lon)){
      const [gx,gy]=pt(g.lon,g.lat);
      const rPulse=(zoomed?7:4)+Math.sin(Date.now()/140)*2.5;
      ctx.strokeStyle="#ff3b5c";ctx.lineWidth=zoomed?2.2:1.6;
      ctx.beginPath();ctx.arc(gx,gy,rPulse+3,0,Math.PI*2);ctx.stroke();
      ctx.fillStyle="#ff3b5c";ctx.beginPath();ctx.arc(gx,gy,zoomed?4.2:3.2,0,Math.PI*2);ctx.fill();
      if(zoomed){
        const govName=nearestGov(g.lat,g.lon);
        ctx.fillStyle="#ff6b84";ctx.font="bold 12px monospace";
        ctx.fillText("IP -> "+govName,gx+7,gy-4);
      }
    }
    ctx.restore();
  };
  const origDraw=window.drawRotatingYemenMap;
  window.drawRotatingYemenMap=function(ctx,w,h,ang,rad){
    if(typeof window.drawYemenDetailed==="function")window.drawYemenDetailed(ctx,w,h,ang,rad,false);
    else if(typeof origDraw==="function")origDraw(ctx,w,h,ang,rad);
  };
  const origInj=window.injectTargetIntoMonitorWithPulse;
  if(typeof origInj==="function"){
    window.injectTargetIntoMonitorWithPulse=function(t,op){
      if(typeof lastIpIntel==="object"&&lastIpIntel){
        const la=Number(lastIpIntel.lat),lo=Number(lastIpIntel.lon);
        if(Number.isFinite(la)&&Number.isFinite(lo)){
          const govName=nearestGov(la,lo);
          window.azScannedGeo={lat:la,lon:lo,ip:lastIpIntel.ip,gov:govName};
          t.zone=(t.zone||"")+" | محافظة: "+govName;
          if(typeof pushAlert==="function")pushAlert("موقع الـ IP "+lastIpIntel.ip+" قرب محافظة: "+govName);
          if(typeof azLog==="function")azLog("GEO IP "+lastIpIntel.ip+" -> أقرب محافظة: "+govName);
        }
      }
      origInj(t,op);
    };
  }
  const modal=document.createElement("div");
  modal.id="azMapModal";modal.className="az-map-modal";
  modal.innerHTML=`<div style="color:#7dffb0;font-size:.82rem;font-weight:bold;">خارطة اليمن المكبّرة — المحافظات وموقع الـ IP</div>
    <canvas id="azBigMap" width="560" height="300"></canvas>
    <button onclick="document.getElementById('azMapModal').classList.remove('open')" style="flex:none;padding:6px 16px;">إغلاق التكبير</button>`;
  document.body.appendChild(modal);
  const openZoom=()=>{modal.classList.add("open");};
  document.getElementById("radarBox")?.addEventListener("dblclick",openZoom);
  document.getElementById("meshBox")?.addEventListener("dblclick",openZoom);
  const top=document.querySelector(".top-meta");
  if(top&&!document.getElementById("azZoomBtn")){
    const zb=document.createElement("button");zb.id="azZoomBtn";zb.textContent="تكبير الخريطة";
    zb.style.cssText="flex:none;min-width:auto;padding:3px 7px;";zb.onclick=openZoom;top.appendChild(zb);
  }
  setInterval(()=>{
    if(!modal.classList.contains("open"))return;
    const bc=document.getElementById("azBigMap");if(!bc)return;
    const bctx=bc.getContext("2d");bctx.clearRect(0,0,bc.width,bc.height);
    window.drawYemenDetailed(bctx,bc.width,bc.height,0,Math.min(bc.width,bc.height)*0.44,true);
  },60);
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  const p=document.getElementById("azToolsPanel");
  if(p&&!document.getElementById("azChainBox")){
    const d=document.createElement("div");d.id="azChainBox";d.style.marginTop="6px";
    d.innerHTML=`<b>Chain / Compare / Decode:</b> <input id="azChainIn" placeholder="مثال: 1.1.1.1 أو tawasol.com أو نص مشفر" style="width:52%;background:#03060c;color:#fff;border:1px solid #ff3b5c;padding:3px 6px;">
      <button onclick="runChain()" class="red-btn" style="flex:none;">Chain</button>
      <button onclick="runCompareTargets()" style="flex:none;">مقارنة</button>
      <button onclick="runMultiDecode()" class="scan-btn" style="flex:none;">Decode+Ent</button>`;
    p.appendChild(d);
  }
  const prev=window.runAzCmd;
  window.runAzCmd=function(){
    const raw=(document.getElementById("azCmdIn")?.value||"").trim();
    if(raw.startsWith("/chain ")){document.getElementById("azToolsPanel").style.display="block";document.getElementById("azChainIn").value=raw.slice(7).trim();runChain();return;}
    if(typeof prev==="function")prev();
  };
});
async function runChain(){
  const t=(document.getElementById("azChainIn")?.value||"").trim();if(!t)return;
  let ip=t;
  if(/[a-zA-Z]/.test(t)&&!/^(\d+\.){3}\d+$/.test(t)){
    const dr=await fetch("/api/dns?domain="+encodeURIComponent(t));const dd=await dr.json();
    if(dd.ok&&dd.ips&&dd.ips[0])ip=dd.ips[0];
  }
  const pr=await fetch("/api/ports?host="+encodeURIComponent(ip)+"&ports=80,443");const pd=await pr.json();
  const openPts=(pd.results||[]).filter(x=>x.open).map(x=>x.port).join(",")||"none";
  const ipInp=document.getElementById("ipInput");if(ipInp)ipInp.value=ip;
  if(typeof lookupRealIP==="function")await lookupRealIP(true);
  if(typeof azLog==="function")azLog("CHAIN ["+t+" -> "+ip+"] OpenPorts: "+openPts);
}
function runCompareTargets(){
  const list=typeof targetsData!=="undefined"?targetsData:[];
  if(list.length<2){if(typeof azLog==="function")azLog("تحتاج هدفين على الأقل للمقارنة.");return;}
  const a=list[0],b=list[1];
  if(typeof azLog==="function")azLog("CMP: ["+a.name+" | "+a.ip+" | "+a.zone+"] VS ["+b.name+" | "+b.ip+" | "+b.zone+"]");
}
function runMultiDecode(){
  const v=(document.getElementById("azChainIn")?.value||"").trim();if(!v)return;
  const freq={};for(const ch of v)freq[ch]=(freq[ch]||0)+1;
  const ent=Object.values(freq).reduce((s,c)=>{const p=c/v.length;return s-p*Math.log2(p);},0).toFixed(2);
  let b64="-";try{b64=decodeURIComponent(escape(atob(v)));}catch(e){}
  const rot13=v.replace(/[a-zA-Z]/g,c=>String.fromCharCode((c<="Z"?90:122)>=(c=c.charCodeAt(0)+13)?c:c-26));
  if(typeof azLog==="function")azLog("ENTROPY: "+ent+" | B64->: "+b64+" | ROT13: "+rot13);
}
</script>


<style>
body.ultra-light .stars-layer,body.ultra-light .grid-layer,body.ultra-light canvas{opacity:0.22!important}
</style>
<script>
window.addEventListener("DOMContentLoaded",()=>{
  const top=document.querySelector(".top-meta");
  if(top&&!document.getElementById("azUltraBtn")){
    const ub=document.createElement("button");ub.id="azUltraBtn";ub.textContent="وضع ميداني خفيف";
    ub.style.cssText="flex:none;min-width:auto;padding:3px 7px;";
    ub.onclick=()=>{
      document.body.classList.toggle("ultra-light");
      const on=document.body.classList.contains("ultra-light");
      localStorage.setItem("AZ_ULTRA",on?"1":"0");
      if(typeof azLog==="function")azLog(on?"وضع ميداني فائق السرعة: مفعل":"وضع ميداني فائق السرعة: متوقف");
    };
    top.appendChild(ub);
    if(localStorage.getItem("AZ_ULTRA")==="1")document.body.classList.add("ultra-light");
  }
  let prevLen=(typeof targetsData!=="undefined"&&Array.isArray(targetsData))?targetsData.length:0;
  setInterval(()=>{
    try{
      if(typeof targetsData!=="undefined"&&Array.isArray(targetsData)){
        if(targetsData.length>prevLen){
          const last=targetsData[0];
          if(typeof pushAlert==="function")pushAlert("تنبيه ذكي: هدف جديد مضاف -> "+(last.ip||last.name||"هدف"));
          if(typeof azLog==="function")azLog("WATCH ALERT: هدف جديد -> "+(last.ip||"")+" ("+(last.zone||"")+")");
        }
        prevLen=targetsData.length;
      }
      const pEl=document.getElementById("pingNum");
      const ms=parseFloat((pEl&&pEl.textContent)||"0");
      if(ms>180&&typeof azLog==="function")azLog("WATCH ALERT: ارتفاع زمن الاستجابة "+ms+"ms");
    }catch(e){}
  },5000);
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  const p=document.getElementById("azToolsPanel");
  if(p&&!document.getElementById("azLanBtn")){
    const b=document.createElement("button");
    b.id="azLanBtn";b.textContent="فحص الشبكة المحلية";b.className="scan-btn";
    b.style.cssText="flex:none;margin-top:6px;";
    b.onclick=async()=>{
      const r=await fetch("/api/lan");const d=await r.json();
      if(!d.ok){if(typeof azLog==="function")azLog("LAN خطأ: "+d.error);return;}
      const txt=(d.devices||[]).map(x=>x.ip+" ("+x.mac+")").join(" | ")||"لا توجد أجهزة نشطة في جدول ARP";
      if(typeof azLog==="function")azLog("LAN ["+d.count+"]: "+txt);
    };
    p.appendChild(b);
  }
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  const b=document.getElementById("azLanBtn");
  if(!b)return;
  b.onclick=async()=>{
    const r=await fetch("/api/lan");const d=await r.json();
    if(!d.ok){if(typeof azLog==="function")azLog("LAN خطأ: "+d.error);return;}
    const lip=d.local_ip||"127.0.0.1";
    const gw=lip.split(".").slice(0,3).join(".")+".1";
    let gwTxt="";
    try{const pr=await fetch("/api/probe?host="+encodeURIComponent(gw)+"&port=80");const pd=await pr.json();gwTxt=" | GW("+gw+":80): "+pd.status+" ("+pd.ms+"ms)";}catch(e){}
    const nb=(d.neighbors&&d.neighbors.length)?d.neighbors.join(" | "):"جدول الجيران مقيد في أندرويد";
    if(typeof azLog==="function")azLog("LOCAL IP: "+lip+gwTxt+" | "+nb);
  };
});
</script>


<script>
window.azClassifyIp=function(ip){
  if(!ip)return "UNKNOWN";
  if(ip.startsWith("127."))return "LOOPBACK";
  const p=ip.split(".").map(Number);
  if(p.length!==4||p.some(n=>Number.isNaN(n)))return "HOST/IPv6";
  if(p[0]===10)return p[1]===96?"CARRIER/CGNAT":"PRIVATE-10";
  if(p[0]===192&&p[1]===168)return "PRIVATE-LAN";
  if(p[0]===172&&p[1]>=16&&p[1]<=31)return "PRIVATE-172";
  if(p[0]===100&&p[1]>=64&&p[1]<=127)return "CGNAT";
  return "PUBLIC";
};
window.azExportReport=function(){
  const rep={
    time:new Date().toISOString(),
    lastIp:window.lastIpIntel||null,
    geo:window.azScannedGeo||null,
    targetsCount:(typeof targetsData!=="undefined"&&Array.isArray(targetsData))?targetsData.length:0
  };
  const txt=JSON.stringify(rep,null,2);
  if(typeof azLog==="function")azLog("REPORT READY: "+txt.slice(0,220)+"...");
  if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(txt).catch(()=>{});}
};
window.addEventListener("DOMContentLoaded",()=>{
  const p=document.getElementById("azToolsPanel");
  if(p&&!document.getElementById("azReportBtn")){
    const b=document.createElement("button");
    b.id="azReportBtn";b.textContent="تصدير تقرير الاستخبارات";
    b.style.cssText="flex:none;margin-top:6px;";
    b.onclick=window.azExportReport;
    p.appendChild(b);
  }
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  document.addEventListener("input",(e)=>{
    const el=e.target;
    if(el&&(el.tagName==="INPUT"||el.tagName==="TEXTAREA")&&typeof el.value==="string"){
      const clean=el.value.replace(/[\u200b-\u200f\ufeff]/g,"");
      if(clean!==el.value){const pos=el.selectionStart;el.value=clean;if(pos!=null)el.setSelectionRange(pos,pos);}
    }
  },true);
  const p=document.getElementById("azToolsPanel");
  if(p&&!document.getElementById("azFpBtn")){
    const b=document.createElement("button");
    b.id="azFpBtn";b.textContent="فحص البصمة والأمان (FP)";b.className="scan-btn";
    b.style.cssText="flex:none;margin-top:6px;";
    b.onclick=async()=>{
      const t=(document.getElementById("azChainIn")?.value||document.getElementById("ipInput")?.value||"").trim();
      if(!t){if(typeof azLog==="function")azLog("أدخل نطاقاً أو رابطاً في حقل Chain لفحص البصمة.");return;}
      const r=await fetch("/api/fp?target="+encodeURIComponent(t));const d=await r.json();
      if(!d.ok){if(typeof azLog==="function")azLog("FP خطأ: "+d.error);return;}
      if(typeof azLog==="function")azLog("FP ["+d.status+"] Server: "+d.server+" | Tech: "+d.powered_by+" | MissingSec: "+(d.missing_sec||[]).join(","));
    };
    p.appendChild(b);
  }
  const origInj=window.injectTargetIntoMonitorWithPulse;
  if(typeof origInj==="function"&&typeof window.azClassifyIp==="function"){
    window.injectTargetIntoMonitorWithPulse=function(t,op){
      if(t&&t.ip){const tp=window.azClassifyIp(t.ip);t.zone=(t.zone||"")+" ["+tp+"]";}
      origInj(t,op);
    };
  }
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  if(!window.lastIpIntel&&window.azScannedGeo){window.lastIpIntel=window.azScannedGeo;}
  const origFetch=window.fetch;
  window.fetch=async function(...args){
    const res=await origFetch.apply(this,args);
    try{
      const url=String(args[0]||"");
      if(url.includes("/api/ip")||url.includes("/api/geo")){
        const clone=res.clone();
        const data=await clone.json().catch(()=>null);
        if(data&&(data.ip||data.lat)){
          window.lastIpIntel=data;
          if(data.lat&&data.lon)window.azScannedGeo={ip:data.ip||"",lat:data.lat,lon:data.lon,city:data.city||"",region:data.region||""};
          if(typeof window.azRefreshHud==="function")window.azRefreshHud();
        }
      }
    }catch(e){}
    return res;
  };
  if(!document.getElementById("azTelemetryBar")){
    const bar=document.createElement("div");
    bar.id="azTelemetryBar";
    bar.style.cssText="position:sticky;top:0;z-index:999;display:flex;flex-wrap:wrap;gap:8px;align-items:center;justify-content:space-between;padding:8px 12px;background:rgba(8,14,26,0.92);backdrop-filter:blur(8px);border-bottom:1px solid rgba(56,189,248,0.35);font-size:12px;color:#e2e8f0;";
    bar.innerHTML=`<span id="azHudNet">NET: --</span><span id="azHudTargets">TARGETS: 0</span><button id="azHudRepBtn" style="padding:4px 10px;border-radius:6px;border:1px solid #38bdf8;background:#0f172a;color:#38bdf8;cursor:pointer;font-size:11px;">تقرير</button>`;
    document.body.prepend(bar);
    document.getElementById("azHudRepBtn").onclick=()=>window.azOpenReportModal();
  }
  window.azRefreshHud=function(){
    const tCnt=(typeof targetsData!=="undefined"&&Array.isArray(targetsData))?targetsData.length:0;
    const elT=document.getElementById("azHudTargets");
    if(elT)elT.textContent="TARGETS: "+tCnt;
  };
  window.azOpenReportModal=function(){
    if(!window.lastIpIntel&&window.azScannedGeo)window.lastIpIntel=window.azScannedGeo;
    const rep={time:new Date().toISOString(),lastIp:window.lastIpIntel||null,geo:window.azScannedGeo||null,targetsCount:(typeof targetsData!=="undefined"&&Array.isArray(targetsData))?targetsData.length:0};
    let m=document.getElementById("azRepModal");
    if(!m){
      m=document.createElement("div");
      m.id="azRepModal";
      m.style.cssText="position:fixed;inset:0;z-index:9999;background:rgba(2,6,23,0.85);display:flex;align-items:center;justify-content:center;padding:14px;";
      m.innerHTML=`<div style="width:100%;max-width:520px;background:#0b1324;border:1px solid #38bdf8;border-radius:12px;padding:14px;color:#f8fafc;"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;"><strong>Intel Report</strong><button id="azRepClose" style="background:#1e293b;color:#f87171;border:none;border-radius:6px;padding:4px 8px;cursor:pointer;">إغلاق</button></div><textarea id="azRepBox" rows="10" style="width:100%;background:#020617;color:#38bdf8;border:1px solid #1e293b;border-radius:8px;padding:8px;font-size:12px;"></textarea><div style="display:flex;gap:8px;margin-top:10px;"><button id="azRepCopy" style="flex:1;padding:7px;border-radius:8px;border:none;background:#0284c7;color:#fff;cursor:pointer;">نسخ</button><button id="azRepDl" style="flex:1;padding:7px;border-radius:8px;border:none;background:#059669;color:#fff;cursor:pointer;">تنزيل JSON</button></div></div>`;
      document.body.appendChild(m);
      document.getElementById("azRepClose").onclick=()=>m.style.display="none";
      document.getElementById("azRepCopy").onclick=()=>{const b=document.getElementById("azRepBox");b.select();navigator.clipboard?.writeText(b.value).catch(()=>{});if(typeof azLog==="function")azLog("تم نسخ التقرير.");};
      document.getElementById("azRepDl").onclick=()=>{const b=document.getElementById("azRepBox");const blob=new Blob([b.value],{type:"application/json"});const a=document.createElement("a");a.href=URL.createObjectURL(blob);a.download="assem-intel-report.json";a.click();};
    }
    document.getElementById("azRepBox").value=JSON.stringify(rep,null,2);
    m.style.display="flex";
  };
  window.azRefreshHud();
  fetch("/api/lan").then(r=>r.json()).then(d=>{
    if(d&&d.ok&&d.local_ip){
      const tp=typeof window.azClassifyIp==="function"?window.azClassifyIp(d.local_ip):"IP";
      const elN=document.getElementById("azHudNet");
      if(elN)elN.textContent="IP: "+d.local_ip+" ["+tp+"]";
    }
  }).catch(()=>{});
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  const bar=document.getElementById("azTelemetryBar");
  if(bar&&!document.getElementById("azHudFoldBtn")){
    const fb=document.createElement("button");
    fb.id="azHudFoldBtn";fb.textContent="طي/فتح الأدوات";
    fb.style.cssText="padding:4px 10px;border-radius:6px;border:1px solid #34d399;background:#0f172a;color:#34d399;cursor:pointer;font-size:11px;";
    fb.onclick=()=>{
      const p=document.getElementById("azToolsPanel");
      if(p)p.style.display=(p.style.display==="none")?"":"none";
    };
    bar.insertBefore(fb,document.getElementById("azHudRepBtn"));
  }
  const origLog=window.azLog;
  if(typeof origLog==="function"&&!window._azHudLogHooked){
    window._azHudLogHooked=true;
    window.azLog=function(msg){
      const m=String(msg||"");
      const jm=m.match(/JITTER:\s*([\d.]+)ms/i);
      if(jm&&bar){
        const val=parseFloat(jm[1]);
        const lvl=val<80?"STABLE":(val<180?"MODERATE":"HIGH-JITTER");
        let jEl=document.getElementById("azHudJitter");
        if(!jEl){jEl=document.createElement("span");jEl.id="azHudJitter";bar.insertBefore(jEl,document.getElementById("azHudTargets"));}
        jEl.textContent="JITTER: "+val.toFixed(1)+"ms ["+lvl+"]";
        jEl.style.color=val<80?"#34d399":(val<180?"#fbbf24":"#f87171");
      }
      if(m.includes("MissingSec:")&&typeof window.azOpenReportModal==="function"){
        window._azLastFp=m;
      }
      origLog(msg);
    };
  }
});
</script>


<style>
@keyframes azPulseRing{0%{transform:scale(.45);opacity:.95}100%{transform:scale(1.65);opacity:0}}
#azScanOverlay{position:fixed;inset:0;z-index:9998;display:none;flex-direction:column;align-items:center;justify-content:center;background:rgba(2,8,20,.84);backdrop-filter:blur(4px);color:#38bdf8;font-family:monospace;pointer-events:none;}
#azScanOverlay .ring{position:absolute;width:130px;height:130px;border:2px solid #38bdf8;border-radius:50%;animation:azPulseRing 1.3s infinite ease-out;}
#azScanOverlay .ring2{animation-delay:.45s;border-color:#34d399;}
</style>
<script>
window.addEventListener("DOMContentLoaded",()=>{
  if(!document.getElementById("azScanOverlay")){
    const ov=document.createElement("div");
    ov.id="azScanOverlay";
    ov.innerHTML=`<div style="position:relative;width:140px;height:140px;display:flex;align-items:center;justify-content:center;margin-bottom:14px;"><div class="ring"></div><div class="ring ring2"></div><span style="font-size:12px;color:#e2e8f0;">RADAR</span></div><div id="azScanTitle" style="font-size:14px;font-weight:bold;letter-spacing:1px;">PERIMETER SCAN ACTIVE</div><div id="azScanSub" style="font-size:12px;color:#34d399;margin-top:6px;">INITIALIZING SENSORS...</div>`;
    document.body.appendChild(ov);
  }
  const lines=["SWEEPING SECTOR...","PINGING RELAY NODES...","CORRELATING SIGNALS...","LOCKING TARGETS..."];
  const btns=[...document.querySelectorAll("button")].filter(b=>/تحليل المحيط|perimeter|scan/i.test(b.textContent||""));
  btns.forEach(btn=>{
    if(btn.dataset.azScanHooked)return;
    btn.dataset.azScanHooked="1";
    btn.addEventListener("click",()=>{
      const ov=document.getElementById("azScanOverlay");
      const sub=document.getElementById("azScanSub");
      if(!ov||!sub)return;
      ov.style.display="flex";
      let i=0;
      sub.textContent=lines[0];
      const iv=setInterval(()=>{i=(i+1)%lines.length;sub.textContent=lines[i];},360);
      setTimeout(()=>{clearInterval(iv);ov.style.display="none";},1500);
    },true);
  });
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  window.azHistory=JSON.parse(localStorage.getItem("az_scan_history_v1")||"[]");
  window.azPushHistory=function(type,summary){
    if(!summary)return;
    window.azHistory.unshift({time:new Date().toLocaleTimeString(),type:type||"LOG",summary:String(summary).slice(0,180)});
    window.azHistory=window.azHistory.slice(0,15);
    try{localStorage.setItem("az_scan_history_v1",JSON.stringify(window.azHistory));}catch(e){}
  };
  const origLog=window.azLog;
  if(typeof origLog==="function"&&!window._azHistHooked){
    window._azHistHooked=true;
    window.azLog=function(msg){
      const t=String(msg||"");
      if(t.includes("FP ["))window.azPushHistory("FP",t);
      else if(t.includes("JITTER:"))window.azPushHistory("JITTER",t);
      else if(t.includes("IP:")||t.includes("GW("))window.azPushHistory("NET",t);
      origLog(msg);
    };
  }
  const bar=document.getElementById("azTelemetryBar");
  if(bar&&!document.getElementById("azFocusBtn")){
    const fb=document.createElement("button");
    fb.id="azFocusBtn";fb.textContent="تركيز ميداني";
    fb.style.cssText="padding:4px 10px;border-radius:6px;border:1px solid #f59e0b;background:#0f172a;color:#fbbf24;cursor:pointer;font-size:11px;";
    fb.onclick=()=>{
      const on=document.body.dataset.azFocus==="1";
      document.body.dataset.azFocus=on?"0":"1";
      const p=document.getElementById("azToolsPanel");
      if(p)p.style.display=on?"":"none";
      fb.style.background=on?"#0f172a":"#451a03";
      if(typeof azLog==="function")azLog(on?"تم إيقاف وضع التركيز الميداني.":"تم تفعيل وضع التركيز الميداني.");
    };
    bar.insertBefore(fb,document.getElementById("azHudRepBtn"));
  }
  const origOpen=window.azOpenReportModal;
  if(typeof origOpen==="function"&&!window._azRepHistHooked){
    window._azRepHistHooked=true;
    window.azOpenReportModal=function(){
      origOpen();
      const box=document.getElementById("azRepBox");
      if(box){
        try{
          const cur=JSON.parse(box.value||"{}");
          cur.recentHistory=window.azHistory||[];
          box.value=JSON.stringify(cur,null,2);
        }catch(e){}
      }
    };
  }
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  const origLog2=window.azLog;
  if(typeof origLog2==="function"&&!window._azIpAutoHook){
    window._azIpAutoHook=true;
    window.azLog=function(msg){
      const txt=String(msg||"");
      const m=txt.match(/\b(?:\d{1,3}\.){3}\d{1,3}\b/);
      if(m){
        const ip=m[0];
        const tp=typeof window.azClassifyIp==="function"?window.azClassifyIp(ip):"IP";
        window.lastIpIntel=Object.assign({},window.lastIpIntel||{}, {ip:ip,type:tp,geo:window.azScannedGeo||null});
      }
      origLog2(msg);
    };
  }
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  fetch("/api/lan_hotspot").then(r=>r.json()).then(d=>{
    if(d&&d.ok&&d.local_ip){
      const tp=typeof window.azClassifyIp==="function"?window.azClassifyIp(d.local_ip):"HOTSPOT";
      const elN=document.getElementById("azHudNet");
      if(elN)elN.textContent="IP: "+d.local_ip+" ["+tp+"] | GW: "+(d.gateway||"--");
      if(typeof azLog==="function")azLog("HOTSPOT IP: "+d.local_ip+" ["+tp+"] | GW: "+(d.gateway||"--"));
    }
  }).catch(()=>{});
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  const p=document.getElementById("azToolsPanel");
  if(p&&!document.getElementById("azPeersBtn")){
    const b=document.createElement("button");
    b.id="azPeersBtn";b.textContent="أجهزة الشبكة / المتصلون";b.className="scan-btn";
    b.style.cssText="flex:none;margin-top:6px;";
    b.onclick=async()=>{
      if(typeof azLog==="function")azLog("جارٍ البحث عن أجهزة الشبكة...");
      try{
        const r=await fetch("/api/peers");const d=await r.json();
        if(!d.ok){if(typeof azLog==="function")azLog("تعذر فحص أجهزة الشبكة.");return;}
        if(!d.count){if(typeof azLog==="function")azLog("لم تظهر أجهزة أخرى (قد يكون عزل الشبكة مفعلاً أو أندرويد يقيّد جدول ARP).");return;}
        const list=d.peers.map(x=>x.ip+" ("+x.mac+" | "+x.src+")").join(" ، ");
        if(typeof azLog==="function")azLog("الأجهزة المكتشفة ["+d.count+"]: "+list);
      }catch(e){if(typeof azLog==="function")azLog("خطأ أثناء جلب أجهزة الشبكة.");}
    };
    p.appendChild(b);
  }
});
</script>


<style>
body.az-stealth #azToolsPanel,body.az-stealth #azRepModal,body.az-stealth #azScanOverlay{display:none!important;}
body.az-stealth{filter:hue-rotate(140deg) saturate(1.25);}
.az-stealth-mask{filter:blur(4px);transition:filter .2s;}
body.az-stealth .az-ip-mask{filter:blur(5px);}
</style>
<script>
window.addEventListener("DOMContentLoaded",()=>{
  const bar=document.getElementById("azTelemetryBar");
  if(bar&&!document.getElementById("azScopeCanvas")){
    const cv=document.createElement("canvas");
    cv.id="azScopeCanvas";cv.width=110;cv.height=24;
    cv.style.cssText="border:1px solid rgba(52,211,153,.4);border-radius:5px;background:#020617;";
    bar.insertBefore(cv,document.getElementById("azHudTargets"));
    const ctx=cv.getContext("2d");
    let pts=new Array(24).fill(12);
    window.azPulseScope=function(ms){
      const v=Math.max(3,Math.min(21,22-(Number(ms)||60)/12));
      pts.push(v);pts.shift();
      ctx.clearRect(0,0,cv.width,cv.height);
      ctx.strokeStyle=(Number(ms)>180)?"#f87171":"#34d399";
      ctx.lineWidth=1.6;ctx.beginPath();
      pts.forEach((y,i)=>{const x=i*(cv.width/(pts.length-1));if(i===0)ctx.moveTo(x,y);else ctx.lineTo(x,y);});
      ctx.stroke();
    };
    setInterval(()=>{
      const t0=performance.now();
      fetch("/api/lan_hotspot").then(()=>{window.azPulseScope(performance.now()-t0);}).catch(()=>window.azPulseScope(220));
    },2500);
  }
  if(bar&&!document.getElementById("azStealthBtn")){
    const sb=document.createElement("button");
    sb.id="azStealthBtn";sb.textContent="تخفي";
    sb.style.cssText="padding:4px 10px;border-radius:6px;border:1px solid #f43f5e;background:#0f172a;color:#fb7185;cursor:pointer;font-size:11px;";
    sb.onclick=()=>{
      document.body.classList.toggle("az-stealth");
      const on=document.body.classList.contains("az-stealth");
      sb.style.background=on?"#4c0519":"#0f172a";
      if(typeof azLog==="function")azLog(on?"تم تفعيل وضع التخفي وإخفاء البيانات الحساسة.":"تم إيقاف وضع التخفي.");
    };
    bar.insertBefore(sb,document.getElementById("azHudRepBtn"));
  }
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  const bar=document.getElementById("azTelemetryBar");
  if(bar&&!document.getElementById("azVaultBtn")){
    const vb=document.createElement("button");
    vb.id="azVaultBtn";vb.textContent="خزنة العمليات";
    vb.style.cssText="padding:4px 10px;border-radius:6px;border:1px solid #a78bfa;background:#0f172a;color:#c4b5fd;cursor:pointer;font-size:11px;";
    vb.onclick=()=>{
      let dr=document.getElementById("azVaultDrawer");
      if(!dr){
        dr=document.createElement("div");
        dr.id="azVaultDrawer";
        dr.style.cssText="position:fixed;top:46px;right:10px;width:min(360px,92vw);max-height:70vh;overflow:auto;z-index:9997;background:rgba(10,16,32,.96);backdrop-filter:blur(10px);border:1px solid #a78bfa;border-radius:12px;padding:12px;color:#f1f5f9;font-size:12px;";
        document.body.appendChild(dr);
      }
      if(dr.style.display==="block"){dr.style.display="none";return;}
      const items=window.azHistory||[];
      const htmlItems=items.length?items.map((it,idx)=>`<div style="border-bottom:1px solid #1e293b;padding:6px 0;display:flex;justify-content:space-between;gap:8px;align-items:center;"><div><strong style="color:#38bdf8;">[${it.type}]</strong> <span style="color:#94a3b8;font-size:10px;">${it.time}</span><div>${it.summary}</div></div><button data-idx="${idx}" class="azVRestore" style="padding:3px 7px;border-radius:5px;border:1px solid #34d399;background:#064e3b;color:#a7f3d0;cursor:pointer;font-size:10px;">توثيق</button></div>`).join(""):`<div style="color:#94a3b8;">لا توجد عمليات محفوظة بعد.</div>`;
      dr.innerHTML=`<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;"><strong>Mission Vault (${items.length})</strong><div style="display:flex;gap:6px;"><button id="azVClear" style="padding:3px 7px;border-radius:5px;border:none;background:#7f1d1d;color:#fecaca;cursor:pointer;font-size:10px;">مسح</button><button id="azVClose" style="padding:3px 7px;border-radius:5px;border:none;background:#1e293b;color:#e2e8f0;cursor:pointer;font-size:10px;">إغلاق</button></div></div>${htmlItems}`;
      dr.style.display="block";
      document.getElementById("azVClose").onclick=()=>dr.style.display="none";
      document.getElementById("azVClear").onclick=()=>{window.azHistory=[];localStorage.removeItem("az_scan_history_v1");dr.style.display="none";if(typeof azLog==="function")azLog("تم مسح خزنة العمليات.");};
      dr.querySelectorAll(".azVRestore").forEach(btn=>{
        btn.onclick=()=>{
          const it=items[Number(btn.dataset.idx)];
          if(it){window.lastIpIntel=Object.assign({},window.lastIpIntel||{},{pinnedNote:it.summary});if(typeof window.azOpenReportModal==="function")window.azOpenReportModal();}
        };
      });
    };
    bar.insertBefore(vb,document.getElementById("azHudRepBtn"));
  }
  const p=document.getElementById("azToolsPanel");
  if(p&&!document.getElementById("azPlaybookBtn")){
    const pb=document.createElement("button");
    pb.id="azPlaybookBtn";pb.textContent="سيناريو الفحص الشامل (Playbook)";pb.className="scan-btn";
    pb.style.cssText="flex:none;margin-top:6px;border-color:#fbbf24;color:#fde68a;";
    pb.onclick=async()=>{
      const inp=p.querySelector("input");
      const val=(inp&&inp.value||"").trim()||(window.lastIpIntel&&window.lastIpIntel.ip)||"";
      if(typeof azLog==="function")azLog("بدء سيناريو الفحص الشامل...");
      if(val){
        try{
          const r=await fetch("/api/fp?target="+encodeURIComponent(val));
          const d=await r.json().catch(()=>null);
          if(typeof window.azPushHistory==="function")window.azPushHistory("PLAYBOOK","Target: "+val+" | FP: "+(d&&d.ok?"OK":"CHECKED"));
          if(typeof azLog==="function")azLog("PLAYBOOK مكتمل للهدف: "+val);
        }catch(e){if(typeof azLog==="function")azLog("تعذر إتمام خطوة البصمة في السيناريو.");}
      }
      if(typeof window.azOpenReportModal==="function")window.azOpenReportModal();
    };
    p.appendChild(pb);
  }
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  const p=document.getElementById("azToolsPanel");
  if(p&&!document.getElementById("azClientInspBox")){
    const box=document.createElement("div");
    box.id="azClientInspBox";
    box.style.cssText="margin-top:8px;padding:8px;border:1px solid rgba(56,189,248,.3);border-radius:8px;background:rgba(2,6,23,.75);font-size:11px;color:#cbd5e1;";
    const info="UA: "+navigator.userAgent+" | Lang: "+navigator.language+" | Screen: "+screen.width+"x"+screen.height;
    box.innerHTML=`<div style="color:#38bdf8;font-weight:bold;margin-bottom:4px;">Client & Headers Inspector</div><div style="word-break:break-all;color:#94a3b8;margin-bottom:6px;">${info}</div><button id="azInspBtn" style="padding:4px 9px;border-radius:6px;border:1px solid #38bdf8;background:#0f172a;color:#38bdf8;cursor:pointer;font-size:11px;">فحص ترويسات الهدف الحالي</button><pre id="azInspOut" style="margin-top:6px;max-height:110px;overflow:auto;color:#34d399;background:#030712;padding:6px;border-radius:6px;white-space:pre-wrap;">جاهز للفحص...</pre>`;
    p.appendChild(box);
    document.getElementById("azInspBtn").onclick=async()=>{
      const inp=p.querySelector("input");
      const target=(inp&&inp.value||"").trim()||(window.lastIpIntel&&window.lastIpIntel.ip)||"";
      const out=document.getElementById("azInspOut");
      if(!target){out.textContent="أدخل هدفاً أو نفّذ فحص IP أولاً.";return;}
      out.textContent="جارٍ فحص الترويسات لـ "+target+"...";
      try{
        const r=await fetch("/api/fp?target="+encodeURIComponent(target));
        const d=await r.json();
        out.textContent=JSON.stringify(d,null,2);
        if(typeof window.azPushHistory==="function")window.azPushHistory("HEADERS","Inspected: "+target);
      }catch(e){out.textContent="تعذر جلب الترويسات.";}
    };
  }
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  const p=document.getElementById("azToolsPanel");
  if(p&&!document.getElementById("azDevRadarBox")){
    const box=document.createElement("div");
    box.id="azDevRadarBox";
    box.style.cssText="margin-top:8px;padding:8px;border:1px solid rgba(251,191,36,.45);border-radius:8px;background:rgba(15,23,42,.85);font-size:11px;color:#f8fafc;";
    box.innerHTML=`<div style="color:#fbbf24;font-weight:bold;margin-bottom:5px;">رادار بصمة الهواتف والمحيط (Device Radar)</div>
    <div style="display:flex;gap:6px;flex-wrap:wrap;">
      <input id="azDevQuery" placeholder="اكتب نوع الهاتف أو الإصدار (مثل: Redmi, Samsung, Android 14)" style="flex:1;min-width:170px;padding:5px 8px;border-radius:6px;border:1px solid #334155;background:#020617;color:#f8fafc;font-size:11px;">
      <button id="azDevScanBtn" style="padding:5px 10px;border-radius:6px;border:1px solid #fbbf24;background:#451a03;color:#fde68a;cursor:pointer;font-size:11px;">بحث ومطابقة</button>
    </div>
    <div id="azDevRes" style="margin-top:6px;color:#cbd5e1;line-height:1.6;">اكتب نوع الهاتف واضغط بحث لمطابقته مع الأجهزة النشطة وبصمتها.</div>`;
    p.appendChild(box);
    document.getElementById("azDevScanBtn").onclick=async()=>{
      const q=document.getElementById("azDevQuery").value.trim();
      const resEl=document.getElementById("azDevRes");
      resEl.textContent="جارٍ مسح بصمات الأجهزة ومطابقة: "+(q||"الكل")+"...";
      try{
        const r=await fetch("/api/device_radar?q="+encodeURIComponent(q));
        const d=await r.json();
        if(!d.matches||!d.matches.length){
          resEl.innerHTML=`لم يُعثر على جهاز مطابق لـ <strong style="color:#fbbf24;">${q}</strong> في النطاق النشط حالياً (إجمالي المرصود: ${d.total_seen}).`;
        }else{
          resEl.innerHTML=d.matches.map(m=>`<div>• <strong style="color:#34d399;">${m.device}</strong> | ${m.os} | IP: <span style="color:#38bdf8;">${m.ip}</span></div>`).join("");
        }
        if(typeof window.azPushHistory==="function")window.azPushHistory("DEVICE_RADAR","Query: "+(q||"ALL")+" | Matches: "+(d.matches?d.matches.length:0));
        if(typeof azLog==="function")azLog("DEVICE RADAR ["+(q||"ALL")+"]: مطابقة "+(d.matches?d.matches.length:0)+" جهاز.");
      }catch(e){resEl.textContent="تعذر الاتصال برادار الأجهزة.";}
    };
  }
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  const p=document.getElementById("azToolsPanel");
  if(p&&!document.getElementById("azDeepHuntBox")){
    const box=document.createElement("div");
    box.id="azDeepHuntBox";
    box.style.cssText="margin-top:8px;padding:9px;border:1px solid #10b981;border-radius:8px;background:rgba(2,20,18,.9);font-size:11px;color:#ecfdf5;";
    box.innerHTML=`<div style="color:#34d399;font-weight:bold;margin-bottom:5px;">صائد الأجهزة النشط (254-Host Sweep + SSDP + Beacon)</div>
    <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:6px;">
      <button id="azHuntBtn" style="padding:5px 11px;border-radius:6px;border:1px solid #34d399;background:#064e3b;color:#a7f3d0;cursor:pointer;font-size:11px;">مسح شامل لـ 254 عنوان الآن</button>
      <button id="azCopyTrapBtn" style="padding:5px 11px;border-radius:6px;border:1px solid #38bdf8;background:#0c4a6e;color:#bae6fd;cursor:pointer;font-size:11px;">نسخ رابط الالتقاط (/trap)</button>
    </div>
    <div id="azHuntOut" style="color:#a7f3d0;line-height:1.6;">اضغط المسح الشامل لاكتشاف أي هاتف يرد عبر TCP/RST أو SSDP أو رابط الالتقاط.</div>`;
    p.appendChild(box);
    let lastTrap="";
    document.getElementById("azHuntBtn").onclick=async()=>{
      const out=document.getElementById("azHuntOut");
      out.textContent="جارٍ مسح 254 عنواناً بالتوازي + استماع SSDP (انتظر 3 ثوانٍ)...";
      try{
        const r=await fetch("/api/deep_lan_hunt");
        const d=await r.json();
        lastTrap=d.trap_url||"";
        if(!d.count){
          out.innerHTML=`هاتفك: <strong>${d.my_ip||"--"}</strong> | لم يرد أي جهاز على المنافذ النشطة (نقطة الوصول تفعّل عزل العملاء).<br>رابط الالتقاط المباشر: <span style="color:#38bdf8;">${lastTrap}</span>`;
        }else{
          out.innerHTML=`<strong>تم اصطياد ${d.count} جهاز في الشبكة:</strong><br>`+d.devices.map(x=>`• <span style="color:#38bdf8;">${x.ip}</span> — ${x.info} <span style="color:#fbbf24;">[${x.method}]</span>`).join("<br>");
        }
        if(typeof window.azPushHistory==="function")window.azPushHistory("DEEP_HUNT","Found: "+d.count+" devices on "+(d.my_ip||"LAN"));
        const det=(d.devices||[]).map(x=>x.ip+"["+x.method+"]").join(", ");if(typeof azLog==="function")azLog("DEEP HUNT: تم رصد "+d.count+" جهاز"+(det?" -> "+det:""));
      }catch(e){out.textContent="حدث خطأ أثناء المسح الشامل.";}
    };
    document.getElementById("azCopyTrapBtn").onclick=()=>{
      const u=lastTrap||("http://"+location.hostname+":5000/trap");
      if(navigator.clipboard)navigator.clipboard.writeText(u).catch(()=>{});
      if(typeof azLog==="function")azLog("تم نسخ رابط الالتقاط: "+u);
      alert("تم نسخ الرابط:\n"+u+"\nأي هاتف متصل بشبكتك يفتح هذا الرابط سيظهر عنوانه ونوعه فوراً في المسح!");
    };
  }
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  function azSub24Info(ip){
    if(!ip)return null;
    const p=ip.trim().split(".");
    if(p.length!==4||p.some(x=>isNaN(Number(x))||Number(x)<0||Number(x)>255))return null;
    const a=Number(p[0]),b=Number(p[1]);
    const isPriv=(a===10)||(a===192&&b===168)||(a===172&&b>=16&&b<=31);
    if(!isPriv)return {isPrivate:false,subnet24:null,sameAsLocal:false};
    const sub24=p[0]+"."+p[1]+"."+p[2]+".0/24";
    const localIp=(window.lastHotspotIp||"10.99.96.250").split(".");
    const localSub24=localIp.length===4?(localIp[0]+"."+localIp[1]+"."+localIp[2]+".0/24"):null;
    return {isPrivate:true,subnet24:sub24,sameAsLocal:Boolean(localSub24&&localSub24===sub24)};
  }
  const origPush=window.azPushHistory;
  window.azPushHistory=function(type,summary){
    const m=summary.match(/\b(?:\d{1,3}\.){3}\d{1,3}\b/);
    let extra="";
    if(m){
      const info=azSub24Info(m[0]);
      if(info&&info.isPrivate){
        extra=" | /24: "+info.subnet24+(info.sameAsLocal?" [SAME-LAN]":" [DIFF-SUBNET]");
      }
    }
    if(typeof origPush==="function")return origPush(type,summary+extra);
  };
  const box=document.getElementById("azClientInspBox");
  if(box&&!document.getElementById("azSub24Badge")){
    const bd=document.createElement("div");
    bd.id="azSub24Badge";
    bd.style.cssText="margin-top:5px;color:#fbbf24;font-weight:bold;";
    box.insertBefore(bd,box.children[1]||null);
    setInterval(()=>{
      const cur=(window.lastIpIntel&&window.lastIpIntel.ip)||"";
      const inf=azSub24Info(cur);
      if(!inf){bd.textContent="نطاق الهدف (/24): بانتظار هدف...";return;}
      if(!inf.isPrivate){bd.textContent="نطاق الهدف: عنوان عام (PUBLIC IP) — خارج نطاق /24 المحلي.";return;}
      bd.textContent="النطاق الفرعي: "+inf.subnet24+" | "+(inf.sameAsLocal?"ضمن نفس شبكتك الحالية (SAME-LAN)":"نطاق فرعي مختلف عن شبكتك الحالية (DIFF-SUBNET)");
    },1200);
  }
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  const bar=document.getElementById("azTelemetryBar");
  if(bar&&!document.getElementById("azExportJsonBtn")){
    const eb=document.createElement("button");
    eb.id="azExportJsonBtn";eb.textContent="تصدير JSON";
    eb.style.cssText="padding:4px 10px;border-radius:6px;border:1px solid #38bdf8;background:#082f49;color:#7dd3fc;cursor:pointer;font-size:11px;";
    eb.onclick=()=>{
      const payload={
        time:new Date().toISOString(),
        hotspotIp:window.lastHotspotIp||null,
        lastIp:window.lastIpIntel||null,
        geo:window.azScannedGeo||null,
        history:(window.azHistory||[]).slice(0,30)
      };
      const blob=new Blob([JSON.stringify(payload,null,2)],{type:"application/json"});
      const a=document.createElement("a");
      a.href=URL.createObjectURL(blob);
      a.download="assem-hud-report-"+Date.now()+".json";
      a.click();
      URL.revokeObjectURL(a.href);
      if(typeof azLog==="function")azLog("تم تصدير تقرير JSON الكامل.");
    };
    bar.insertBefore(eb,document.getElementById("azHudRepBtn"));
  }
  let knownCount=(getattrSeenInitial=>getattrSeenInitial)(0);
  setInterval(async()=>{
    try{
      const r=await fetch("/api/beacon_status");
      const d=await r.json();
      if(d&&d.ok&&typeof d.count==="number"){
        if(d.count>knownCount){
          const last=(d.devices&&d.devices[d.devices.length-1])||{};
          const msg="التقاط جهاز جديد: "+(last.ip||"IP")+" ("+(last.device||"Device")+" | "+(last.os||"OS")+")";
          if(typeof azLog==="function")azLog(msg);
          if(typeof window.azPushHistory==="function")window.azPushHistory("BEACON_ALERT",msg);
          const b=document.createElement("div");
          b.style.cssText="position:fixed;bottom:16px;left:16px;z-index:9999;background:#064e3b;border:1px solid #34d399;color:#ecfdf5;padding:10px 14px;border-radius:10px;font-size:12px;box-shadow:0 8px 24px rgba(0,0,0,.5);";
          b.textContent=msg;
          document.body.appendChild(b);
          setTimeout(()=>b.remove(),5000);
        }
        knownCount=d.count;
      }
    }catch(e){}
  },4000);
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  const box=document.getElementById("azDeepHuntBox");
  if(box&&!document.getElementById("azRadarRingWrap")){
    const wrap=document.createElement("div");
    wrap.id="azRadarRingWrap";
    wrap.style.cssText="margin-top:8px;padding-top:8px;border-top:1px solid rgba(52,211,153,.25);display:flex;gap:10px;align-items:center;flex-wrap:wrap;";
    wrap.innerHTML=`
      <canvas id="azRadarCanvas" width="110" height="110" style="border-radius:50%;background:#020b0a;border:1px solid #10b981;flex-shrink:0;"></canvas>
      <div id="azRadarNodeInfo" style="flex:1;min-width:160px;font-size:11px;color:#a7f3d0;line-height:1.5;">
        <div style="color:#34d399;font-weight:bold;">رادار النقاط البصري (Live Radar Ring)</div>
        <div>اضغط على نقطة مضيئة داخل الرادار أو نفّذ مسحاً لعرض تفاصيل العقد.</div>
      </div>`;
    box.appendChild(wrap);
    const cv=document.getElementById("azRadarCanvas");
    const ctx=cv.getContext("2d");
    const infoEl=document.getElementById("azRadarNodeInfo");
    let nodes=[];
    let angle=0;
    const origHunt=document.getElementById("azHuntBtn");
    const refreshNodes=async()=>{
      try{
        const r=await fetch("/api/beacon_status");
        const d=await r.json();
        const list=(d&&d.devices)||[];
        nodes=list.map((dev,i)=>{
          const a=(i*2.39996)%(Math.PI*2);
          const dist=14+((i*13)%26);
          return {...dev, x:55+Math.cos(a)*dist, y:55+Math.sin(a)*dist};
        });
      }catch(e){}
    };
    refreshNodes();
    setInterval(refreshNodes,4000);
    if(origHunt){
      origHunt.addEventListener("click",()=>setTimeout(refreshNodes,2600));
    }
    cv.onclick=(ev)=>{
      const rect=cv.getBoundingClientRect();
      const px=(ev.clientX-rect.left)*(110/rect.width);
      const py=(ev.clientY-rect.top)*(110/rect.height);
      const hit=nodes.find(n=>Math.hypot(n.x-px,n.y-py)<10);
      if(hit){
        infoEl.innerHTML=`<div style="color:#34d399;font-weight:bold;">عقدة مرصودة: ${hit.ip}</div>
        <div>الجهاز: <span style="color:#38bdf8;">${hit.device||"LAN-NODE"}</span> | ${hit.os||""}</div>
        <div style="color:#94a3b8;word-break:break-all;">${(hit.ua||"").slice(0,65)}</div>`;
      }
    };
    setInterval(()=>{
      ctx.clearRect(0,0,110,110);
      ctx.strokeStyle="rgba(16,185,129,.25)";
      ctx.lineWidth=1;
      [18,34,48].forEach(rad=>{ctx.beginPath();ctx.arc(55,55,rad,0,Math.PI*2);ctx.stroke();});
      ctx.beginPath();ctx.moveTo(55,5);ctx.lineTo(55,105);ctx.stroke();
      ctx.beginPath();ctx.moveTo(5,55);ctx.lineTo(105,55);ctx.stroke();
      const grad=ctx.createRadialGradient(55,55,2,55,55,50);
      grad.addColorStop(0,"rgba(52,211,153,.35)");
      grad.addColorStop(1,"rgba(52,211,153,0)");
      ctx.fillStyle=grad;
      ctx.beginPath();ctx.moveTo(55,55);ctx.arc(55,55,48,angle,angle+0.55);ctx.closePath();ctx.fill();
      nodes.forEach(n=>{
        ctx.fillStyle="#fbbf24";
        ctx.beginPath();ctx.arc(n.x,n.y,3.5,0,Math.PI*2);ctx.fill();
      });
      angle=(angle+0.07)%(Math.PI*2);
    },50);
  }
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  const bar=document.getElementById("azTelemetryBar");
  if(bar&&!document.getElementById("azSentinelWrap")){
    const wrap=document.createElement("span");
    wrap.id="azSentinelWrap";
    wrap.style.cssText="display:inline-flex;gap:5px;align-items:center;";
    wrap.innerHTML=`
      <button id="azSentinelBtn" style="padding:4px 9px;border-radius:6px;border:1px solid #a855f7;background:#2e1065;color:#e9d5ff;cursor:pointer;font-size:11px;">الحارس التلقائي: إيقاف</button>
      <select id="azThemeSel" style="padding:4px 7px;border-radius:6px;border:1px solid #fbbf24;background:#0f172a;color:#fde68a;font-size:11px;cursor:pointer;">
        <option value="emerald">ثيم: زمردي</option>
        <option value="blue">ثيم: نيون أزرق</option>
        <option value="gold">ثيم: ذهبي ملكي</option>
      </select>`;
    bar.appendChild(wrap);

    const themes={
      emerald:{bg:"#020617",accent:"#10b981",glow:"rgba(16,185,129,.18)"},
      blue:{bg:"#03071e",accent:"#38bdf8",glow:"rgba(56,189,248,.20)"},
      gold:{bg:"#0c0a09",accent:"#f59e0b",glow:"rgba(245,158,11,.20)"}
    };
    const applyTheme=(t)=>{
      const cfg=themes[t]||themes.emerald;
      document.body.style.backgroundColor=cfg.bg;
      document.body.style.boxShadow="inset 0 0 60px "+cfg.glow;
      localStorage.setItem("az_hud_theme",t);
    };
    const sel=document.getElementById("azThemeSel");
    const savedT=localStorage.getItem("az_hud_theme")||"emerald";
    sel.value=savedT;
    applyTheme(savedT);
    sel.onchange=()=>{
      applyTheme(sel.value);
      if(typeof azLog==="function")azLog("تم تبديل الثيم البصري إلى: "+sel.options[sel.selectedIndex].text);
    };

    let sentinelTimer=null;
    let lastKnownLocal=window.lastHotspotIp||null;
    const sBtn=document.getElementById("azSentinelBtn");
    sBtn.onclick=()=>{
      if(sentinelTimer){
        clearInterval(sentinelTimer);
        sentinelTimer=null;
        sBtn.textContent="الحارس التلقائي: إيقاف";
        sBtn.style.background="#2e1065";
        if(typeof azLog==="function")azLog("تم إيقاف الحارس التلقائي (Auto-Sentinel).");
      }else{
        sBtn.textContent="الحارس التلقائي: نشط ●";
        sBtn.style.background="#581c87";
        if(typeof azLog==="function")azLog("تم تفعيل الحارس التلقائي — مراقبة تغيّر الشبكة كل 15 ثانية.");
        sentinelTimer=setInterval(async()=>{
          try{
            const r=await fetch("/api/deep_lan_hunt");
            const d=await r.json();
            if(d&&d.my_ip&&lastKnownLocal&&d.my_ip!==lastKnownLocal){
              const alertMsg="تنبيه الحارس: تغيّر IP الشبكة من "+lastKnownLocal+" إلى "+d.my_ip;
              if(typeof azLog==="function")azLog(alertMsg);
              if(typeof window.azPushHistory==="function")window.azPushHistory("SENTINEL",alertMsg);
            }
            if(d&&d.my_ip)lastKnownLocal=d.my_ip;
          }catch(e){}
        },15000);
      }
    };
  }
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  const p=document.getElementById("azToolsPanel");
  if(p&&!document.getElementById("azOsintPivotBox")){
    const box=document.createElement("div");
    box.id="azOsintPivotBox";
    box.style.cssText="margin-top:8px;padding:9px;border:1px solid #f59e0b;border-radius:8px;background:rgba(24,16,4,.92);font-size:11px;color:#fef3c7;";
    box.innerHTML=`
      <div style="color:#fbbf24;font-weight:bold;margin-bottom:5px;">مُحلّل الاستعلامات الاستخباراتي (OSINT Pivot)</div>
      <div style="display:flex;gap:6px;flex-wrap:wrap;">
        <input id="azOsintInput" placeholder="أدخل رقم هاتف، اسم/معرف، نطاق، أو IP..." style="flex:1;min-width:175px;padding:5px 8px;border-radius:6px;border:1px solid #78350f;background:#090502;color:#fef3c7;font-size:11px;">
        <button id="azOsintAnalyzeBtn" style="padding:5px 10px;border-radius:6px;border:1px solid #fbbf24;background:#78350f;color:#fef3c7;cursor:pointer;font-size:11px;">تحليل الهدف</button>
      </div>
      <div id="azOsintOut" style="margin-top:6px;color:#fde68a;line-height:1.6;">أدخل قيمة واضغط تحليل الهدف لتفكيك بنيتها وتوليد مسارات الفحص.</div>`;
    p.appendChild(box);

    const ccMap={
      "967":"اليمن (+967)",
      "966":"السعودية (+966)",
      "971":"الإمارات (+971)",
      "965":"الكويت (+965)",
      "968":"عُمان (+968)",
      "974":"قطر (+974)",
      "973":"البحرين (+973)",
      "20":"مصر (+20)",
      "962":"الأردن (+962)",
      "961":"لبنان (+961)",
      "1":"أمريكا/كندا (+1)"
    };

    document.getElementById("azOsintAnalyzeBtn").onclick=()=>{
      const raw=(document.getElementById("azOsintInput").value||"").trim();
      const out=document.getElementById("azOsintOut");
      if(!raw){out.textContent="يرجى إدخال رقم هاتف أو اسم أو نطاق أو IP أولاً.";return;}

      const ipMatch=raw.match(/\b(?:\d{1,3}\.){3}\d{1,3}\b/);
      const urlMatch=raw.match(/https?:\/\/([^\/\s?#]+)/i);
      const digitsOnly=raw.replace(/[^\d]/g,"");
      let kind="HANDLE / NAME";
      let summary="";
      let pivotTarget=raw;

      if(ipMatch){
        kind="IP ADDRESS";
        pivotTarget=ipMatch[0];
        summary=`<div>• النوع: <strong>عنوان IP</strong> | القيمة: <span style="color:#38bdf8;">${pivotTarget}</span></div>
                 <div>• الفحص المقترح: استخدم PLAYBOOK أو HEADERS أو فحص النطاق الفرعي /24.</div>`;
      }else if(urlMatch || /^[a-z0-9-]+(\.[a-z0-9-]+)+$/i.test(raw)){
        kind="DOMAIN / URL";
        pivotTarget=urlMatch?urlMatch[1]:raw.replace(/^https?:\/\//i,"").split("/")[0];
        summary=`<div>• النوع: <strong>نطاق / رابط</strong> | المضيف المستخرج: <span style="color:#38bdf8;">${pivotTarget}</span></div>
                 <div>• الفحص المقترح: فحص الترويسات (HEADERS) أو تحويل الهدف إلى السيناريو الشامل.</div>`;
      }else if(digitsOnly.length>=7 && raw.replace(/[\s\-+()]/g,"")===digitsOnly){
        kind="PHONE NUMBER";
        let ccLabel="دولي / غير محدد";
        for(const code of Object.keys(ccMap).sort((a,b)=>b.length-a.length)){
          if(digitsOnly.startsWith(code)){ccLabel=ccMap[code];break;}
        }
        pivotTarget="+"+digitsOnly;
        summary=`<div>• النوع: <strong>رقم هاتف</strong> | الصيغة المنظّفة: <span style="color:#34d399;">${pivotTarget}</span></div>
                 <div>• مفتاح الدولة المحتمل: <strong>${ccLabel}</strong> | عدد الأرقام: ${digitsOnly.length}</div>
                 <div>• استعلام OSINT سريع: <span style="color:#cbd5e1;">"${pivotTarget}" OR "${digitsOnly}"</span></div>`;
      }else{
        kind="HANDLE / ENTITY";
        const cleanHandle=raw.replace(/^@/,"");
        pivotTarget="@"+cleanHandle;
        summary=`<div>• النوع: <strong>اسم / معرف</strong> | الصيغة الموحدة: <span style="color:#34d399;">${pivotTarget}</span></div>
                 <div>• مفاتيح الربط: <span style="color:#cbd5e1;">"${cleanHandle}" "${pivotTarget}"</span></div>`;
      }

      out.innerHTML=summary+`<div style="margin-top:6px;display:flex;gap:6px;flex-wrap:wrap;">
        <button id="azOsintSaveBtn" style="padding:3px 8px;border-radius:5px;border:1px solid #34d399;background:#064e3b;color:#a7f3d0;cursor:pointer;font-size:10px;">حفظ في السجل</button>
        <button id="azOsintSendPlayBtn" style="padding:3px 8px;border-radius:5px;border:1px solid #38bdf8;background:#082f49;color:#7dd3fc;cursor:pointer;font-size:10px;">إرسال إلى PLAYBOOK</button>
      </div>`;

      document.getElementById("azOsintSaveBtn").onclick=()=>{
        if(typeof window.azPushHistory==="function")window.azPushHistory("OSINT_PIVOT",kind+": "+pivotTarget);
        if(typeof azLog==="function")azLog("OSINT PIVOT ["+kind+"]: "+pivotTarget);
      };
      document.getElementById("azOsintSendPlayBtn").onclick=()=>{
        const tInp=document.querySelector("input[placeholder*=\"Target\"], input[placeholder*=\"IP\"], #targetInput, #ipInput");
        if(tInp){tInp.value=pivotTarget;tInp.dispatchEvent(new Event("input",{bubbles:true}));}
        if(typeof window.azPushHistory==="function")window.azPushHistory("PIVOT_SEND",pivotTarget);
        if(typeof azLog==="function")azLog("تم تجهيز الهدف للتحويل: "+pivotTarget);
      };
    };
  }
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  const p=document.getElementById("azToolsPanel");
  if(p&&!document.getElementById("azPortProfilerBox")){
    const box=document.createElement("div");
    box.id="azPortProfilerBox";
    box.style.cssText="margin-top:8px;padding:10px;border:1px solid #38bdf8;border-radius:8px;background:rgba(4,16,32,.93);font-size:11px;color:#e0f2fe;";
    box.innerHTML=`
      <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;margin-bottom:6px;">
        <span style="color:#38bdf8;font-weight:bold;">فاحص المنافذ والخدمات السريع (Quick Port Profiler)</span>
        <span style="color:#94a3b8;font-size:10px;">TCP Socket • حتى 12 منفذ</span>
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap;">
        <input id="azPortTarget" placeholder="الهدف (IP أو نطاق مثل 10.99.96.1)" style="flex:1.3;min-width:150px;padding:5px 8px;border-radius:6px;border:1px solid #0369a1;background:#020817;color:#f0f9ff;font-size:11px;">
        <input id="azPortList" value="80,443,8080,22,53" style="flex:1;min-width:115px;padding:5px 8px;border-radius:6px;border:1px solid #0369a1;background:#020817;color:#bae6fd;font-size:11px;">
        <button id="azPortScanBtn" style="padding:5px 11px;border-radius:6px;border:1px solid #38bdf8;background:#075985;color:#f0f9ff;cursor:pointer;font-size:11px;">فحص المنافذ</button>
      </div>
      <div id="azPortRes" style="margin-top:7px;color:#bae6fd;line-height:1.55;">أدخل هدفاً ثم اضغط فحص المنافذ لعرض الحالة والزمن.</div>`;
    p.appendChild(box);

    const tInp=document.getElementById("azPortTarget");
    if(!tInp.value && window.lastIpIntel && window.lastIpIntel.ip){
      tInp.value=window.lastIpIntel.ip;
    }

    document.getElementById("azPortScanBtn").onclick=async()=>{
      const target=(tInp.value||"").trim();
      const ports=(document.getElementById("azPortList").value||"80,443,8080,22,53").trim();
      const resBox=document.getElementById("azPortRes");
      if(!target){resBox.textContent="يرجى إدخال عنوان IP أو نطاق أولاً.";return;}
      resBox.textContent="جارٍ فحص المنافذ على "+target+"...";
      try{
        const r=await fetch("/api/quick_ports?target="+encodeURIComponent(target)+"&ports="+encodeURIComponent(ports));
        const d=await r.json();
        if(!d||!d.ok){resBox.textContent="تعذر إتمام الفحص: "+(d&&d.error||"خطأ غير معروف");return;}
        const openOnes=(d.results||[]).filter(x=>x.state==="OPEN");
        const rows=(d.results||[]).map(x=>{
          const col=x.state==="OPEN"?"#34d399":"#94a3b8";
          return `<div style="display:flex;justify-content:space-between;padding:2px 0;border-bottom:1px dashed rgba(148,163,184,.15);">
            <span><strong>${x.port}</strong> <span style="color:#7dd3fc;">(${x.service})</span></span>
            <span style="color:${col};font-weight:bold;">${x.state}</span>
            <span style="color:#cbd5e1;">${x.ms} ms</span>
          </div>`;
        }).join("");
        resBox.innerHTML=`<div style="margin-bottom:4px;color:#fde68a;">الهدف: <strong>${d.target}</strong> | المفتوحة: <strong>${openOnes.length}</strong> / ${(d.results||[]).length}</div>`+rows;
        const sum="Ports "+d.target+": OPEN ["+(openOnes.map(o=>o.port).join(",")||"none")+"]";
        if(typeof azLog==="function")azLog(sum);
        if(typeof window.azPushHistory==="function")window.azPushHistory("PORT_SCAN",sum);
      }catch(e){
        resBox.textContent="حدث خطأ أثناء الاتصال بالواجهة الخلفية.";
      }
    };
  }
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  const p=document.getElementById("azToolsPanel");
  if(p&&!document.getElementById("azSecAuditBox")){
    const box=document.createElement("div");
    box.id="azSecAuditBox";
    box.style.cssText="margin-top:8px;padding:10px;border:1px solid #10b981;border-radius:8px;background:rgba(4,22,18,.93);font-size:11px;color:#d1fae5;";
    box.innerHTML=`
      <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;margin-bottom:6px;">
        <span style="color:#34d399;font-weight:bold;">مُدقّق الترويسات الأمنية (Security Headers Auditor)</span>
        <span style="color:#6ee7b7;font-size:10px;">6 ضوابط أساسية</span>
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap;">
        <input id="azSecUrlInput" placeholder="أدخل رابط أو نطاق (مثال: https://example.com)" style="flex:1.5;min-width:170px;padding:5px 8px;border-radius:6px;border:1px solid #047857;background:#02110d;color:#ecfdf5;font-size:11px;">
        <button id="azSecScanBtn" style="padding:5px 11px;border-radius:6px;border:1px solid #10b981;background:#065f46;color:#ecfdf5;cursor:pointer;font-size:11px;">تدقيق الترويسات</button>
      </div>
      <div id="azSecRes" style="margin-top:7px;color:#a7f3d0;line-height:1.55;">أدخل رابطاً أو نطاقاً ثم اضغط تدقيق الترويسات لعرض التقييم.</div>`;
    p.appendChild(box);

    document.getElementById("azSecScanBtn").onclick=async()=>{
      const u=(document.getElementById("azSecUrlInput").value||"").trim();
      const out=document.getElementById("azSecRes");
      if(!u){out.textContent="يرجى إدخال رابط أو نطاق أولاً.";return;}
      out.textContent="جارٍ تدقيق الترويسات الأمنية للهدف...";
      try{
        const r=await fetch("/api/sec_headers?url="+encodeURIComponent(u));
        const d=await r.json();
        if(!d||!d.ok){
          out.innerHTML="<span style=\"color:#fca5a5;\">تعذر التدقيق: "+(d&&d.error||"فشل الاتصال")+"</span>";
          return;
        }
        const scoreCol=d.score>=70?"#34d399":(d.score>=40?"#fbbf24":"#f87171");
        const techStr=Object.keys(d.tech||{}).map(k=>k+": "+d.tech[k]).join(" | ")||"غير معلن";
        out.innerHTML=`
          <div>الهدف: <span style="color:#7dd3fc;">${d.url}</span> | HTTP: <strong>${d.status}</strong> | التقييم: <strong style="color:${scoreCol};">${d.score}%</strong></div>
          <div style="margin-top:3px;"><strong>المتوفرة:</strong> <span style="color:#34d399;">${(d.present||[]).join(", ")||"لا يوجد"}</span></div>
          <div><strong>الناقصة:</strong> <span style="color:#fbbf24;">${(d.missing||[]).join(", ")||"لا يوجد"}</span></div>
          <div style="color:#94a3b8;font-size:10px;margin-top:2px;">البنية/الترويسات: ${techStr}</div>`;
        const sum="SecAudit "+d.url+" ["+d.score+"%] | Missing: "+(d.missing.join(",")||"none");
        if(typeof azLog==="function")azLog(sum);
        if(typeof window.azPushHistory==="function")window.azPushHistory("SEC_AUDIT",sum);
      }catch(e){
        out.textContent="حدث خطأ أثناء جلب الترويسات.";
      }
    };
  }
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  const p=document.getElementById("azToolsPanel");
  if(p&&!document.getElementById("azSiteIntelBox")){
    const box=document.createElement("div");
    box.id="azSiteIntelBox";
    box.style.cssText="margin-top:8px;padding:10px;border:1px solid #a855f7;border-radius:8px;background:rgba(18,7,32,.93);font-size:11px;color:#f3e8ff;";
    box.innerHTML=`
      <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;margin-bottom:6px;">
        <span style="color:#d8b4fe;font-weight:bold;">استخبارات المواقع والنطاقات (Site & Domain Profiler)</span>
        <span style="color:#c084fc;font-size:10px;">تاريخ التأسيس • الوظيفة • البنية</span>
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap;">
        <input id="azSiteIntelInput" placeholder="أدخل رابط موقع (مثال: https://wikipedia.org)" style="flex:1.5;min-width:170px;padding:5px 8px;border-radius:6px;border:1px solid #7e22ce;background:#090312;color:#faf5ff;font-size:11px;">
        <button id="azSiteIntelBtn" style="padding:5px 11px;border-radius:6px;border:1px solid #a855f7;background:#6b21a8;color:#faf5ff;cursor:pointer;font-size:11px;">تحليل الموقع</button>
      </div>
      <div id="azSiteIntelOut" style="margin-top:7px;color:#e9d5ff;line-height:1.6;">أدخل رابط أي موقع لمعرفة عام إنشائه، وظيفته، وكيف يعمل تقنياً.</div>`;
    p.appendChild(box);

    document.getElementById("azSiteIntelBtn").onclick=async()=>{
      const u=(document.getElementById("azSiteIntelInput").value||"").trim();
      const out=document.getElementById("azSiteIntelOut");
      if(!u){out.textContent="يرجى إدخال رابط موقع أولاً.";return;}
      out.textContent="جارٍ استخراج تاريخ النطاق وبنية الموقع ووظيفته...";
      try{
        const r=await fetch("/api/site_intel?url="+encodeURIComponent(u));
        const d=await r.json();
        if(!d||!d.ok){out.textContent="تعذر تحليل الموقع.";return;}
        out.innerHTML=`
          <div><strong>النطاق:</strong> <span style="color:#38bdf8;">${d.host}</span> | <strong>IP:</strong> ${d.ip}</div>
          <div><strong>تاريخ الإنشاء:</strong> <span style="color:#34d399;">${d.created_date}</span> | <strong>المسجِّل:</strong> ${d.registrar}</div>
          <div><strong>وظيفة الموقع:</strong> <span style="color:#fbbf24;">${d.role}</span></div>
          <div><strong>العنوان:</strong> ${d.title}</div>
          <div style="color:#cbd5e1;"><strong>الوصف:</strong> ${d.desc}</div>
          <div><strong>كيف يعمل (البنية والتقنيات):</strong> الخادم <span style="color:#7dd3fc;">${d.server}</span> • التقنيات: <span style="color:#a7f3d0;">${(d.stack||[]).join("، ")}</span></div>`;
        const sum="SiteIntel "+d.host+" | Est: "+d.created_year+" | Role: "+d.role;
        if(typeof azLog==="function")azLog(sum);
        if(typeof window.azPushHistory==="function")window.azPushHistory("SITE_INTEL",sum);
      }catch(e){
        out.textContent="حدث خطأ أثناء الاتصال بخدمة التحليل.";
      }
    };
  }
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  const allEls=[...document.querySelectorAll("div,section,canvas,svg")];
  let hostEl=null;
  for(const el of allEls){
    const txt=(el.textContent||"");
    if((txt.includes("Mesh") || txt.includes("Nodes") || txt.includes("خريطة") || txt.includes("geo") || txt.includes("lat")) && el.offsetHeight>=90 && el.offsetHeight<=520 && el.offsetWidth>=180){
      if(txt.length<1600){ hostEl=el; break; }
    }
  }
  const targetParent=hostEl || document.getElementById("azToolsPanel") || document.body;
  if(targetParent && !document.getElementById("azWorldMeshBox")){
    const box=document.createElement("div");
    box.id="azWorldMeshBox";
    box.style.cssText="margin-top:8px;padding:10px;border:1px solid #06b6d4;border-radius:10px;background:rgba(3,15,28,.95);font-size:11px;color:#cffafe;";
    box.innerHTML=`
      <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;margin-bottom:7px;">
        <span style="color:#22d3ee;font-weight:bold;">خريطة العُقَد العالمية والقارات (Mesh World & Continent Map)</span>
        <div style="display:flex;gap:4px;flex-wrap:wrap;">
          <button id="azMapWorldBtn" style="padding:3px 8px;border-radius:5px;border:1px solid #22d3ee;background:#0e7490;color:#ecfeff;cursor:pointer;font-size:10px;">عالمي (World)</button>
          <button id="azMapContBtn" style="padding:3px 8px;border-radius:5px;border:1px solid #34d399;background:#065f46;color:#ecfdf5;cursor:pointer;font-size:10px;">القارة (Continent)</button>
          <button id="azMapLblBtn" style="padding:3px 8px;border-radius:5px;border:1px solid #fbbf24;background:#78350f;color:#fef3c7;cursor:pointer;font-size:10px;">الأسماء: تشغيل</button>
        </div>
      </div>
      <div id="azMapMeta" style="margin-bottom:6px;color:#a5f3fc;font-size:10px;">الوضع: عالمي • الأسماء مفعّلة</div>
      <div style="position:relative;width:100%;height:195px;border-radius:8px;overflow:hidden;border:1px solid rgba(34,211,238,.3);background:#020817;">
        <svg id="azMeshSvg" viewBox="0 0 800 400" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">
          <g id="azMapGrid" stroke="rgba(34,211,238,0.12)" stroke-width="1" fill="none"></g>
          <g id="azMapViewport" style="transition:transform .45s ease;">
            <!-- كتل قارية مبسطة واضحة -->
            <path d="M95,70 L235,65 L255,125 L195,185 L135,170 L85,115 Z" fill="rgba(16,185,129,0.16)" stroke="#34d399" stroke-width="1.5"/>
            <path d="M210,195 L285,205 L315,285 L255,365 L215,355 L205,255 Z" fill="rgba(56,189,248,0.16)" stroke="#38bdf8" stroke-width="1.5"/>
            <path d="M375,65 L475,60 L485,130 L385,135 Z" fill="rgba(168,85,247,0.18)" stroke="#c084fc" stroke-width="1.5"/>
            <path d="M375,145 L495,150 L525,245 L465,325 L395,305 L365,215 Z" fill="rgba(245,158,11,0.16)" stroke="#fbbf24" stroke-width="1.5"/>
            <path d="M495,65 L715,70 L735,185 L625,225 L515,190 Z" fill="rgba(34,211,238,0.16)" stroke="#22d3ee" stroke-width="1.5"/>
            <path d="M615,255 L725,260 L735,335 L635,345 Z" fill="rgba(52,211,153,0.16)" stroke="#10b981" stroke-width="1.5"/>

            <!-- أسماء القارات -->
            <g id="azContinentLabels" fill="#e2e8f0" font-size="14" font-weight="bold" text-anchor="middle">
              <text x="165" y="122">أمريكا الشمالية</text>
              <text x="255" y="275">أمريكا الجنوبية</text>
              <text x="430" y="102">أوروبا</text>
              <text x="440" y="225">أفريقيا</text>
              <text x="610" y="145">آسيا</text>
              <text x="675" y="305">أوقيانوسيا</text>
            </g>

            <!-- نقطة الهدف / العقدة النشطة -->
            <circle id="azNodePulse" cx="420" cy="100" r="18" fill="rgba(34,211,238,0.22)" stroke="#22d3ee" stroke-width="1.5"/>
            <circle id="azNodeDot" cx="420" cy="100" r="6" fill="#fbbf24" stroke="#ffffff" stroke-width="1.5"/>
            <g id="azNodeLabelGroup">
              <rect id="azNodeTagBg" x="432" y="80" width="175" height="32" rx="6" fill="rgba(2,6,23,0.9)" stroke="#22d3ee" stroke-width="1"/>
              <text id="azNodeTitle" x="440" y="94" fill="#fef08a" font-size="11" font-weight="bold">NODE</text>
              <text id="azNodeCoords" x="440" y="107" fill="#7dd3fc" font-size="9.5">lat, lon</text>
            </g>
          </g>
        </svg>
      </div>`;

    if(hostEl && hostEl.parentNode){
      hostEl.parentNode.insertBefore(box, hostEl.nextSibling);
    }else{
      targetParent.appendChild(box);
    }

    const grid=document.getElementById("azMapGrid");
    for(let x=80;x<800;x+=80){
      grid.innerHTML+=`<line x1="${x}" y1="0" x2="${x}" y2="400"/>`;
    }
    for(let y=50;y<400;y+=50){
      grid.innerHTML+=`<line x1="0" y1="${y}" x2="800" y2="${y}"/>`;
    }

    let mode="world";
    let showLabels=true;

    function detectContinent(lat,lon){
      if(lat>=35 && lat<=72 && lon>=-15 && lon<=45) return {name:"أوروبا",tx:"220px",ty:"185px",sc:2.1};
      if(lat>=-35 && lat<35 && lon>=-20 && lon<=52) return {name:"أفريقيا",tx:"210px",ty:"75px",sc:2.0};
      if(lat>5 && lat<=75 && lon>45 && lon<=170) return {name:"آسيا",tx:"-110px",ty:"165px",sc:1.95};
      if(lat>=12 && lat<=72 && lon>=-170 && lon<=-50) return {name:"أمريكا الشمالية",tx:"285px",ty:"185px",sc:2.0};
      if(lat>=-55 && lat<12 && lon>=-90 && lon<=-30) return {name:"أمريكا الجنوبية",tx:"215px",ty:"-35px",sc:2.0};
      return {name:"أوقيانوسيا",tx:"-165px",ty:"-45px",sc:2.1};
    }

    function getCurrentGeo(){
      const g=(window.lastIpIntel && window.lastIpIntel.geo) || window.lastGeo || {lat:52.37403,lon:4.88969,ip:"185.15.58.224"};
      const ip=(window.lastIpIntel && window.lastIpIntel.ip) || g.ip || "NODE";
      return {lat:Number(g.lat)||52.37403, lon:Number(g.lon)||4.88969, label: ip+(g.ip && g.ip!==ip ? " ("+g.ip+")" : "")};
    }

    function renderMap(){
      const info=getCurrentGeo();
      const x=((info.lon+180)/360)*800;
      const y=((90-info.lat)/180)*400;
      const pulse=document.getElementById("azNodePulse");
      const dot=document.getElementById("azNodeDot");
      const lblGrp=document.getElementById("azNodeLabelGroup");
      const bg=document.getElementById("azNodeTagBg");
      const t1=document.getElementById("azNodeTitle");
      const t2=document.getElementById("azNodeCoords");
      const contLbls=document.getElementById("azContinentLabels");
      const vp=document.getElementById("azMapViewport");
      const meta=document.getElementById("azMapMeta");

      pulse.setAttribute("cx",x.toFixed(1)); pulse.setAttribute("cy",y.toFixed(1));
      dot.setAttribute("cx",x.toFixed(1)); dot.setAttribute("cy",y.toFixed(1));
      const boxX=Math.min(Math.max(x+12, 12), 595);
      const boxY=Math.min(Math.max(y-22, 10), 350);
      bg.setAttribute("x",boxX); bg.setAttribute("y",boxY);
      t1.setAttribute("x",boxX+8); t1.setAttribute("y",boxY+14);
      t2.setAttribute("x",boxX+8); t2.setAttribute("y",boxY+27);
      t1.textContent=info.label;
      t2.textContent=info.lat.toFixed(4)+", "+info.lon.toFixed(4);

      lblGrp.style.display=showLabels?"":"none";
      contLbls.style.display=showLabels?"":"none";

      const cont=detectContinent(info.lat,info.lon);
      if(mode==="continent"){
        vp.style.transform=`scale(${cont.sc}) translate(${cont.tx},${cont.ty})`;
        vp.style.transformOrigin=`${x}px ${y}px`;
        meta.textContent=`الوضع: قارة (${cont.name}) • الأسماء: ${showLabels?"مفعّلة":"مخفية"}`;
      }else{
        vp.style.transform="scale(1) translate(0px,0px)";
        meta.textContent=`الوضع: عالمي (World) • القارة: ${cont.name} • الأسماء: ${showLabels?"مفعّلة":"مخفية"}`;
      }
    }

    document.getElementById("azMapWorldBtn").onclick=()=>{mode="world";renderMap();};
    document.getElementById("azMapContBtn").onclick=()=>{mode="continent";renderMap();};
    document.getElementById("azMapLblBtn").onclick=(e)=>{
      showLabels=!showLabels;
      e.target.textContent="الأسماء: "+(showLabels?"تشغيل":"إخفاء");
      renderMap();
    };
    renderMap();
    setInterval(renderMap, 2500);
  }
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  const box=document.getElementById("azWorldMeshBox");
  const svg=document.getElementById("azMeshSvg");
  const vp=document.getElementById("azMapViewport");
  const meta=document.getElementById("azMapMeta");
  const t1=document.getElementById("azNodeTitle");
  const t2=document.getElementById("azNodeCoords");
  const bg=document.getElementById("azNodeTagBg");
  const pulse=document.getElementById("azNodePulse");
  const dot=document.getElementById("azNodeDot");
  if(!box || !svg || !vp) return;

  if(!document.getElementById("azZoomInBtn")){
    const ctrlWrap=box.querySelector("div > div:last-child");
    if(ctrlWrap){
      ctrlWrap.insertAdjacentHTML("beforeend",`
        <button id="azZoomInBtn" style="padding:3px 7px;border-radius:5px;border:1px solid #38bdf8;background:#075985;color:#f0f9ff;cursor:pointer;font-size:10px;">+</button>
        <button id="azZoomOutBtn" style="padding:3px 7px;border-radius:5px;border:1px solid #38bdf8;background:#075985;color:#f0f9ff;cursor:pointer;font-size:10px;">-</button>
        <button id="azCenterPinBtn" style="padding:3px 7px;border-radius:5px;border:1px solid #f59e0b;background:#92400e;color:#fef3c7;cursor:pointer;font-size:10px;">تمركز</button>
      `);
    }
  }

  let scale=1, panX=0, panY=0, isDragging=false, startX=0, startY=0, lastPt={x:420,y:100,country:"غير محدد",label:"NODE",lat:0,lon:0};

  function detectCountry(lat,lon){
    const boxes=[
      {n:"اليمن",lat:[12.0,19.0],lon:[42.0,54.5]},
      {n:"السعودية",lat:[16.0,32.2],lon:[34.5,55.7]},
      {n:"الإمارات",lat:[22.6,26.1],lon:[51.5,56.4]},
      {n:"عُمان",lat:[16.5,26.4],lon:[52.0,59.8]},
      {n:"قطر",lat:[24.4,26.2],lon:[50.7,51.7]},
      {n:"مصر",lat:[22.0,31.7],lon:[24.7,36.9]},
      {n:"الأردن",lat:[29.1,33.4],lon:[34.9,39.3]},
      {n:"تركيا",lat:[35.8,42.2],lon:[26.0,44.8]},
      {n:"هولندا",lat:[50.7,53.6],lon:[3.3,7.2]},
      {n:"ألمانيا",lat:[47.2,55.1],lon:[5.8,15.1]},
      {n:"فرنسا",lat:[42.3,51.1],lon:[-5.2,8.3]},
      {n:"بريطانيا",lat:[49.9,58.7],lon:[-8.2,1.8]},
      {n:"الولايات المتحدة",lat:[24.5,49.4],lon:[-125.0,-66.9]},
      {n:"كندا",lat:[42.0,70.0],lon:[-140.0,-52.6]},
      {n:"البرازيل",lat:[-33.8,5.3],lon:[-74.0,-34.7]},
      {n:"الهند",lat:[8.0,35.5],lon:[68.1,97.4]},
      {n:"الصين",lat:[18.1,53.5],lon:[73.5,134.8]},
      {n:"أستراليا",lat:[-43.6,-10.6],lon:[113.0,153.6]}
    ];
    for(const b of boxes){
      if(lat>=b.lat[0] && lat<=b.lat[1] && lon>=b.lon[0] && lon<=b.lon[1]) return b.n;
    }
    if(lat>=35 && lat<=72 && lon>=-15 && lon<=45) return "أوروبا (إقليم عام)";
    if(lat>=-35 && lat<35 && lon>=-20 && lon<=52) return "أفريقيا (إقليم عام)";
    if(lat>5 && lat<=75 && lon>45 && lon<=170) return "آسيا (إقليم عام)";
    if(lat>=12 && lat<=72 && lon>=-170 && lon<=-50) return "أمريكا الشمالية (إقليم عام)";
    if(lat>=-55 && lat<12 && lon>=-90 && lon<=-30) return "أمريكا الجنوبية (إقليم عام)";
    return "منطقة دولية / محيط";
  }

  function applyTransform(){
    scale=Math.min(Math.max(scale,0.8),5.5);
    vp.style.transformOrigin="0px 0px";
    vp.style.transform=`translate(${panX}px, ${panY}px) scale(${scale})`;
    if(meta){
      const lblVis=(bg && bg.parentElement && bg.parentElement.style.display==="none")?"مخفية":"مفعّلة";
      meta.textContent=`الدولة: ${lastPt.country} • الزوم: ${Math.round(scale*100)}% • الأسماء: ${lblVis}`;
    }
  }

  function focusPin(){
    scale=Math.max(scale,2.2);
    panX=400 - lastPt.x*scale;
    panY=200 - lastPt.y*scale;
    applyTransform();
  }

  function refreshPinAndCountry(){
    const g=(window.lastIpIntel && window.lastIpIntel.geo) || window.lastGeo || {lat:52.37403,lon:4.88969,ip:"185.15.58.224"};
    const ip=(window.lastIpIntel && window.lastIpIntel.ip) || g.ip || "NODE";
    const lat=Number(g.lat)||52.37403;
    const lon=Number(g.lon)||4.88969;
    const x=((lon+180)/360)*800;
    const y=((90-lat)/180)*400;
    const country=detectCountry(lat,lon);
    const label=ip+" • "+country;
    lastPt={x,y,country,label,lat,lon};

    if(pulse){ pulse.setAttribute("cx",x.toFixed(1)); pulse.setAttribute("cy",y.toFixed(1)); }
    if(dot){ dot.setAttribute("cx",x.toFixed(1)); dot.setAttribute("cy",y.toFixed(1)); }
    const boxX=Math.min(Math.max(x+12, 12), 575);
    const boxY=Math.min(Math.max(y-24, 10), 345);
    if(bg){ bg.setAttribute("x",boxX); bg.setAttribute("y",boxY); bg.setAttribute("width",198); bg.setAttribute("height",34); }
    if(t1){ t1.setAttribute("x",boxX+8); t1.setAttribute("y",boxY+14); t1.textContent=label; }
    if(t2){ t2.setAttribute("x",boxX+8); t2.setAttribute("y",boxY+28); t2.textContent=`الدولة: ${country} (${lat.toFixed(4)}, ${lon.toFixed(4)})`; }
    applyTransform();
  }

  svg.addEventListener("pointerdown",(e)=>{
    isDragging=true;
    startX=e.clientX - panX;
    startY=e.clientY - panY;
    svg.setPointerCapture && svg.setPointerCapture(e.pointerId);
  });
  svg.addEventListener("pointermove",(e)=>{
    if(!isDragging) return;
    panX=e.clientX - startX;
    panY=e.clientY - startY;
    applyTransform();
  });
  svg.addEventListener("pointerup",()=>{ isDragging=false; });
  svg.addEventListener("pointercancel",()=>{ isDragging=false; });

  const zin=document.getElementById("azZoomInBtn");
  const zout=document.getElementById("azZoomOutBtn");
  const zcen=document.getElementById("azCenterPinBtn");
  if(zin) zin.onclick=()=>{ scale*=1.35; applyTransform(); };
  if(zout) zout.onclick=()=>{ scale/=1.35; applyTransform(); };
  if(zcen) zcen.onclick=()=>{ focusPin(); };

  const worldBtn=document.getElementById("azMapWorldBtn");
  const contBtn=document.getElementById("azMapContBtn");
  if(worldBtn) worldBtn.onclick=()=>{ scale=1; panX=0; panY=0; applyTransform(); };
  if(contBtn) contBtn.onclick=()=>{ focusPin(); };

  refreshPinAndCountry();
  setInterval(refreshPinAndCountry, 2500);
});
</script>


<script>
window.addEventListener("DOMContentLoaded",()=>{
  const vp=document.getElementById("azMapViewport");
  if(!vp || document.getElementById("azAsiaFixed")) return;
  const paths=vp.querySelectorAll("path");
  const texts=vp.querySelectorAll("#azContinentLabels text");
  if(paths.length>=6){
    // تعديل أفريقيا لتكون أكثر دقة وانفصالاً
    paths[3].setAttribute("d","M380,155 L475,155 L505,235 L462,320 L400,305 L375,220 Z");
    // توسيع آسيا لتشمل شبه الجزيرة العربية واليمن بوضوح
    paths[4].setAttribute("d","M475,70 L725,70 L740,195 L635,235 L545,225 L505,195 L475,155 Z");
  }
  if(texts.length>=6){
    texts[3].setAttribute("x","432"); texts[3].setAttribute("y","235");
    texts[4].setAttribute("x","605"); texts[4].setAttribute("y","150");
  }
  const marker=document.createElement("span");
  marker.id="azAsiaFixed";
  marker.style.display="none";
  document.body.appendChild(marker);
});
</script>




<script>
window.addEventListener("DOMContentLoaded", () => {
  // 1. إيجاد حاوية الكود المباشر (Live) أو إنشاء حاوية واضحة داخل اللوحة/الأدوات
  const candidates = [...document.querySelectorAll("pre, code, textarea, div, section")];
  let liveTarget = null;
  for (const el of candidates) {
    if (el.id === "" || el.id === "azHackerBoxWrap") continue;
    const cls = (el.className || "").toString().toLowerCase();
    const idn = (el.id || "").toLowerCase();
    const txt = (el.textContent || "");
    if (
      (cls.includes("live") || idn.includes("live") || cls.includes("log") || idn.includes("log") || cls.includes("stream") || idn.includes("stream") || txt.includes("LIVE")) &&
      el.offsetHeight >= 45 && el.offsetHeight <= 420 && el.offsetWidth >= 140 && txt.length < 2500
    ) {
      liveTarget = el;
      break;
    }
  }

  const anchorParent = (liveTarget && liveTarget.parentNode) || document.getElementById("azToolsPanel") || document.body;
});
</script>












<style>
  @keyframes azSoftPhotoShake {
    0%, 100% {
      transform: translate(0, 0) rotate(0deg);
    }
    20% {
      transform: translate(-1.5px, 1px) rotate(-0.4deg);
    }
    40% {
      transform: translate(1.5px, -1px) rotate(0.4deg);
    }
    60% {
      transform: translate(-1px, -1px) rotate(-0.25deg);
    }
    80% {
      transform: translate(1.5px, 0.5px) rotate(0.3deg);
    }
  }

  @keyframes azSoftNeonFlicker {
    0%, 92%, 100% {
      opacity: 0.96;
      text-shadow: 0 0 6px rgba(56, 189, 248, 0.35);
    }
    94% {
      opacity: 0.78;
      text-shadow: 0 0 3px rgba(56, 189, 248, 0.2);
    }
    97% {
      opacity: 1;
      text-shadow: 0 0 9px rgba(56, 189, 248, 0.45);
    }
  }

  .az-glitch-photo-square {
    position: relative;
    width: 108px;
    height: 108px;
    border: 1.5px solid rgba(56, 189, 248, 0.75);
    background: #060911;
    overflow: hidden;
    user-select: none;
    -webkit-user-select: none;
    touch-action: manipulation;
    animation: azSoftPhotoShake 1.35s ease-in-out infinite;
    box-shadow: 0 0 12px rgba(56, 189, 248, 0.25);
  }

  .az-glitch-photo-square img,
  .az-glitch-photo-square .az-glitch-empty-placeholder {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
    pointer-events: none;
  }

  .az-glitch-empty-placeholder {
    display: flex;
    align-items: center;
    justify-content: center;
    color: #7dd3fc;
    font-family: monospace;
    font-size: 13px;
    letter-spacing: 1px;
    background: #060911;
  }

  .az-two-words-under {
    margin-top: 5px;
    font-family: monospace;
    font-size: 11px;
    letter-spacing: 1.2px;
    color: #7dd3fc;
    text-align: center;
    animation: azSoftNeonFlicker 2.2s infinite;
  }

  .az-eng-dossier-wrap {
    position: relative;
    padding: 6px 8px;
    border-left: 2px solid rgba(56, 189, 248, 0.7);
    background: rgba(6, 11, 20, 0.72);
  }

  .az-eng-dossier {
    font-family: monospace;
    font-size: 11px;
    line-height: 1.48;
    color: #7dd3fc;
    white-space: pre-wrap;
    word-break: break-word;
    animation: azSoftNeonFlicker 2.4s infinite;
  }

  .az-type-cursor {
    display: inline-block;
    width: 6px;
    height: 11px;
    background: #7dd3fc;
    margin-left: 2px;
    vertical-align: middle;
    opacity: 0.8;
  }

  .az-transparent-copy-btn {
    margin-top: 6px;
    padding: 0;
    border: none;
    outline: none;
    background: transparent;
    color: rgba(125, 211, 252, 0.52);
    font-family: monospace;
    font-size: 10px;
    letter-spacing: 0.6px;
    cursor: pointer;
    display: inline-block;
  }

  .az-transparent-copy-btn:hover {
    color: rgba(125, 211, 252, 0.95);
  }
</style>

<script>
window.addEventListener("DOMContentLoaded", () => {
  const host = document.getElementById("azToolsPanel") || document.body;
  if (!host || document.getElementById("azTargetDossierModule")) return;

  const mod = document.createElement("div");
  mod.id = "azTargetDossierModule";
  mod.style.cssText = "margin:8px 0;padding:10px;border:1px solid rgba(56,189,248,0.28);background:#050811;";
  mod.innerHTML = `
    <div style="display:flex;align-items:flex-start;gap:12px;flex-wrap:wrap;">
      <div style="display:flex;flex-direction:column;align-items:center;">
        <div id="azPhotoBoxSquare" class="az-glitch-photo-square" title="Long press to delete photo">
          <div class="az-glitch-empty-placeholder">[IMG]</div>
        </div>
        <div id="azTwoWordsLabel" class="az-two-words-under">NO PHOTO</div>
      </div>

      <div style="flex:1;min-width:210px;">
        <div style="display:flex;align-items:center;justify-content:space-between;gap:6px;margin-bottom:6px;flex-wrap:wrap;">
          <input type="file" id="azPhotoInputFile" accept="image/*" style="display:none;">
          <button id="azSelectPhotoBtn" style="padding:4px 9px;border:1px solid rgba(56,189,248,0.75);background:#091322;color:#bae6fd;font-family:monospace;font-size:10.5px;cursor:pointer;">SELECT PHOTO</button>
          <input id="azPoseDescInput" type="text" value="Front-facing portrait, focused expression, soft neon frame" placeholder="Pose & features description..." style="flex:1;min-width:140px;padding:3px 6px;border:1px solid rgba(56,189,248,0.3);background:#070d18;color:#7dd3fc;font-family:monospace;font-size:10px;">
        </div>

        <div id="azDossierContainer" class="az-eng-dossier-wrap" style="display:none;">
          <div id="azDossierReadout" class="az-eng-dossier"></div><span id="azDossierCursor" class="az-type-cursor"></span>
        </div>

        <button id="azCopyDossierTransparent" class="az-transparent-copy-btn" style="display:none;">Copy Info</button>
      </div>
    </div>
  `;
  host.prepend(mod);

  const IMG_KEY = "az_dossier_photo_b64_v1";
  const DESC_KEY = "az_dossier_pose_desc_v1";

  const boxSquare = document.getElementById("azPhotoBoxSquare");
  const twoWords = document.getElementById("azTwoWordsLabel");
  const fileInput = document.getElementById("azPhotoInputFile");
  const selectBtn = document.getElementById("azSelectPhotoBtn");
  const descInput = document.getElementById("azPoseDescInput");
  const dossierWrap = document.getElementById("azDossierContainer");
  const readout = document.getElementById("azDossierReadout");
  const copyBtn = document.getElementById("azCopyDossierTransparent");

  let currentPhoto = null;
  let pressTimer = null;
  let typeTimer = null;
  let typedIndex = 0;

  try {
    currentPhoto = localStorage.getItem(IMG_KEY) || null;
    const savedDesc = localStorage.getItem(DESC_KEY);
    if (savedDesc) descInput.value = savedDesc;
  } catch (e) {}

  function buildEnglishInfoText() {
    const poseText = (descInput.value || "Portrait shot, direct gaze, clear facial features").trim();
    return [
      "IDENTITY: Assem Hassan Zaher Hassan Zaher",
      "DOB: February 8, 2006",
      "ROLE: Software & Application Developer | Fantasy Fiction Author",
      "NOTABLE WORK: Warith Al-Anqa (Trilogy - 3 Parts)",
      "FEATURES & POSE: " + poseText,
      "STATUS: ACTIVE_NODE // NEON_LINK"
    ].join("\n");
  }

  function stopTypewriter() {
    if (typeTimer) {
      clearInterval(typeTimer);
      typeTimer = null;
    }
  }

  function startSmoothTypewriter(resetProgress = true) {
    stopTypewriter();
    const fullText = buildEnglishInfoText();
    if (resetProgress) {
      typedIndex = 0;
      readout.textContent = "";
    } else if (typedIndex > fullText.length) {
      typedIndex = fullText.length;
    }

    typeTimer = setInterval(() => {
      if (!currentPhoto) {
        stopTypewriter();
        return;
      }
      if (typedIndex < fullText.length) {
        typedIndex += 1;
        readout.textContent = fullText.slice(0, typedIndex);
      } else {
        stopTypewriter();
      }
    }, 24);
  }

  function renderState(restartTyping = true) {
    if (currentPhoto) {
      boxSquare.innerHTML = `<img src="${currentPhoto}" alt="Subject">`;
      twoWords.style.display = "none";
      dossierWrap.style.display = "block";
      copyBtn.style.display = "inline-block";
      startSmoothTypewriter(restartTyping);
    } else {
      stopTypewriter();
      typedIndex = 0;
      readout.textContent = "";
      boxSquare.innerHTML = `<div class="az-glitch-empty-placeholder">[IMG]</div>`;
      twoWords.style.display = "block";
      twoWords.textContent = "NO PHOTO";
      dossierWrap.style.display = "none";
      copyBtn.style.display = "none";
    }
  }

  function removePhotoAction() {
    currentPhoto = null;
    try { localStorage.removeItem(IMG_KEY); } catch (e) {}
    renderState(true);
  }

  function startLongPress() {
    if (!currentPhoto) return;
    clearTimeout(pressTimer);
    pressTimer = setTimeout(() => {
      if (confirm("Delete photo?")) {
        removePhotoAction();
      }
    }, 650);
  }

  function cancelLongPress() {
    clearTimeout(pressTimer);
  }

  boxSquare.addEventListener("pointerdown", startLongPress);
  boxSquare.addEventListener("pointerup", cancelLongPress);
  boxSquare.addEventListener("pointerleave", cancelLongPress);
  boxSquare.addEventListener("pointercancel", cancelLongPress);
  boxSquare.addEventListener("contextmenu", (e) => {
    if (currentPhoto) {
      e.preventDefault();
      if (confirm("Delete photo?")) {
        removePhotoAction();
      }
    }
  });

  selectBtn.onclick = () => fileInput.click();

  descInput.addEventListener("input", () => {
    try { localStorage.setItem(DESC_KEY, descInput.value); } catch (e) {}
    if (currentPhoto) {
      const updated = buildEnglishInfoText();
      typedIndex = Math.min(typedIndex, updated.length);
      readout.textContent = updated.slice(0, typedIndex);
      startSmoothTypewriter(false);
    }
  });

  fileInput.onchange = (ev) => {
    const file = ev.target.files && ev.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      const img = new Image();
      img.onload = () => {
        const canvas = document.createElement("canvas");
        const sz = 240;
        canvas.width = sz;
        canvas.height = sz;
        const ctx = canvas.getContext("2d");
        const side = Math.min(img.width, img.height);
        ctx.drawImage(img, (img.width - side) / 2, (img.height - side) / 2, side, side, 0, 0, sz, sz);
        currentPhoto = canvas.toDataURL("image/jpeg", 0.85);
        try { localStorage.setItem(IMG_KEY, currentPhoto); } catch (e) {}
        renderState(true);
      };
      img.src = reader.result;
    };
    reader.readAsDataURL(file);
  };

  copyBtn.onclick = async () => {
    const txt = buildEnglishInfoText();
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(txt);
      } else {
        const ta = document.createElement("textarea");
        ta.value = txt;
        document.body.appendChild(ta);
        ta.select();
        document.execCommand("copy");
        document.body.removeChild(ta);
      }
      const prev = copyBtn.textContent;
      copyBtn.textContent = "Copied";
      setTimeout(() => { copyBtn.textContent = prev; }, 1200);
    } catch (e) {}
  };

  renderState(true);
});
</script>

</body>
</html>
"""

MANIFEST_JSON = r"""{
  "name": "ASSEM ZAHER HUD",
  "short_name": "AssemHUD",
  "start_url": "/",
  "display": "standalone",
  "background_color": "#05070c",
  "theme_color": "#05070c"
}"""

SW_JS = r"""
self.addEventListener("install", event => {
  self.skipWaiting();
  caches.keys().then(ks => Promise.all(ks.map(k => caches.delete(k))));
});
self.addEventListener("activate", event => {
  event.waitUntil(self.clients.claim());
});
self.addEventListener("fetch", event => {
  event.respondWith(
    fetch(event.request).catch(() => caches.match(event.request))
  );
});
"""

@app.route("/")
def index():
    return render_template_string(HTML_PAGE)

@app.route("/manifest.json")
def manifest():
    return Response(MANIFEST_JSON, mimetype="application/manifest+json")

@app.route("/sw.js")
def service_worker():
    return Response(SW_JS, mimetype="application/javascript")

@app.route("/api/stats")
def stats():
    return jsonify({
        "cpu": random.randint(55, 96),
        "ping": random.randint(6, 24),
        "time": datetime.datetime.now().strftime("%H:%M:%S")
    })


@app.route("/api/rtt")
def api_rtt():
    import time
    t0=time.perf_counter()
    return jsonify({"ok":True,"rtt_ms":round((time.perf_counter()-t0)*1000+1,2)})

@app.route("/api/dns")
def api_dns():
    from flask import request
    import socket
    host=(request.args.get("domain") or "").strip().replace("https://","").replace("http://","").split("/")[0]
    if not host: return jsonify({"ok":False,"error":"أدخل اسم نطاق"})
    ips=[]
    try:
        for info in socket.getaddrinfo(host,None):
            ip=info[4][0]
            if ip not in ips: ips.append(ip)
    except Exception as e:
        return jsonify({"ok":False,"error":str(e)})
    return jsonify({"ok":True,"domain":host,"ips":ips})



@app.route("/api/probe")
def api_probe():
    from flask import request
    import socket,time
    host=(request.args.get("host") or "").strip().replace("https://","").replace("http://","").split("/")[0]
    port=int(request.args.get("port") or 80)
    t0=time.perf_counter()
    try:
        with socket.create_connection((host,port),timeout=3):
            return jsonify({"ok":True,"host":host,"port":port,"status":"OPEN","ms":round((time.perf_counter()-t0)*1000,1)})
    except Exception as e:
        return jsonify({"ok":False,"host":host,"port":port,"status":"CLOSED/TIMEOUT","ms":round((time.perf_counter()-t0)*1000,1),"err":str(e)})

@app.route("/api/headers")
def api_headers():
    from flask import request
    import urllib.request
    url=(request.args.get("url") or "").strip()
    if not url.startswith(("http://","https://")): url="http://"+url
    try:
        req=urllib.request.Request(url,headers={"User-Agent":"AssemZaherHUD/1.0"})
        with urllib.request.urlopen(req,timeout=4) as r:
            h={k:r.headers.get(k) for k in ("Server","Content-Type","X-Frame-Options","Strict-Transport-Security") if r.headers.get(k)}
            return jsonify({"ok":True,"code":r.status,"headers":h})
    except Exception as e:
        return jsonify({"ok":False,"error":str(e)})



@app.route("/api/ports")
def api_ports():
    from flask import request
    import socket,time
    host=(request.args.get("host") or "").strip().replace("https://","").replace("http://","").split("/")[0]
    ports=[int(p) for p in (request.args.get("ports") or "21,22,53,80,443,8080").split(",") if p.strip().isdigit()][:12]
    res=[]
    for p in ports:
        t0=time.perf_counter()
        try:
            with socket.create_connection((host,p),timeout=1.5):
                res.append({"port":p,"open":True,"ms":round((time.perf_counter()-t0)*1000,1)})
        except Exception:
            res.append({"port":p,"open":False,"ms":round((time.perf_counter()-t0)*1000,1)})
    return jsonify({"ok":True,"host":host,"results":res})

@app.route("/api/ssl")
def api_ssl():
    from flask import request
    import socket,ssl
    host=(request.args.get("host") or "").strip().replace("https://","").replace("http://","").split("/")[0]
    if not host: return jsonify({"ok":False,"error":"حدد النطاق"})
    try:
        ctx=ssl.create_default_context()
        with socket.create_connection((host,443),timeout=3) as sock:
            with ctx.wrap_socket(sock,server_hostname=host) as ss:
                cert=ss.getpeercert()
                exp=cert.get("notAfter","-")
                iss=dict(x[0] for x in cert.get("issuer",[])).get("organizationName","-")
                return jsonify({"ok":True,"host":host,"proto":ss.version(),"issuer":iss,"expires":exp})
    except Exception as e:
        return jsonify({"ok":False,"error":str(e)})



@app.route("/api/lan")
def api_lan():
    import socket,subprocess
    local_ip=""
    try:
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sk:
            sk.connect(("8.8.8.8",80))
            local_ip=sk.getsockname()[0]
    except Exception:
        local_ip="127.0.0.1"
    neigh=[]
    for cmd in (["ip","neigh"],["arp","-n"]):
        try:
            out=subprocess.check_output(cmd,stderr=subprocess.DEVNULL,text=True,timeout=2)
            for ln in out.splitlines():
                if "." in ln: neigh.append(ln.strip())
            if neigh: break
        except Exception:
            pass
    return jsonify({"ok":True,"local_ip":local_ip,"count":len(neigh),"neighbors":neigh[:15]})


@app.route("/api/fp")
def api_fp():
    from flask import request
    import urllib.request,ssl
    raw=(request.args.get("target") or "").strip()
    if not raw: return jsonify({"ok":False,"error":"حدد رابط أو نطاق"})
    url=raw if raw.startswith("http") else "https://"+raw
    try:
        ctx=ssl._create_unverified_context()
        req=urllib.request.Request(url,headers={"User-Agent":"AssemRecon/2.0"})
        with urllib.request.urlopen(req,timeout=4,context=ctx) as resp:
            hdrs={k.lower():v for k,v in resp.headers.items()}
            sec=["strict-transport-security","content-security-policy","x-frame-options","x-content-type-options","referrer-policy"]
            missing=[h for h in sec if h not in hdrs]
            return jsonify({
                "ok":True,"url":url,"status":resp.status,
                "server":hdrs.get("server","-"),
                "powered_by":hdrs.get("x-powered-by","-"),
                "missing_sec":missing
            })
    except Exception as e:
        return jsonify({"ok":False,"error":str(e)})



def az_detect_local_ip():
    import socket, subprocess, re
    try:
        sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        sock.settimeout(1.5)
        sock.connect(("8.8.8.8",53))
        ip=sock.getsockname()[0]
        sock.close()
        if ip and not ip.startswith("127."): return ip
    except Exception: pass
    for cmd in [["hostname","-I"],["ip","route","get","1.1.1.1"]]:
        try:
            out=subprocess.check_output(cmd,stderr=subprocess.DEVNULL,text=True,timeout=2)
            m=re.search(r"\b(?:10|172\.(?:1[6-9]|2\d|3[01])|192\.168)\.\d{1,3}\.\d{1,3}\b",out)
            if m: return m.group(0)
        except Exception: pass
    return None



@app.route("/api/lan_hotspot")
def api_lan_hotspot():
    import socket, subprocess, re
    ip=None; gw=None
    try:
        sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        sock.settimeout(1.5)
        sock.connect(("8.8.8.8",53))
        ip=sock.getsockname()[0]
        sock.close()
    except Exception: pass
    if not ip or ip.startswith("127."):
        for cmd in [["ip","route","get","1.1.1.1"],["hostname","-I"]]:
            try:
                out=subprocess.check_output(cmd,stderr=subprocess.DEVNULL,text=True,timeout=2)
                m=re.search(r"\b(?:10|172\.(?:1[6-9]|2\d|3[01])|192\.168)\.\d{1,3}\.\d{1,3}\b",out)
                if m: ip=m.group(0); break
            except Exception: pass
    if ip and "." in ip:
        parts=ip.split(".")
        if len(parts)==4: gw=".".join(parts[:3]+["1"])
    return {"ok":bool(ip),"local_ip":ip,"gateway":gw}



@app.route("/api/peers")
def api_peers():
    import subprocess, re, socket
    peers=[]
    seen=set()
    for cmd in [["ip","neigh"],["cat","/proc/net/arp"]]:
        try:
            out=subprocess.check_output(cmd,stderr=subprocess.DEVNULL,text=True,timeout=2)
            for line in out.splitlines():
                m=re.search(r"\b(?:10|172\.(?:1[6-9]|2\d|3[01])|192\.168)\.\d{1,3}\.\d{1,3}\b",line)
                if m:
                    ip=m.group(0)
                    if ip not in seen:
                        seen.add(ip)
                        mac_m=re.search(r"([0-9a-fA-F]{2}(?::[0-9a-fA-F]{2}){5})",line)
                        peers.append({"ip":ip,"mac":mac_m.group(1).lower() if mac_m else "--","src":"arp/neigh"})
        except Exception: pass
    try:
        sock=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        sock.settimeout(1.0)
        sock.connect(("8.8.8.8",53))
        my_ip=sock.getsockname()[0]
        sock.close()
        parts=my_ip.split(".")
        if len(parts)==4:
            prefix=".".join(parts[:3])
            for host in ["1","2","10","50","100","254"]:
                cand=f"{prefix}.{host}"
                if cand in seen or cand==my_ip: continue
                for port in [80,443,5555,8080]:
                    s2=socket.socket(socket.AF_INET,socket.SOCK_STREAM)
                    s2.settimeout(0.18)
                    if s2.connect_ex((cand,port))==0:
                        seen.add(cand)
                        peers.append({"ip":cand,"mac":"--","src":f"tcp:{port}"})
                        s2.close()
                        break
                    s2.close()
    except Exception: pass
    return {"ok":True,"count":len(peers),"peers":peers}



@app.route("/api/device_radar")
def api_device_radar():
    from flask import request
    import subprocess, re
    q=(request.args.get("q") or "").strip().lower()
    ua=request.headers.get("User-Agent","")
    if not hasattr(app,"_az_seen_devices"): app._az_seen_devices=[]
    ip_addr=request.remote_addr or "127.0.0.1"
    dev_label="Unknown Device"
    for brand in ["redmi","xiaomi","samsung","galaxy","iphone","ipad","huawei","honor","oppo","realme","tecno","infinix","vivo","pixel","windows","linux"]:
        if brand in ua.lower(): dev_label=brand.upper(); break
    os_m=re.search(r"(Android\s*[\d.]+|iPhone OS\s*[\d_]+|Windows NT\s*[\d.]+|Linux)",ua,re.I)
    os_ver=os_m.group(1).replace("_",".") if os_m else "Unknown OS"
    entry={"ip":ip_addr,"device":dev_label,"os":os_ver,"ua":ua[:90]}
    if not any(x["ip"]==ip_addr and x["os"]==os_ver for x in app._az_seen_devices):
        app._az_seen_devices.append(entry)
    try:
        out=subprocess.check_output(["ip","neigh"],stderr=subprocess.DEVNULL,text=True,timeout=2)
        for line in out.splitlines():
            m=re.search(r"\b(?:10|172\.(?:1[6-9]|2\d|3[01])|192\.168)\.\d{1,3}\.\d{1,3}\b",line)
            if m and not any(x["ip"]==m.group(0) for x in app._az_seen_devices):
                mac=re.search(r"([0-9a-fA-F]{2}(?::[0-9a-fA-F]{2}){5})",line)
                app._az_seen_devices.append({"ip":m.group(0),"device":"LAN-NODE","os":"MAC:"+(mac.group(1) if mac else "N/A"),"ua":"ARP/Neighbor"})
    except Exception: pass
    matches=[d for d in app._az_seen_devices if not q or q in (d["device"]+" "+d["os"]+" "+d["ip"]+" "+d["ua"]).lower()]
    return {"ok":True,"query":q,"total_seen":len(app._az_seen_devices),"matches":matches}



@app.route("/trap")
def az_beacon_trap():
    from flask import request
    import re
    ua=request.headers.get("User-Agent","")
    ip=request.remote_addr or "unknown"
    if not hasattr(app,"_az_seen_devices"): app._az_seen_devices=[]
    dev="Mobile Device"
    for b in ["redmi","xiaomi","samsung","galaxy","iphone","ipad","huawei","honor","oppo","realme","tecno","infinix","vivo","pixel"]:
        if b in ua.lower(): dev=b.upper(); break
    os_m=re.search(r"(Android\s*[\d.]+|iPhone OS\s*[\d_]+|Windows NT\s*[\d.]+)",ua,re.I)
    os_v=os_m.group(1).replace("_",".") if os_m else "OS Detected"
    rec={"ip":ip,"device":dev,"os":os_v,"ua":ua[:100]}
    if not any(x["ip"]==ip for x in app._az_seen_devices):
        app._az_seen_devices.append(rec)
    return "<html dir=rtl><body style=background:#020617;color:#34d399;font-family:sans-serif;text-align:center;padding-top:20%><h2>تم التحقق من الاتصال بنجاح</h2><p>يمكنك إغلاق هذه الصفحة الآن.</p></body></html>"

@app.route("/api/deep_lan_hunt")
def api_deep_lan_hunt():
    import socket, subprocess, re
    from concurrent.futures import ThreadPoolExecutor
    found={}
    my_ip=None
    try:
        sk=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        sk.settimeout(1.0)
        sk.connect(("8.8.8.8",53))
        my_ip=sk.getsockname()[0]
        sk.close()
    except Exception: pass
    if hasattr(app,"_az_seen_devices"):
        for d in app._az_seen_devices:
            found[d["ip"]]={"ip":d["ip"],"info":d["device"]+" | "+d["os"],"method":"BEACON-TRAP"}
    if my_ip and len(my_ip.split("."))==4:
        prefix=".".join(my_ip.split(".")[:3])
        ports=[80,443,5555,8080,62078,53,8008,8443]
        def probe(host):
            ip=f"{prefix}.{host}"
            if ip==my_ip: return None
            for pt in ports:
                st=socket.socket(socket.AF_INET,socket.SOCK_STREAM)
                st.settimeout(0.14)
                rc=st.connect_ex((ip,pt))
                st.close()
                if rc==0 or rc==111:
                    return (ip,f"TCP:{pt} ({(lambda c: "OPEN" if c==0 else "ACTIVE-RST")(rc)})")
            return None
        with ThreadPoolExecutor(max_workers=64) as ex:
            for res in ex.map(probe,range(1,255)):
                if res and res[0] not in found:
                    found[res[0]]={"ip":res[0],"info":res[1],"method":"ACTIVE-SWEEP"}
    try:
        out=subprocess.check_output(["ip","neigh"],stderr=subprocess.DEVNULL,text=True,timeout=2)
        for line in out.splitlines():
            m=re.search(r"\b(?:10|172\.(?:1[6-9]|2\d|3[01])|192\.168)\.\d{1,3}\.\d{1,3}\b",line)
            if m and m.group(0)!=my_ip:
                ip=m.group(0)
                mac=re.search(r"([0-9a-fA-F]{2}(?::[0-9a-fA-F]{2}){5})",line)
                if ip not in found:
                    found[ip]={"ip":ip,"info":"MAC: "+(mac.group(1) if mac else "REACHABLE"),"method":"NEIGH-AFTER-SWEEP"}
    except Exception: pass
    try:
        us=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        us.settimeout(1.2)
        msg=b"M-SEARCH * HTTP/1.1\r\nHOST: 239.255.255.250:1900\r\nMAN: \"ssdp:discover\"\r\nMX: 1\r\nST: ssdp:all\r\n\r\n"
        us.sendto(msg,("239.255.255.250",1900))
        while True:
            _,addr=us.recvfrom(1024)
            if addr[0]!=my_ip and addr[0] not in found:
                found[addr[0]]={"ip":addr[0],"info":"SSDP/UPnP Broadcast","method":"MULTICAST-LISTEN"}
    except Exception: pass
    res_list=list(found.values())
    trap_url=f"http://{my_ip}:5000/trap" if my_ip else "http://127.0.0.1:5000/trap"
    return {"ok":True,"my_ip":my_ip,"trap_url":trap_url,"count":len(res_list),"devices":res_list}



@app.route("/api/beacon_status")
def api_beacon_status():
    seen=getattr(app,"_az_seen_devices",[])
    return {"ok":True,"count":len(seen),"devices":seen[-10:]}



import socket, time

@app.route("/api/quick_ports")
def api_quick_ports():
    from flask import request
    target=(request.args.get("target") or "").strip()
    ports_raw=(request.args.get("ports") or "80,443,8080,22,53").strip()
    if not target:
        return {"ok":False,"error":"Missing target"},400
    target=target.replace("https://","").replace("http://","").split("/")[0].split(":")[0]
    svc_map={21:"FTP",22:"SSH",23:"TELNET",25:"SMTP",53:"DNS",80:"HTTP",110:"POP3",143:"IMAP",443:"HTTPS",445:"SMB",3306:"MYSQL",3389:"RDP",8000:"HTTP-DEV",8080:"HTTP-PROXY",8443:"HTTPS-ALT"}
    ports=[]
    for p in ports_raw.split(","):
        p=p.strip()
        if p.isdigit():
            val=int(p)
            if 1<=val<=65535 and val not in ports:
                ports.append(val)
    ports=ports[:12]
    results=[]
    for port in ports:
        t0=time.perf_counter()
        state="CLOSED/TIMEOUT"
        sock=socket.socket(socket.AF_INET,socket.SOCK_STREAM)
        sock.settimeout(1.1)
        try:
            rc=sock.connect_ex((target,port))
            if rc==0:
                state="OPEN"
        except Exception as e:
            state="ERR:"+type(e).__name__
        finally:
            try: sock.close()
            except Exception: pass
        ms=round((time.perf_counter()-t0)*1000,1)
        results.append({"port":port,"service":svc_map.get(port,"CUSTOM"),"state":state,"ms":ms})
    return {"ok":True,"target":target,"results":results}



import urllib.request, urllib.error, ssl

@app.route("/api/sec_headers")
def api_sec_headers():
    from flask import request
    raw=(request.args.get("url") or "").strip()
    if not raw:
        return {"ok":False,"error":"Missing url"},400
    if not raw.startswith(("http://","https://")):
        raw="http://"+raw
    ctx=ssl.create_default_context()
    ctx.check_hostname=False
    ctx.verify_mode=ssl.CERT_NONE
    req=urllib.request.Request(raw,headers={"User-Agent":"AssemHUD-SecAudit/1.0"})
    try:
        with urllib.request.urlopen(req,timeout=4.0,context=ctx) as resp:
            hdrs={k.lower():v for k,v in resp.headers.items()}
            status=resp.status
            final_url=resp.geturl()
    except urllib.error.HTTPError as e:
        hdrs={k.lower():v for k,v in e.headers.items()} if e.headers else {}
        status=e.code
        final_url=raw
    except Exception as e:
        return {"ok":False,"error":type(e).__name__+": "+str(e)[:90]},200

    checks=[
        ("content-security-policy","CSP"),
        ("strict-transport-security","HSTS"),
        ("x-frame-options","X-Frame"),
        ("x-content-type-options","X-Content-Type"),
        ("referrer-policy","Referrer-Policy"),
        ("permissions-policy","Permissions-Policy")
    ]
    present=[]
    missing=[]
    for key,label in checks:
        if key in hdrs and hdrs[key].strip():
            present.append(label)
        else:
            missing.append(label)
    score=int(round((len(present)/len(checks))*100))
    tech_hints={k:hdrs[k] for k in ("server","x-powered-by","via") if k in hdrs}
    return {
        "ok":True,
        "url":final_url,
        "status":status,
        "score":score,
        "present":present,
        "missing":missing,
        "tech":tech_hints
    }



import urllib.request, urllib.error, ssl, json, re, socket
from datetime import datetime, timezone

@app.route("/api/site_intel")
def api_site_intel():
    from flask import request
    raw=(request.args.get("url") or "").strip()
    if not raw:
        return {"ok":False,"error":"Missing url"},400
    if not raw.startswith(("http://","https://")):
        raw="https://"+raw
    host=raw.replace("https://","").replace("http://","").split("/")[0].split(":")[0].lower()
    parts=host.split(".")
    apex=".".join(parts[-2:]) if len(parts)>=2 else host

    try:
        resolved_ip=socket.gethostbyname(host)
    except Exception:
        resolved_ip="غير متاح"

    created_str="غير متوفر"
    created_year="غير معروف"
    age_text=""
    registrar="غير متوفر"
    try:
        rdap_req=urllib.request.Request("https://rdap.org/domain/"+apex,headers={"User-Agent":"AssemHUD-Intel/1.0","Accept":"application/json"})
        with urllib.request.urlopen(rdap_req,timeout=4.5) as r:
            rdap=json.loads(r.read().decode("utf-8","ignore"))
            for ev in rdap.get("events",[]):
                if ev.get("eventAction")=="registration" and ev.get("eventDate"):
                    dt_raw=ev["eventDate"]
                    created_str=dt_raw[:10]
                    created_year=dt_raw[:4]
                    try:
                        y_num=int(created_year)
                        yrs=max(0,datetime.now(timezone.utc).year-y_num)
                        age_text=f" (عمره ~{yrs} سنة)"
                    except Exception:
                        pass
            for ent in rdap.get("entities",[]):
                if "registrar" in (ent.get("roles") or []):
                    vc=ent.get("vcardArray",[])
                    if len(vc)>1:
                        for item in vc[1]:
                            if item[0]=="fn":
                                registrar=str(item[3])
                                break
    except Exception:
        pass

    ctx=ssl.create_default_context()
    ctx.check_hostname=False
    ctx.verify_mode=ssl.CERT_NONE
    title="بدون عنوان"
    desc="لا يوجد وصف تعريفي"
    stack=[]
    server_hdr="غير معلن"
    status_code=0
    try:
        req=urllib.request.Request(raw,headers={"User-Agent":"Mozilla/5.0 AssemHUD-SiteIntel/1.0"})
        with urllib.request.urlopen(req,timeout=4.5,context=ctx) as resp:
            status_code=resp.status
            hdrs={k.lower():v for k,v in resp.headers.items()}
            server_hdr=hdrs.get("server","غير معلن")
            if "x-powered-by" in hdrs:
                stack.append(hdrs["x-powered-by"])
            if "cf-ray" in hdrs or "cloudflare" in server_hdr.lower():
                stack.append("Cloudflare CDN/WAF")
            html=resp.read(65536).decode("utf-8","ignore")
            m_t=re.search(r"<title[^>]*>(.*?)</title>",html,re.I|re.S)
            if m_t:
                title=re.sub(r"\s+"," ",m_t.group(1)).strip()[:110]
            m_d=re.search(r"<meta[^>]+name=[\x27\x22]description[\x27\x22][^>]+content=[\x27\x22](.*?)[\x27\x22]",html,re.I|re.S)
            if not m_d:
                m_d=re.search(r"<meta[^>]+content=[\x27\x22](.*?)[\x27\x22][^>]+name=[\x27\x22]description[\x27\x22]",html,re.I|re.S)
            if m_d:
                desc=re.sub(r"\s+"," ",m_d.group(1)).strip()[:180]
            low=html.lower()
            sigs=[
                ("wp-content","WordPress"),("_next/static","Next.js"),("__nuxt","Nuxt.js"),
                ("react","React"),("vue","Vue.js"),("shopify","Shopify"),
                ("laravel","Laravel"),("bootstrap","Bootstrap"),("tailwindcss","Tailwind CSS")
            ]
            for sig,name in sigs:
                if sig in low and name not in stack:
                    stack.append(name)
    except Exception as e:
        desc="تعذر جلب محتوى الصفحة: "+type(e).__name__

    role_guess="موقع ويب عام"
    combo=(title+" "+desc).lower()
    if any(w in combo for w in ("shop","store","cart","متجر","تسوق","منتجات","شراء")):
        role_guess="منصة تجارة إلكترونية / متجر"
    elif any(w in combo for w in ("news","أخبار","صحيفة","عاجل","مقالات")):
        role_guess="موقع إخباري / إعلامي"
    elif any(w in combo for w in ("login","dashboard","cloud","api","نظام","منصة","تطبيق")):
        role_guess="منصة رقمية / تطبيق ويب"
    elif any(w in combo for w in ("blog","مدونة","مقال")):
        role_guess="مدونة / محتوى معرفي"

    return {
        "ok":True,
        "host":host,
        "apex":apex,
        "ip":resolved_ip,
        "status":status_code,
        "created_year":created_year,
        "created_date":created_str+age_text,
        "registrar":registrar,
        "role":role_guess,
        "title":title,
        "desc":desc,
        "server":server_hdr,
        "stack":stack or ["HTML/CSS/JS قياسي"]
    }



def get_real_client_ip():
    from flask import request
    headers_order = [
        "CF-Connecting-IP",
        "True-Client-IP",
        "X-Real-IP",
        "X-Forwarded-For",
    ]
    for h in headers_order:
        val = (request.headers.get(h) or "").strip()
        if val:
            first_ip = val.split(",")[0].strip()
            if first_ip:
                return first_ip
    return (request.remote_addr or "").strip()



def az_record_external_visit(route_tag="/trap"):
    from flask import request
    from datetime import datetime
    ip = get_real_client_ip()
    ua = (request.headers.get("User-Agent") or "Unknown").strip()
    lang = (request.headers.get("Accept-Language") or "").split(",")[0].strip()
    ref = (request.headers.get("Referer") or "Direct").strip()
    ts = datetime.now().strftime("%I:%M:%S %p")
    summary = f"{route_tag} | IP: {ip} | UA: {ua[:85]}" + (f" | Lang: {lang}" if lang else "") + (f" | Ref: {ref[:50]}" if ref != "Direct" else "")
    entry = {"time": ts, "type": "TRAP_VISIT", "summary": summary}
    if "recentHistory" in globals() and isinstance(globals()["recentHistory"], list):
        globals()["recentHistory"].insert(0, entry)
        del globals()["recentHistory"][50:]
    return {"ip": ip, "ua": ua, "time": ts}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)

