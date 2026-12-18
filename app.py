import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Flappy Cat",
    page_icon="🐱",
    layout="centered",
)

HTML_GAME = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>Flappy Cat</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }
    html, body {
      width: 100%; height: 100%; overflow: hidden;
      background: #0f172a; color: #f8fafc;
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      display: flex; align-items: center; justify-content: center;
    }
    .wrap {
      position: relative;
      width: 100%; max-width: 420px;
      aspect-ratio: 3 / 4;
      border-radius: 18px;
      overflow: hidden;
      box-shadow: 0 20px 50px rgba(0, 0, 0, 0.55);
      border: 2px solid rgba(255, 255, 255, 0.14);
      background: #38bdf8;
    }
    canvas {
      display: block;
      width: 100%;
      height: 100%;
      cursor: pointer;
      touch-action: manipulation;
    }
    .hud-center {
      position: absolute; top: 10px; left: 50%; transform: translateX(-50%);
      display: flex; flex-direction: column; align-items: center; gap: 3px;
      pointer-events: none; z-index: 6;
    }
    .score-pill {
      font-size: 2.1rem; line-height: 1; font-weight: 900; color: #fff;
      text-shadow: 0 3px 0 rgba(0,0,0,0.5), 0 0 14px rgba(0,0,0,0.3);
      transition: transform 0.14s ease, color 0.14s ease;
    }
    .score-pill.bump {
      transform: scale(1.26);
      color: #fef08a;
    }
    .level-pill {
      font-size: 0.72rem; font-weight: 800; color: #fef3c7;
      background: rgba(15, 23, 42, 0.62);
      border: 1px solid rgba(254, 240, 138, 0.4);
      border-radius: 999px; padding: 3px 10px;
      backdrop-filter: blur(4px);
      white-space: nowrap;
    }
    .btn-sound {
      position: absolute; top: 12px; right: 12px; z-index: 7;
      border: 0; border-radius: 10px; padding: 6px 9px;
      background: rgba(15, 23, 42, 0.58); color: #fff;
      font-size: 0.8rem; font-weight: 700; cursor: pointer;
      backdrop-filter: blur(4px);
    }
    .overlay {
      position: absolute; inset: 0; z-index: 10;
      display: flex; flex-direction: column; align-items: center; justify-content: center;
      background: rgba(15, 23, 42, 0.42);
      padding: 20px; text-align: center;
      backdrop-filter: blur(2px);
    }
    .overlay.hidden { display: none; }
    .card {
      background: rgba(255, 251, 235, 0.96);
      color: #1e293b;
      border: 3px solid #d97706;
      border-radius: 18px;
      padding: 20px 22px;
      width: 100%; max-width: 290px;
      box-shadow: 0 12px 30px rgba(0,0,0,0.3);
    }
    h1 { font-size: 1.65rem; margin-bottom: 6px; color: #0f172a; }
    .sub { font-size: 0.9rem; color: #475569; margin-bottom: 14px; }
    .stats {
      display: flex; justify-content: space-around;
      background: #fef3c7; border-radius: 12px; padding: 10px;
      margin: 10px 0 14px; font-weight: 700;
    }
    .stats span { display: block; font-size: 0.72rem; color: #78350f; text-transform: uppercase; }
    .stats strong { font-size: 1.35rem; color: #0f172a; }
    .btn-play {
      width: 100%; border: 0; border-radius: 12px; padding: 12px;
      background: linear-gradient(180deg, #22c55e, #15803d);
      color: #fff; font-size: 1.05rem; font-weight: 800;
      cursor: pointer; box-shadow: 0 4px 0 #14532d;
    }
    .btn-play:active { transform: translateY(2px); box-shadow: 0 2px 0 #14532d; }
  </style>
</head>
<body>
  <div class="wrap">
    <div class="hud-center">
      <div id="hud-score" class="score-pill">0</div>
      <div id="hud-level" class="level-pill">Nv. 1 • Manhã</div>
    </div>
    <button id="btn-sound" class="btn-sound">🔊 ON</button>

    <canvas id="game" width="360" height="480"></canvas>

    <div id="overlay-start" class="overlay">
      <div class="card">
        <h1>Flappy Cat</h1>
        <p class="sub">Cada cano vale <strong>+1 ponto</strong>. Ao avançar de fase, a dificuldade e o ambiente mudam!</p>
        <div class="stats">
          <div><span>Recorde</span><strong id="start-best">0</strong></div>
        </div>
        <button id="btn-start" class="btn-play">▶ Jogar</button>
      </div>
    </div>

    <div id="overlay-over" class="overlay hidden">
      <div class="card">
        <h1 id="over-title">Fim de Jogo</h1>
        <p id="over-medal" class="sub"></p>
        <div class="stats">
          <div><span>Pontos</span><strong id="over-score">0</strong></div>
          <div><span>Nível</span><strong id="over-level">1</strong></div>
          <div><span>Recorde</span><strong id="over-best">0</strong></div>
        </div>
        <button id="btn-restart" class="btn-play">↻ Jogar Novamente</button>
      </div>
    </div>
  </div>

  <script>
    const canvas = document.getElementById('game');
    const ctx = canvas.getContext('2d');
    const W = canvas.width;
    const H = canvas.height;
    const GROUND_H = 68;
    const BEST_KEY = 'flappy_cat_best_v1';

    let soundOn = true;
    let audioCtx = null;

    function beep(freq, dur = 0.08, type = 'sine', vol = 0.06) {
      if (!soundOn) return;
      if (!audioCtx && (window.AudioContext || window.webkitAudioContext)) {
        audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      }
      if (!audioCtx) return;
      if (audioCtx.state === 'suspended') audioCtx.resume().catch(() => {});
      const osc = audioCtx.createOscillator();
      const gain = audioCtx.createGain();
      osc.type = type;
      osc.frequency.value = freq;
      gain.gain.setValueAtTime(vol, audioCtx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + dur);
      osc.connect(gain);
      gain.connect(audioCtx.destination);
      osc.start();
      osc.stop(audioCtx.currentTime + dur);
    }

    const BIOMES = [
      { name: 'Manhã', skyTop: '#0ea5e9', skyBot: '#bae6fd', orb: 'rgba(254, 240, 138, 0.92)', stars: false, cloud: 'rgba(255,255,255,0.88)', ground: '#d6b47c', grass: '#22c55e', grassDark: '#16a34a', pipeA: '#16a34a', pipeB: '#4ade80', pipeC: '#14532d', stroke: '#052e16' },
      { name: 'Tarde', skyTop: '#2563eb', skyBot: '#fdba74', orb: 'rgba(253, 186, 116, 0.95)', stars: false, cloud: 'rgba(255,237,213,0.86)', ground: '#c29b61', grass: '#84cc16', grassDark: '#4d7c0f', pipeA: '#0d9488', pipeB: '#2dd4bf', pipeC: '#115e59', stroke: '#042f2e' },
      { name: 'Pôr do Sol', skyTop: '#6d28d9', skyBot: '#fb7185', orb: 'rgba(251, 146, 60, 0.95)', stars: false, cloud: 'rgba(254,205,211,0.75)', ground: '#9c6b4e', grass: '#ca8a04', grassDark: '#854d0e', pipeA: '#b45309', pipeB: '#f59e0b', pipeC: '#78350f', stroke: '#451a03' },
      { name: 'Noite', skyTop: '#0f172a', skyBot: '#1e3a8a', orb: 'rgba(226, 232, 240, 0.95)', stars: true, cloud: 'rgba(148,163,184,0.35)', ground: '#475569', grass: '#0f766e', grassDark: '#115e59', pipeA: '#334155', pipeB: '#64748b', pipeC: '#0f172a', stroke: '#020617' },
      { name: 'Galáxia', skyTop: '#1e1b4b', skyBot: '#581c87', orb: 'rgba(216, 180, 254, 0.95)', stars: true, cloud: 'rgba(192,132,252,0.28)', ground: '#3b0764', grass: '#a855f7', grassDark: '#7e22ce', pipeA: '#7e22ce', pipeB: '#c084fc', pipeC: '#3b0764', stroke: '#1e1b4b' }
    ];

    const state = {
      mode: 'start',
      score: 0,
