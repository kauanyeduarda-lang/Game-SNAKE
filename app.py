import streamlit as st
import streamlit.components.v1 as components

# Configuração da página (layout amplo e título)
st.set_page_config(
    page_title="Labirinto das Cobrinhas",
    page_icon="🐍",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# Estilo CSS para limpar o visual do Streamlit
st.markdown(
    """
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
    "🖱️/📱 <b>Mouse ou Toque:</b> Guiar &nbsp;|&nbsp; "
    "⬅️⬆️➡️⬇️ <b>Setas:</b> Skin &nbsp;|&nbsp; "
    "<b>A:</b> Cor &nbsp;|&nbsp; "
    "<b>B:</b> Acessório</p>",
    unsafe_allow_html=True,
)

# Jogo completo em HTML5 Canvas + JS embutido no Streamlit
game_html = """
<!DOCTYPE html>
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
        cursor: crosshair;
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

    /* Controles rápidos para mobile (já que celular não tem teclado físico) */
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
    <div id="overlay">
        <h1>FIM DE JOGO</h1>
        <p>Placar final: <strong id="final-score">0</strong></p>
        <button id="btn-restart" onclick="resetGame()">Reiniciar Jogo</button>
    </div>
</div>

<!-- Botões auxiliares para facilitar no celular -->
<div id="mobile-controls">
    <button class="ctrl-btn" onclick="cycleSkin(1)">Skin (Setas)</button>
    <button class="ctrl-btn" onclick="cycleColor()">Cor (A)</button>
    <button class="ctrl-btn" onclick="cycleAccessory()">Acessório (B)</button>
</div>

<script>
const canvas = document.getElementById('gameCanvas');
const ctx = canvas.getContext('2d');
const overlay = document.getElementById('overlay');
const scoreEl = document.getElementById('score');
const finalScoreEl = document.getElementById('final-score');
const skinLabel = document.getElementById('skin-label');
const accLabel = document.getElementById('acc-label');

// Opções de customização
const skins = ['Clássica', 'Listrada', 'Quadrada', 'Brilhante'];
const colors = [
    { head: '#22c55e', body: '#16a34a', alt: '#4ade80' }, // Verde
    { head: '#3b82f6', body: '#2563eb', alt: '#60a5fa' }, // Azul
    { head: '#ec4899', body: '#db2777', alt: '#f472b6' }, // Rosa
    { head: '#f59e0b', body: '#d97706', alt: '#fbbf24' }, // Laranja
    { head: '#a855f7', body: '#9333ea', alt: '#c084fc' }, // Roxo
    { head: '#ef4444', body: '#dc2626', alt: '#f87171' }  // Vermelho
];
const accessories = ['Nenhum', 'Laço 🎀', 'Boné 🧢', 'Roupinha 👕', 'Rostinho 😎'];
const fruitsList = ['🍎', '🍌', '🍓', '🍇', '🍉', '🍒', '🍍', '🥝'];

// Estado do jogo
let skinIdx = 0;
let colorIdx = 0;
let accIdx = 0;

let score = 0;
let gameOver = false;
let speed = 2.0;          // Velocidade inicial pequena
let segmentRadius = 11;
let targetLength = 14;    // Tamanho inicial
let spacing = 6;          // Distância entre pontos da trilha

let head = { x: 300, y: 300, angle: 0 };
let target = { x: 380, y: 300 }; // Direção inicial para a direita
let path = [];
let fruit = { x: 150, y: 150, emoji: '🍎', radius: 14 };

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

function resetGame() {
    score = 0;
    gameOver = false;
    speed = 2.0;
    targetLength = 14;
    head = { x: 300, y: 300, angle: 0 };
    target = { x: 380, y: 300 };
    scoreEl.textContent = score;
    overlay.style.display = 'none';
    initPath();
    spawnFruit();
}

function updateLabels() {
    skinLabel.textContent = `Skin: ${skins[skinIdx]}`;
    accLabel.textContent = `Acessório: ${accessories[accIdx]}`;
}

function cycleSkin(dir) {
    skinIdx = (skinIdx + dir + skins.length) % skins.length;
    updateLabels();
}

function cycleColor() {
    colorIdx = (colorIdx + 1) % colors.length;
}

function cycleAccessory() {
    accIdx = (accIdx + 1) % accessories.length;
    updateLabels();
}

// --- Controles de Mouse e Touch (Mobile) ---
function updateTargetFromPointer(clientX, clientY) {
    const rect = canvas.getBoundingClientRect();
    const scaleX = canvas.width / rect.width;
    const scaleY = canvas.height / rect.height;
    target.x = (clientX - rect.left) * scaleX;
    target.y = (clientY - rect.top) * scaleY;
}

canvas.addEventListener('mousemove', (e) => {
    updateTargetFromPointer(e.clientX, e.clientY);
});

canvas.addEventListener('touchstart', (e) => {
    if (e.touches.length > 0) {
        updateTargetFromPointer(e.touches[0].clientX, e.touches[0].clientY);
    }
}, { passive: true });

canvas.addEventListener('touchmove', (e) => {
    if (e.touches.length > 0) {
        updateTargetFromPointer(e.touches[0].clientX, e.touches[0].clientY);
    }
}, { passive: true });

// --- Controles de Teclado ---
window.addEventListener('keydown', (e) => {
    if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(e.key)) {
        e.preventDefault();
        if (e.key === 'ArrowRight' || e.key === 'ArrowUp') cycleSkin(1);
        else cycleSkin(-1);
    } else if (e.key.toLowerCase() === 'a') {
        cycleColor();
    } else if (e.key.toLowerCase() === 'b') {
        cycleAccessory();
    }
});

// --- Loop de Atualização ---
function update() {
    if (gameOver) return;

    // Move em direção ao ponteiro do mouse/toque
    const dx = target.x - head.x;
    const dy = target.y - head.y;
    const dist = Math.hypot(dx, dy);

    if (dist > 4) {
        const desiredAngle = Math.atan2(dy, dx);
        // Suavização da curva
        let diff = desiredAngle - head.angle;
        while (diff > Math.PI) diff -= Math.PI * 2;
        while (diff < -Math.PI) diff += Math.PI * 2;
        head.angle += diff * 0.14;
    }

    head.x += Math.cos(head.angle) * speed;
    head.y += Math.sin(head.angle) * speed;

    // Tela aberta sem obstáculos: ao sair de um lado, reaparece do outro
    if (head.x < 0) head.x = canvas.width;
    if (head.x > canvas.width) head.x = 0;
    if (head.y < 0) head.y = canvas.height;
    if (head.y > canvas.height) head.y = 0;

    // Registra a nova posição na trilha
    path.unshift({ x: head.x, y: head.y });

    // Limita o tamanho da trilha
    const maxPathLen = Math.floor(targetLength * spacing);
    while (path.length > maxPathLen) {
        path.pop();
    }

    // Verifica se comeu a fruta
    if (Math.hypot(head.x - fruit.x, head.y - fruit.y) < segmentRadius + fruit.radius) {
        score += 1;
        targetLength += 4;
        speed += 0.18; // Aumenta a velocidade a cada fruta
        scoreEl.textContent = score;
        spawnFruit();
    }

    // Verifica colisão com o próprio corpo (ignora os primeiros segmentos próximos à cabeça)
    const skipSegments = 22;
    for (let i = skipSegments; i < path.length; i += 2) {
        const p = path[i];
        // Ignora saltos de borda (wrap-around)
        if (Math.abs(p.x - head.x) > 50 || Math.abs(p.y - head.y) > 50) continue;
        if (Math.hypot(head.x - p.x, head.y - p.y) < segmentRadius * 1.15) {
            triggerGameOver();
            break;
        }
    }
}

function triggerGameOver() {
    gameOver = true;
    finalScoreEl.textContent = score;
    overlay.style.display = 'flex';
}

// --- Renderização ---
function drawGrid() {
    ctx.strokeStyle = 'rgba(255,255,255,0.03)';
    ctx.lineWidth = 1;
    const step = 30;
    for (let x = 0; x < canvas.width; x += step) {
        ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, canvas.height); ctx.stroke();
    }
    for (let y = 0; y < canvas.height; y += step) {
        ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(canvas.width, y); ctx.stroke();
    }
}

function drawSnake() {
    const palette = colors[colorIdx];
    const skin = skins[skinIdx];
    const acc = accessories[accIdx];

    // Desenha o corpo da cauda até a cabeça
    for (let i = path.length - 1; i >= 0; i -= spacing) {
        const p = path[i];
        const isHead = (i === 0);
        const segIndex = Math.floor(i / spacing);

        ctx.save();
        ctx.translate(p.x, p.y);

        // Cor conforme skin
        if (isHead) {
            ctx.fillStyle = palette
