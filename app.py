"""
Jogo Labirinto das Cobrinhas (Single-File Streamlit + pygame-ce)
Inicia imediatamente ao abrir, pronto para deploy no GitHub / Streamlit.
"""

import base64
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


def montar_html_jogo(config_json: str) -> str:
    """Monta o HTML/CSS/JS do jogo sem conflito de aspas ou barras."""
    linhas = [
        "<!DOCTYPE html>",
        "<html lang='pt-BR'>",
        "<head>",
        "<meta charset='UTF-8' />",
        "<meta name='viewport' content='width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no' />",
        "<style>",
        "* { box-sizing: border-box; margin: 0; padding: 0; user-select: none; -webkit-user-select: none; }",
        "body { background: #0f172a; color: #f8fafc; font-family: system-ui, -apple-system, sans-serif; display: flex; flex-direction: column; align-items: center; padding: 8px; overflow: hidden; }",
        ".hud { width: 100%; max-width: 680px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; background: #1e293b; padding: 10px 14px; border-radius: 12px 12px 0 0; border: 1px solid #334155; border-bottom: none; font-size: 13px; }",
        ".hud-group { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }",
        ".badge { background: #0f172a; padding: 4px 10px; border-radius: 8px; border: 1px solid #334155; font-weight: 600; }",
        ".badge span { color: #38bdf8; }",
        ".canvas-wrapper { position: relative; width: 100%; max-width: 680px; aspect-ratio: 4 / 3; background: #020617; border: 2px solid #334155; border-radius: 0 0 12px 12px; overflow: hidden; touch-action: none; }",
        "canvas { width: 100%; height: 100%; display: block; cursor: crosshair; }",
        ".overlay { position: absolute; inset: 0; background: rgba(2, 6, 23, 0.82); display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; padding: 20px; }",
        ".hidden { display: none !important; }",
        ".overlay h1 { font-size: clamp(24px, 5vw, 36px); margin-bottom: 10px; color: #f43f5e; }",
        ".overlay p { color: #e2e8f0; margin-bottom: 18px; font-size: clamp(15px, 3.5vw, 20px); font-weight: 700; }",
        ".btn { background: #10b981; color: #022c22; border: none; padding: 12px 28px; font-size: 16px; font-weight: 800; border-radius: 10px; cursor: pointer; }",
        ".btn:hover { background: #34d399; }",
        ".mobile-controls { width: 100%; max-width: 680px; margin-top: 10px; display: flex; justify-content: center; gap: 8px; flex-wrap: wrap; }",
        ".ctrl-btn { background: #1e293b; color: #e2e8f0; border: 1px solid #475569; padding: 8px 12px; border-radius: 8px; font-size: 13px; font-weight: 600; cursor: pointer; }",
        ".ctrl-btn:active { background: #334155; }",
        "</style>",
        "</head>",
        "<body>",
        "<div class='hud'>",
        "  <div class='hud-group'>",
        "    <div class='badge'>Placar: <span id='scoreVal'>0</span></div>",
        "    <div class='badge'>Velocidade: <span id='speedVal'>1.0x</span></div>",
        "  </div>",
        "  <div class='hud-group'>",
        "    <div class='badge'>Skin (↑↓←→): <span id='skinVal'>Clássica</span></div>",
        "    <div class='badge'>Cor (A): <span id='colorVal'>Esmeralda</span></div>",
        "    <div class='badge'>Acessório (B): <span id='accVal'>Nenhum</span></div>",
        "  </div>",
        "</div>",
        "<div class='canvas-wrapper' id='wrapper'>",
        "  <canvas id='gameCanvas' width='800' height='600'></canvas>",
        "  <div id='gameOverOverlay' class='overlay hidden'>",
        "    <h1>Fim de Jogo!</h1>",
        "    <p id='finalScoreText'>Placar: 0</p>",
        "    <button class='btn' id='restartBtn'>Reiniciar</button>",
        "  </div>",
        "</div>",
        "<div class='mobile-controls'>",
        "  <button class='ctrl-btn' id='btnSkin'>🎨 Skin (Setas)</button>",
        "  <button class='ctrl-btn' id='btnColor'>🖌️ Cor (A)</button>",
        "  <button class='ctrl-btn' id='btnAcc'>🎀 Acessório (B)</button>",
        "</div>",
        "<script>",
        f"const CONFIG = {config_json};",
        "const canvas = document.getElementById('gameCanvas');",
        "const ctx = canvas.getContext('2d');",
        "const scoreEl = document.getElementById('scoreVal');",
        "const speedEl = document.getElementById('speedVal');",
        "const skinEl = document.getElementById('skinVal');",
        "const colorEl = document.getElementById('colorVal');",
        "const accEl = document.getElementById('accVal');",
        "const gameOverOverlay = document.getElementById('gameOverOverlay');",
        "const finalScoreText = document.getElementById('finalScoreText');",
        "const WIDTH = canvas.width;",
        "const HEIGHT = canvas.height;",
        "let skinIndex = 0, colorIndex = 0, accIndex = 0;",
        "let isGameOver = false, score = 0;",
        "const baseSpeed = 1.9;",
        "let speed = baseSpeed;",
        "let snake = [], targetLength = 18, angle = 0;",
        "let pointer = { x: WIDTH / 2 + 120, y: HEIGHT / 2 };",
        "let fruit = null;",
        "const segmentSpacing = 6, headRadius = 11;",
        "function updateHUD() {",
        "  scoreEl.textContent = score;",
        "  speedEl.textContent = (speed / baseSpeed).toFixed(1) + 'x';",
        "  skinEl.textContent = CONFIG.skins[skinIndex];",
        "  colorEl.textContent = CONFIG.paletas[colorIndex].nome;",
        "  accEl.textContent = CONFIG.acessorios[accIndex];",
        "}",
        "function spawnFruit() {",
        "  const margin = 42;",
        "  const fType = CONFIG.frutas[Math.floor(Math.random() * CONFIG.frutas.length)];",
        "  fruit = { x: margin + Math.random() * (WIDTH - margin * 2), y: margin + Math.random() * (HEIGHT - margin * 2), radius: 15, tipo: fType };",
        "}",
        "function resetAndStart() {",
        "  isGameOver = false; score = 0; speed = baseSpeed; targetLength = 18; angle = 0;",
        "  const startX = WIDTH / 2, startY = HEIGHT / 2;",
        "  pointer = { x: startX + 120, y: startY };",
        "  snake = [];",
        "  for (let i = 0; i < 55; i++) snake.push({ x: startX - i * 1.5, y: startY });",
        "  gameOverOverlay.classList.add('hidden');",
        "  spawnFruit();",
        "  updateHUD();",
        "}",
        "function endGame() {",
        "  isGameOver = true;",
        "  finalScoreText.textContent = 'Placar: ' + score + (score === 1 ? ' ponto' : ' pontos');",
        "  gameOverOverlay.classList.remove('hidden');",
        "}",
        "function nextSkin(dir) { skinIndex = (skinIndex + dir + CONFIG.skins.length) % CONFIG.skins.length; updateHUD(); }",
        "function nextColor() { colorIndex = (colorIndex + 1) % CONFIG.paletas.length; updateHUD(); }",
        "function nextAcc() { accIndex = (accIndex + 1) % CONFIG.acessorios.length; updateHUD(); }",
        "window.addEventListener('keydown', function(e) {",
        "  const key = e.key;",
        "  if (key === 'ArrowUp' || key === 'ArrowDown' || key === 'ArrowLeft' || key === 'ArrowRight') {",
        "    e.preventDefault();",
        "    if (key === 'ArrowRight' || key === 'ArrowUp') nextSkin(1); else nextSkin(-1);",
        "  } else if (key === 'a' || key === 'A') {",
        "    nextColor();",
        "  } else if (key === 'b' || key === 'B') {",
        "    nextAcc();",
        "  }",
        "});",
        "function updatePointer(clientX, clientY) {",
        "  const rect = canvas.getBoundingClientRect();",
        "  pointer.x = (clientX - rect.left) * (WIDTH / rect.width);",
        "  pointer.y = (clientY - rect.top) * (HEIGHT / rect.height);",
        "}",
        "canvas.addEventListener('mousemove', function(e) { updatePointer(e.clientX, e.clientY); });",
        "canvas.addEventListener('mousedown', function(e) { updatePointer(e.clientX, e.clientY); });",
        "canvas.addEventListener('touchstart', function(e) { e.preventDefault(); if (e.touches.length > 0) updatePointer(e.touches[0].clientX, e.touches[0].clientY); }, { passive: false });",
        "canvas.addEventListener('touchmove', function(e) { e.preventDefault(); if (e.touches.length > 0) updatePointer(e.touches[0].clientX, e.touches[0].clientY); }, { passive: false });",
        "document.getElementById('restartBtn').addEventListener('click', resetAndStart);",
        "document.getElementById('btnSkin').addEventListener('click', function() { nextSkin(1); });",
        "document.getElementById('btnColor').addEventListener('click', nextColor);",
        "document.getElementById('btnAcc').addEventListener('click', nextAcc);",
        "function update() {",
        "  if (isGameOver) return;",
        "  const head = snake[0];",
        "  const dx = pointer.x - head.x, dy = pointer.y - head.y;",
        "  const dist = Math.hypot(dx, dy);",
        "  if (dist > 4) {",
        "    const targetAngle = Math.atan2(dy, dx);",
        "    let diff = targetAngle - angle;",
        "    while (diff > Math.PI) diff -= Math.PI * 2;",
        "    while (diff < -Math.PI) diff += Math.PI * 2;",
        "    angle += diff * 0.16;",
        "  }",
        "  let nx = head.x + Math.cos(angle) * speed;",
        "  let ny = head.y + Math.sin(angle) * speed;",
        "  if (nx < 0) nx = WIDTH; else if (nx > WIDTH) nx = 0;",
        "  if (ny < 0) ny = HEIGHT; else if (ny > HEIGHT) ny = 0;",
        "  snake.unshift({ x: nx, y: ny });",
        "  const maxPoints = Math.floor(targetLength * (segmentSpacing / Math.max(speed, 1.4)));",
        "  while (snake.length > maxPoints) snake.pop();",
        "  if (fruit) {",
        "    const fDist = Math.hypot(nx - fruit.x, ny - fruit.y);",
        "    if (fDist < headRadius + fruit.radius + 4) {",
        "      score += 1;",
        "      targetLength += 4;",
        "      speed = Math.min(baseSpeed + score * 0.2, 7.5);",
        "      updateHUD();",
        "      spawnFruit();",
        "    }",
        "  }",
        "  const skipPoints = Math.max(20, Math.floor(40 / Math.max(speed, 1)));",
        "  for (let i = skipPoints; i < snake.length; i++) {",
        "    const seg = snake[i];",
        "    if (Math.hypot(nx - seg.x, ny - seg.y) < headRadius * 1.05) { endGame(); break; }",
        "  }",
        "}",
        "function drawBackground() {",
        "  ctx.fillStyle = '#020617';",
        "  ctx.fillRect(0, 0, WIDTH, HEIGHT);",
        "  ctx.strokeStyle = 'rgba(51, 65, 85, 0.22)';",
        "  ctx.lineWidth = 1;",
        "  const step = 40;",
        "  for (let x = 0; x <= WIDTH; x += step) { ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, HEIGHT); ctx.stroke(); }",
        "  for (let y = 0; y <= HEIGHT; y += step) { ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(WIDTH, y); ctx.stroke(); }",
        "}",
        "function drawAccessory(headX, headY, ang) {",
        "  const acc = CONFIG.acessorios[accIndex];",
        "  if (acc === 'Nenhum') return;",
        "  ctx.save(); ctx.translate(headX, headY); ctx.rotate(ang);",
        "  if (acc === 'Laço') {",
        "    ctx.fillStyle = '#f472b6';",
        "    ctx.beginPath(); ctx.ellipse(-6, -12, 7, 4, -0.4, 0, Math.PI * 2); ctx.ellipse(-6, 12, 7, 4, 0.4, 0, Math.PI * 2); ctx.fill();",
        "    ctx.fillStyle = '#fdf2f8'; ctx.beginPath(); ctx.arc(-6, 0, 3, 0, Math.PI * 2); ctx.fill();",
        "  } else if (acc === 'Boné') {",
        "    ctx.fillStyle = '#ef4444'; ctx.beginPath(); ctx.ellipse(9, 0, 9, 8, 0, -Math.PI / 2, Math.PI / 2); ctx.fill();",
        "    ctx.fillStyle = '#dc2626'; ctx.beginPath(); ctx.arc(-2, 0, 11, 0, Math.PI * 2); ctx.fill();",
        "    ctx.fillStyle = '#facc15'; ctx.beginPath(); ctx.arc(-2, 0, 2.5, 0, Math.PI * 2); ctx.fill();",
        "  } else if (acc === 'Rostinho') {",
        "    ctx.fillStyle = 'rgba(251, 113, 133, 0.8)';",
        "    ctx.beginPath(); ctx.arc(2, -7, 3.2, 0, Math.PI * 2); ctx.arc(2, 7, 3.2, 0, Math.PI * 2); ctx.fill();",
        "    ctx.strokeStyle = '#0f172a'; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(4, 0, 5.5, -0.9, 0.9); ctx.stroke();",
        "  }",
        "  ctx.restore();",
        "}",
        "function drawSnake() {",
        "  if (snake.length === 0) return;",
        "  const palette = CONFIG.paletas[colorIndex];",
        "  const skin = CONFIG.skins[skinIndex];",
        "  const acc = CONFIG.acessorios[accIndex];",
        "  for (let i = snake.length - 1; i >= 0; i--) {",
        "    const p = snake[i];",
        "    if (i > 0 && Math.hypot(p.x - snake[i - 1].x, p.y - snake[i - 1].y) > 40) continue;",
        "    let radius = headRadius * (1 - (i / snake.length) * 0.35);",
        "    let fill = palette.cor1;",
        "    if (skin === 'Listrada') fill = (Math.floor(i / 6) % 2 === 0) ? palette.cor1 : palette.cor2;",
        "    else if (skin === 'Escamas') fill = (i % 4 < 2) ? palette.cor1 : '#f8fafc';",
        "    else if (skin === 'Neon Glow') { fill = palette.cor1; ctx.shadowColor = palette.cor1; ctx.shadowBlur = 12; }",
        "    else ctx.shadowBlur = 0;",
        "    if (acc === 'Roupinha' && i >= 10 && i <= Math.min(snake.length - 6, 48)) {",
        "      fill = (Math.floor(i / 5) % 2 === 0) ? '#38bdf8' : '#facc15';",
        "      radius += 1.5;",
        "    }",
        "    ctx.fillStyle = fill;",
        "    ctx.beginPath(); ctx.arc(p.x, p.y, Math.max(radius, 5), 0, Math.PI * 2); ctx.fill();",
        "    if (skin === 'Escamas') { ctx.strokeStyle = palette.cor2; ctx.lineWidth = 1.5; ctx.stroke(); }",
        "  }",
        "  ctx.shadowBlur = 0;",
        "  const head = snake[0];",
        "  ctx.save(); ctx.translate(head.x, head.y); ctx.rotate(angle);",
        "  ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.arc(4, -5, 3.8, 0, Math.PI * 2); ctx.arc(4, 5, 3.8, 0, Math.PI * 2); ctx.fill();",
        "  ctx.fillStyle = '#0f172a'; ctx.beginPath(); ctx.arc(5.5, -5, 2, 0, Math.PI * 2); ctx.arc(5.5, 5, 2, 0, Math.PI * 2); ctx.fill();",
        "  ctx.strokeStyle = '#f43f5e'; ctx.lineWidth = 2;",
        "  ctx.beginPath(); ctx.moveTo(10, 0); ctx.lineTo(17, 0); ctx.lineTo(20, -3); ctx.moveTo(17, 0); ctx.lineTo(20, 3); ctx.stroke();",
        "  ctx.restore();",
        "  drawAccessory(head.x, head.y, angle);",
        "}",
        "function drawFruit() {",
        "  if (!fruit) return;",
        "  const pulse = Math.sin(Date.now() * 0.008) * 2;",
        "  ctx.save();",
        "  ctx.font = Math.round(26 + pulse) + 'px serif';",
        "  ctx.textAlign = 'center';",
        "  ctx.textBaseline = 'middle';",
        "  ctx.fillText(fruit.tipo.emoji, fruit.x, fruit.y);",
        "  ctx.restore();",
        "}",
        "function loop() {",
        "  update(); drawBackground(); drawFruit(); drawSnake();",
        "  requestAnimationFrame(loop);",
        "}",
        "resetAndStart();",
        "loop();",
        "</script>",
        "</body>",
        "</html>",
    ]
    return "\n".join(linhas)


CONFIG_JSON = json.dumps(gerar_config_jogo(), ensure_ascii=False)
HTML_B64 = base64.b64encode(montar_html_jogo(CONFIG_JSON).encode("utf-8")).decode("ascii")

components.html(
    f'<iframe src="data:text/html;base64,{HTML_B64}" style="width:100%;height:600px;border:none;border-radius:12px;" allow="autoplay"></iframe>',
    height=615,
    scrolling=False,
)
