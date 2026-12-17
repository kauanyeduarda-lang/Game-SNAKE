"""
Jogo Labirinto das Cobrinhas (Single-File Streamlit + pygame-ce)
Inicia imediatamente ao abrir, pronto para deploy no GitHub / Streamlit.
"""

import json
import os
import streamlit as st
import streamlit.components.v1 as components

# Configura pygame-ce em modo headless para ambientes sem janela gráfica nativa
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

try:
    import pygame

    PYGAME_AVAILABLE = True
    pygame.init()
except Exception:
    PYGAME_AVAILABLE = False

st.set_page_config(
    page_title="Labirinto das Cobrinhas",
    page_icon="🐍",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.0rem;
            padding-bottom: 1.0rem;
            max-width: 780px;
        }
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
        body { background-color: #0f172a; }
    </style>
    """,
    unsafe_allow_html=True,
)


def gerar_config_jogo() -> dict:
    """Usa pygame-ce no backend para gerar e validar cores RGB/Hex do jogo."""
    paletas_base = [
        {"nome": "Esmeralda", "rgb": (16, 185, 129), "sec_rgb": (5, 150, 105)},
        {"nome": "Cobalto", "rgb": (59, 130, 246), "sec_rgb": (29, 78, 216)},
        {"nome": "Ametista", "rgb": (168, 85, 247), "sec_rgb": (126, 34, 206)},
        {"nome": "Rubi", "rgb": (244, 63, 94), "sec_rgb": (190, 18, 60)},
        {"nome": "Ouro Solar", "rgb": (245, 158, 11), "sec_rgb": (217, 119, 6)},
        {"nome": "Turquesa", "rgb": (6, 182, 212), "sec_rgb": (14, 116, 144)},
    ]

    paletas = []
    for p in paletas_base:
        if PYGAME_AVAILABLE:
            c1 = pygame.Color(*p["rgb"])
            c2 = pygame.Color(*p["sec_rgb"])
            hex1 = f"#{c1.r:02x}{c1.g:02x}{c1.b:02x}"
            hex2 = f"#{c2.r:02x}{c2.g:02x}{c2.b:02x}"
        else:
            hex1 = "#{:02x}{:02x}{:02x}".format(*p["rgb"])
            hex2 = "#{:02x}{:02x}{:02x}".format(*p["sec_rgb"])
        paletas.append({"nome": p["nome"], "cor1": hex1, "cor2": hex2})

    return {
        "paletas": paletas,
        "skins": ["Clássica", "Listrada", "Escamas", "Neon Glow"],
        "acessorios": ["Nenhum", "Laço", "Roupinha", "Boné", "Rostinho"],
        "frutas": [
            {"nome": "Maçã", "emoji": "🍎"},
            {"nome": "Banana", "emoji": "🍌"},
            {"nome": "Morango", "emoji": "🍓"},
            {"nome": "Uva", "emoji": "🍇"},
            {"nome": "Laranja", "emoji": "🍊"},
            {"nome": "Melancia", "emoji": "🍉"},
            {"nome": "Cereja", "emoji": "🍒"},
            {"nome": "Abacaxi", "emoji": "🍍"},
        ],
    }


CONFIG_JSON = json.dumps(gerar_config_jogo(), ensure_ascii=False)

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; -webkit-user-select: none; }
  body {
    background: #0f172a;
    color: #f8fafc;
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 8px;
    overflow: hidden;
  }
  .hud {
    width: 100%;
    max-width: 680px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    background: #1e293b;
    padding: 10px 14px;
    border-radius: 12px 12px 0 0;
    border: 1px solid #334155;
    border-bottom: none;
    font-size: 13px;
  }
  .hud-group {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-wrap: wrap;
  }
  .badge {
    background: #0f172a;
    padding: 4px 10px;
    border-radius: 8px;
    border: 1px solid #334155;
    font-weight: 600;
  }
  .badge span { color: #38bdf8; }
  .canvas-wrapper {
    position: relative;
    width: 100%;
    max-width: 680px;
    aspect-ratio: 4 / 3;
    background: #020617;
    border: 2px solid #334155;
    border-radius: 0 0 12px 12px;
    overflow: hidden;
    touch-action: none;
  }
  canvas {
    width: 100%;
    height: 100%;
    display: block;
    cursor: crosshair;
  }
  .overlay {
    position: absolute;
    inset: 0;
    background: rgba(2, 6, 23, 0.82);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 20px;
    backdrop-filter: blur(3px);
  }
  .hidden { display: none !important; }
  .overlay h1 {
    font-size: clamp(24px, 5vw, 36px);
    margin-bottom: 10px;
    color: #f43f5e;
  }
  .overlay p {
    color: #e2e8f0;
    margin-bottom: 18px;
    font-size: clamp(15px, 3.5vw, 20px);
    font-weight: 700;
  }
  .btn {
    background: #10b981;
    color: #022c22;
    border: none;
    padding: 12px 28px;
    font-size: 16px;
    font-weight: 800;
    border-radius: 10px;
    cursor: pointer;
    box-shadow: 0 6px 20px rgba(16, 185, 129, 0.35);
    transition: transform 0.1s, background 0.15s;
  }
  .btn:hover { background: #34d399; }
  .btn:active { transform: scale(0.96); }
  .mobile-controls {
    width: 100%;
    max-width: 680px;
    margin-top: 10px;
    display: flex;
    justify-content: center;
    gap: 8px;
    flex-wrap: wrap;
  }
  .ctrl-btn {
    background: #1e293b;
    color: #e2e8f0;
    border: 1px solid #475569;
    padding: 8px 12px;
    border-radius: 8px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
  }
  .ctrl-btn:active { background: #334155; }
</style>
</head>
<body>

<div class="hud">
  <div class="hud-group">
    <div class="badge">Placar: <span id="scoreVal">0</span></div>
    <div class="badge">Velocidade: <span id="speedVal">1.0x</span></div>
  </div>
  <div class="hud-group">
    <div class="badge">Skin (↑↓←→): <span id="skinVal">Clássica</span></div>
    <div class="badge">Cor (A): <span id="colorVal">Esmeralda</span></div>
    <div class="badge">Acessório (B): <span id="accVal">Nenhum</span></div>
  </div>
</div>

<div class="canvas-wrapper" id="wrapper">
  <canvas id="gameCanvas" width="800" height="600"></canvas>

  <div id="gameOverOverlay" class="overlay hidden">
    <h1>Fim de Jogo!</h1>
    <p id="finalScoreText">Placar: 0</p>
    <button class="btn" id="restartBtn">Reiniciar</button>
  </div>
</div>

<div class="mobile-controls">
  <button class="ctrl-btn" id="btnSkin">🎨 Skin (Setas)</button>
  <button class="ctrl-btn" id="btnColor">🖌️ Cor (A)</button>
  <button class="ctrl-btn" id="btnAcc">🎀 Acessório (B)</button>
</div>

<script>
const CONFIG = __CONFIG_JSON__;

const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");

const scoreEl = document.getElementById("scoreVal");
const speedEl = document.getElementById("speedVal");
const skinEl = document.getElementById("skinVal");
const colorEl = document.getElementById("colorVal");
const accEl = document.getElementById("accVal");

const gameOverOverlay = document.getElementById("gameOverOverlay");
const finalScoreText = document.getElementById("finalScoreText");

const WIDTH = canvas.width;
const HEIGHT = canvas.height;

let skinIndex = 0;
let colorIndex = 0;
let accIndex = 0;

let isGameOver = false;
let score = 0;
const baseSpeed = 1.9;
let speed = baseSpeed;
let snake = [];
let targetLength = 18;
let angle = 0;
let pointer = { x: WIDTH / 2 + 120, y: HEIGHT / 2 };
let fruit = null;
const segmentSpacing = 6;
const headRadius = 11;

function updateHUD() {
  scoreEl.textContent = score;
  speedEl.textContent = (speed / baseSpeed).toFixed(1) + "x";
  skinEl.textContent = CONFIG.skins[skinIndex];
  colorEl.textContent = CONFIG.paletas[colorIndex].nome;
  accEl.textContent = CONFIG.acessorios[accIndex];
}

function spawnFruit() {
  const margin = 42;
  const fType = CONFIG.frutas[Math.floor(Math.random() * CONFIG.frutas.length)];
  fruit = {
    x: margin + Math.random() * (WIDTH - margin * 2),
    y: margin + Math.random() * (HEIGHT - margin * 2),
    radius: 15,
    tipo: fType
  };
}

function resetAndStart() {
  isGameOver = false;
  score = 0;
  speed = baseSpeed;
  targetLength = 18;
  angle = 0;
  const startX = WIDTH / 2;
  const startY = HEIGHT / 2;
  pointer = { x: startX + 120, y: startY };
  snake = [];
  for (let i = 0; i < 55; i++) {
    snake.push({ x: startX - i * 1.5, y: startY });
  }
  gameOverOverlay.classList.add("hidden");
  spawnFruit();
  updateHUD();
}

function endGame() {
  isGameOver = true;
  finalScoreText.textContent = "Placar: " + score + (score === 1 ?
