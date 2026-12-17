import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Labirinto das Cobrinhas",
    page_icon="🐍",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    r"""
    <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 1rem;
            max-width: 720px;
        }
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    "<h2 style='text-align: center; margin-bottom: 0.2rem;'>🐍 Labirinto das Cobrinhas</h2>",
    unsafe_allow_html=True,
)
st.markdown(
    "<p style='text-align: center; color: #666; font-size: 0.9rem; margin-bottom: 0.8rem;'>"
    "👆 <b>Toque/Clique:</b> Iniciar &amp; Guiar &nbsp;|&nbsp; "
    "⬅️⬆️➡️⬇️ <b>Setas:</b> Skin &nbsp;|&nbsp; "
    "<b>A:</b> Cor &nbsp;|&nbsp; "
    "<b>B:</b> Acessório</p>",
    unsafe_allow_html=True,
)

game_html = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<style>
    * { box-sizing: border-box; user-select: none; -webkit-user-select: none; }
    body {
        margin: 0;
        padding: 0;
        display: flex;
        flex-direction: column;
        align-items: center;
        background: transparent;
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    }
    #hud {
        width: 100%;
        max-width: 600px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        background: #1e293b;
        color: #f8fafc;
        padding: 10px 16px;
        border-radius: 12px 12px 0 0;
        font-weight: 600;
        font-size: 14px;
    }
    .badge {
        background: #334155;
        padding: 4px 10px;
        border-radius: 8px;
        font-size: 13px;
    }
    #canvas-container {
        position: relative;
        width: 100%;
        max-width: 600px;
        aspect-ratio: 1 / 1;
        background: #0f172a;
        border-radius: 0 0 12px 12px;
        overflow: hidden;
        box-shadow: 0 10px 25px rgba(0,0,0,0.3);
        touch-action: none;
    }
    canvas {
        display: block;
        width: 100%;
        height: 100%;
        cursor: pointer;
    }
    #start-banner {
        position: absolute;
        inset: 0;
        background: rgba(15, 23, 42, 0.45);
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        color: #f8fafc;
        pointer-events: none;
        text-align: center;
        padding: 20px;
    }
    .pulse-pill {
        background: rgba(30, 41, 59, 0.92);
        border: 1px solid rgba(148, 163, 184, 0.35);
        padding: 12px 22px;
        border-radius: 999px;
        font-size: 17px;
        font-weight: 700;
        box-shadow: 0 8px 20px rgba(0,0,0,0.35);
    }
    #overlay {
        position: absolute;
        inset: 0;
        background: rgba(15, 23, 42, 0.85);
        display: none;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        color: white;
        text-align: center;
        padding: 20px;
    }
    #overlay h1 {
        margin: 0 0 10px 0;
        font-size: 36px;
        color: #ef4444;
    }
    #overlay p {
        margin: 0 0 24px 0;
        font-size: 20px;
        color: #e2e8f0;
    }
    #btn-restart {
        background: #22c55e;
        color: #052e16;
        border: none;
        padding: 12px 28px;
        font-size: 18px;
        font-weight: bold;
        border-radius: 10px;
        cursor: pointer;
        transition: transform 0.1s, background 0.2s;
    }
    #btn-restart:hover { background: #16a34a; transform: scale(1.05); }
    #btn-restart:active { transform: scale(0.95); }

    #mobile-controls {
        width: 100%;
        max-width: 600px;
        display: flex;
        justify-content: space-between;
        gap: 8px;
        margin-top: 10px;
    }
    .ctrl-btn {
        flex: 1;
        background: #1e293b;
        color: #f8fafc;
        border: 1px solid #334155;
        padding: 8px;
        border-radius: 8px;
        font-size: 13px;
        font-weight: 600;
        cursor: pointer;
    }
    .ctrl-btn:hover { background: #334155; }
</style>
</head>
<body>

<div id="hud">
    <div>🍎 Placar: <span id="score">0</span></div>
    <div class="badge" id="skin-label">Skin: Clássica</div>
    <div class="badge" id="acc-label">Acessório: Nenhum</div>
</div>

<div id="canvas-container">
    <canvas id="gameCanvas" width="600" height="600"></canvas>
    <div id="start-banner">
        <div class="pulse-pill">👆 Toque ou clique na tela para iniciar</div>
    </div>
    <div id="overlay">
        <h1>FIM DE JOGO</h1>
        <p>Placar final: <strong id="final-score">0</strong></p>
        <button id="btn-restart" onclick="resetGame()">Reiniciar Jogo</button>
    </div>
</div>

<div id="mobile-controls">
    <button class="ctrl-btn" onclick="cycleSkin(1)">Skin (Setas)</button>
    <button class="ctrl-btn" onclick="cycleColor()">Cor (A)</button>
    <button class="ctrl-btn" onclick="cycleAccessory()">Acessório (B)</button>
</div>

<script>
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');
const startBanner = document.getElementById('start-banner');
const overlay = document.getElementById('overlay');
const scoreEl = document.getElementById('score');
const finalScoreEl = document.getElementById('final-score');
const skinLabel = document.getElementById('skin-label');
const accLabel = document.getElementById('acc-label');

const skins = ['Clássica', 'Listrada', 'Quadrada', 'Brilhante'];
const colors = [
    { head: '#22c55e', body: '#16a34a', alt: '#4ade80' },
    { head: '#3b82f6', body: '#2563eb', alt: '#60a5fa' },
    { head: '#ec4899', body: '#db2777', alt: '#f472b6' },
    { head: '#f59e0b', body: '#d97706', alt: '#fbbf24' },
    { head: '#a855f7', body: '#9333ea', alt: '#c084fc' },
    { head: '#ef4444', body: '#dc2626', alt: '#f87171' }
];
const accessories = ['Nenhum', 'Laço 🎀', 'Boné 🧢', 'Roupinha 👕', 'Rostinho 😎'];
const fruitsList = ['🍎', '🍌', '🍓', '🍇', '🍉', '🍒', '🍍', '🥝'];

let skinIdx = 0;
let colorIdx = 0;
let accIdx = 0;

let started = false;
let score = 0;
let gameOver = false;
let speed = 2.0;
let segmentRadius = 11;
let targetLength = 14;
let spacing = 6;

let head = { x: 300, y: 300, angle: 0 };
let target = { x: 380, y: 300 };
let path = [];
let fruit = { x: 150, y: 150, emoji: '🍎', radius: 15 };

function initPath() {
    path = [];
    for (let i = 0; i < targetLength * spacing; i++) {
        path.push({ x: head.x - i * 0.5, y: head.y });
    }
}

function spawnFruit() {
    const margin = 40;
    fruit = {
        x: margin + Math.random() * (canvas.width - margin * 2),
        y: margin + Math.random() * (canvas.height - margin * 2),
        emoji: fruitsList[Math.floor(Math.random() * fruitsList.length)],
        radius: 15
    };
}

function startGameIfNeeded() {
    if (!started && !gameOver) {
        started = true;
        startBanner.style.display = 'none';
    }
}

function resetGame() {
    started = false;
    score = 0;
    gameOver = false;
    speed = 2.0;
    targetLength = 14;
    head = { x: 300, y: 300, angle: 0 };
    target = { x: 380, y: 300 };
    scoreEl.textContent = score;
    overlay.style.display = 'none';
    startBanner.style.display = 'flex';
    initPath();
    spawnFruit();
}

function updateLabels() {
    skinLabel.textContent = 'Skin: ' +
