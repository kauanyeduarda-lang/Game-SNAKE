import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="Labirinto das Cobrinhas",
    page_icon="🐍",
    layout="centered",
)

# Inicializa histórico de partidas em memória com pandas
if "historico" not in st.session_state:
    st.session_state.historico = pd.DataFrame(
        columns=["Data/Hora", "Pontuação", "Comprimento Final", "Cor Escolhida"]
    )

st.title("🐍 Labirinto das Cobrinhas")
st.caption(
    "Controles: **Setas** movem | **A** troca a cor da cobrinha | **B** reinicia o jogo"
)

# Recebe pontuação final enviada pelo componente via query params (quando aplicável)
qp = st.query_params
if "final_score" in qp and "final_len" in qp and "final_color" in qp:
    try:
        score_val = int(qp["final_score"])
        len_val = int(qp["final_len"])
        color_val = str(qp["final_color"])
        chave_unica = f"{score_val}-{len_val}-{color_val}"
        if st.session_state.get("ultima_partida_key") != chave_unica and score_val >= 0:
            st.session_state.ultima_partida_key = chave_unica
            nova_linha = pd.DataFrame(
                [
                    {
                        "Data/Hora": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
                        "Pontuação": score_val,
                        "Comprimento Final": len_val,
                        "Cor Escolhida": color_val,
                    }
                ]
            )
            st.session_state.historico = pd.concat(
                [nova_linha, st.session_state.historico], ignore_index=True
            )
    except ValueError:
        pass

col_ctrl1, col_ctrl2 = st.columns([2, 1])
with col_ctrl1:
    tamanho_labirinto = st.select_slider(
        "Densidade do labirinto (grade)",
        options=[15, 19, 23],
        value=19,
        help="Valores ímpares mantêm paredes e corredores bem definidos.",
    )
with col_ctrl2:
    if st.button("Limpar placar", use_container_width=True):
        st.session_state.historico = st.session_state.historico.iloc[0:0]
        st.rerun()

game_html = f"""
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8" />
<style>
  * {{ box-sizing: border-box; font-family: system-ui, -apple-system, sans-serif; }}
  body {{
    margin: 0;
    padding: 12px;
    background: #0e1117;
    color: #f0f2f6;
    display: flex;
    flex-direction: column;
    align-items: center;
  }}
  .hud {{
    width: 100%;
    max-width: 540px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 10px;
    padding: 10px 16px;
    margin-bottom: 10px;
    gap: 10px;
    flex-wrap: wrap;
  }}
  .hud-item {{ font-size: 15px; font-weight: 600; }}
  .badge-cor {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 13px;
    padding: 3px 8px;
    border-radius: 999px;
    background: #21262d;
    border: 1px solid #30363d;
  }}
  .dot {{
    width: 12px;
    height: 12px;
    border-radius: 50%;
    display: inline-block;
  }}
  .board-wrap {{
    position: relative;
    width: 540px;
    height: 540px;
    max-width: 95vw;
    max-height: 95vw;
  }}
  canvas {{
    width: 100%;
    height: 100%;
    border-radius: 12px;
    border: 2px solid #30363d;
    background: #11161d;
    display: block;
  }}
  .overlay {{
    position: absolute;
    inset: 0;
    background: rgba(10, 14, 20, 0.86);
    border-radius: 12px;
    display: none;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
    padding: 20px;
    gap: 14px;
  }}
  .overlay.active {{ display: flex; }}
  .overlay h2 {{
    margin: 0;
    font-size: 28px;
    color: #ff6b6b;
  }}
  .overlay p {{
    margin: 0;
    font-size: 16px;
    color: #d0d7de;
  }}
  button.btn-restart {{
    background: #238636;
    color: #ffffff;
    border: none;
    border-radius: 8px;
    padding: 10px 22px;
    font-size: 15px;
    font-weight: 700;
    cursor: pointer;
    transition: background 0.15s ease;
  }}
  button.btn-restart:hover {{ background: #2ea043; }}
  .hints {{
    margin-top: 10px;
    font-size: 12px;
    color: #8b949e;
    text-align: center;
  }}
</style>
</head>
<body>
  <div class="hud">
    <div class="hud-item">Placar: <span id="score">0</span></div>
    <div class="hud-item">Fruta: <span id="fruitName">🍎 Maçã</span></div>
    <div class="badge-cor">
      <span class="dot" id="colorDot"></span>
      <span id="colorName">Verde Esmeralda</span>
    </div>
  </div>

  <div class="board-wrap">
    <canvas id="gameCanvas" width="540" height="540"></canvas>
    <div class="overlay" id="gameOverOverlay">
      <h2>Fim de Jogo</h2>
      <p id="finalSummary">A cobrinha colidiu com o próprio corpo!</p>
      <button class="btn-restart" id="restartBtn" onclick="resetGame()">Reiniciar (Tecla B)</button>
    </div>
  </div>

  <div class="hints">
    Clique no tabuleiro para focar • Setas: mover • Tecla <b>A</b>: trocar cor • Tecla <b>B</b>: reiniciar
  </div>

<script>
const GRID_SIZE = {tamanho_labirinto};
const canvas = document.getElementById("gameCanvas");
const ctx = canvas.getContext("2d");
const tileSize = canvas.width / GRID_SIZE;

const CORES_COBRINHA = [
  {{ nome: "Verde Esmeralda", cabeca: "#4ade80", corpo: "#22c55e" }},
  {{ nome: "Azul Céu",       cabeca: "#38bdf8", corpo: "#0284c7" }},
  {{ nome: "Amarelo Ouro",    cabeca: "#facc15", corpo: "#eab308" }},
  {{ nome: "Roxo Neon",       cabeca: "#c084fc", corpo: "#9333ea" }},
  {{ nome: "Laranja Vivo",    cabeca: "#fb923c", corpo: "#ea580c" }},
];

const FRUTAS = [
  {{ emoji: "🍎", nome: "Maçã",    cor: "#ef4444" }},
  {{ emoji: "🍌", nome: "Banana",  cor: "#eab308" }},
  {{ emoji: "🍓", nome: "Morango", cor: "#f43f5e" }},
  {{ emoji: "🍇", nome: "Uva",     cor: "#a855f7" }},
  {{ emoji: "🍊", nome: "Laranja", cor: "#f97316" }},
  {{ emoji: "🍉", nome: "Melancia",cor: "#10b981" }},
];

let maze = [];
let snake = [];
let dir = {{ x: 1, y: 0 }};
let nextDir = {{ x: 1, y: 0 }};
let fruit = null;
let score = 0;
let colorIndex = 0;
let gameOver = false;
let loopId = null;

// Gera labirinto com corredores abertos e loops para jogabilidade fluida
function generateMaze(size) {{
  const grid = Array.from({{ length: size }}, () => Array(size).fill(1));

  function carve(cx, cy) {{
    grid[cy][cx] = 0;
    const dirs = [
      [0, -2], [2, 0], [0, 2], [-2, 0]
    ].sort(() => Math.random() - 0.5);

    for (const [dx, dy] of dirs) {{
      const nx = cx + dx;
      const ny = cy + dy;
      if (nx > 0 && nx < size - 1 && ny > 0 && ny < size - 1 && grid[ny][nx] === 1) {{
        grid[cy + dy / 2][cx + dx / 2] = 0;
        carve(nx, ny);
      }}
    }}
  }}

  carve(1, 1);

  // Abre algumas paredes internas extras para evitar becos sem saída frustrantes
  for (let y = 1; y < size - 1; y++) {{
    for (let x = 1; x < size - 1; x++) {{
      if (grid[y][x] === 1 && Math.random() < 0.14) {{
        grid[y][x] = 0;
      }}
    }}
  }}

  // Garante bordas fechadas
  for (let i = 0; i < size; i++) {{
    grid[0][i] = 1;
    grid[size - 1][i] = 1;
    grid[i][0] = 1;
    grid[i][size - 1] = 1;
  }}

  return grid;
}}

function wrapCoord(val) {{
  return (val + GRID_SIZE) % GRID_SIZE;
}}

function spawnFruit() {{
  const livres = [];
  for (let y = 0; y < GRID_SIZE; y++) {{
    for (let x = 0; x < GRID_SIZE; x++) {{
      if (maze[y][x] === 0 && !snake.some(seg => seg.x === x && seg.y === y)) {{
        livres.push({{ x, y }});
      }}
    }}
  }}
  if (livres.length === 0) return null;
  const pos = livres[Math.floor(Math.random() * livres.length)];
  const tipo = FRUTAS[Math.floor(Math.random() * FRUTAS.length)];
  return {{ x: pos.x, y: pos.y, ...tipo }};
}}

function updateHud() {{
  document.getElementById("score").textContent = score;
  if (fruit) {{
    document.getElementById("fruitName").textContent = `${{fruit.emoji}} ${{fruit.nome}}`;
  }}
  const corAtual = CORES_COBRINHA[colorIndex];
  document.getElementById("colorName").textContent = corAtual.nome;
  document.getElementById("colorDot").style.background = corAtual.cabeca;
}}

function cycleColor() {{
  colorIndex = (colorIndex + 1) % CORES_COBRINHA.length;
  updateHud();
}}

function resetGame() {{
  clearInterval(loopId);
  gameOver = false;
  score = 0;
  maze = generateMaze(GRID_SIZE);

  // Garante posição inicial livre
  let startX = 1, startY = 1;
  maze[startY][startX] = 0;
  maze[startY][startX + 1] = 0;
  maze[startY][startX + 2] = 0;

  snake = [
    {{ x: startX + 2, y: startY }},
    {{ x: startX + 1, y: startY }},
    {{ x: startX,     y: startY }},
  ];
  dir = {{ x: 1, y: 0 }};
  nextDir = {{ x: 1, y: 0 }};
  fruit = spawnFruit();
  document.getElementById("gameOverOverlay").classList.remove("active");
  updateHud();
  draw();
  loopId = setInterval(step, 145);
}}

function step() {{
  if (gameOver) return;

  // Impede reversão direta de 180 graus
  if (nextDir.x !== -dir.x || nextDir.y !== -dir.y) {{
    dir = {{ ...nextDir }};
  }}

  let nx = wrapCoord(snake[0].x + dir.x);
  let ny = wrapCoord(snake[0].y + dir.y);

  // Se encontrar parede do labirinto, desliza pela parede mais próxima na direção do movimento
  // mantendo o movimento contínuo sem travar o jogador
  if (maze[ny][nx] === 1) {{
    if (dir.x !== 0) {{
      const upY = wrapCoord(snake[0].y - 1);
      const downY = wrapCoord(snake[0].y + 1);
      if (maze[upY][snake[0].x] === 0) {{
        ny = upY; nx = snake[0].x; dir = {{ x: 0, y: -1 }};
      }} else if (maze[downY][snake[0].x] === 0) {{
        ny = downY; nx = snake[0].x; dir = {{ x: 0, y: 1 }};
      }} else {{
        return;
      }}
    }} else if (dir.y !== 0) {{
      const leftX = wrapCoord(snake[0].x - 1);
      const rightX = wrapCoord(snake[0].x + 1);
      if (maze[snake[0].y][leftX] === 0) {{
        nx = leftX; ny = snake[0].y; dir = {{ x: -1, y: 0 }};
      }} else if (maze[snake[0].y][rightX] === 0) {{
        nx = rightX; ny = snake[0].y; dir = {{ x: 1, y: 0 }};
      }} else {{
        return;
      }}
    }}
  }}

  const vaiComer = fruit && nx === fruit.x && ny === fruit.y;
  const corpoParaChecar = vaiComer ? snake : snake.slice(0, -1);

  // Colisão com o próprio corpo encerra o jogo
  const colidiuComCorpo = corpoParaChecar.some(seg => seg.x === nx && seg.y === ny);
  if (colidiuComCorpo) {{
    triggerGameOver();
    return;
  }}

  snake.unshift({{ x: nx, y: ny }});

  if (vaiComer) {{
    score += 1;
    fruit = spawnFruit();
    if (!fruit) {{
      // Caso o labirinto inteiro seja preenchido, gera novo labirinto mantendo pontuação e tamanho
      maze = generateMaze(GRID_SIZE);
      maze[ny][nx] = 0;
      fruit = spawnFruit();
    }}
    updateHud();
  }} else {{
    snake.pop();
  }}

  draw();
}}

function triggerGameOver() {{
  gameOver = true;
  clearInterval(loopId);
  const corAtual = CORES_COBRINHA[colorIndex].nome;
  document.getElementById("finalSummary").textContent =
    `Colisão com o próprio corpo! Pontuação final: ${{score}} ponto(s) • Tamanho: ${{snake.length}}`;
  document.getElementById("gameOverOverlay").classList.add("active");

  // Envia resultado para o topo do app Streamlit sem recarregar o iframe
  try {{
    const url = new URL(window.parent.location.href);
    url.searchParams.set("final_score", String(score));
    url.searchParams.set("final_len", String(snake.length));
    url.searchParams.set("final_color", corAtual);
    window.parent.history.replaceState({{}}, "", url.toString());
  }} catch (e) {{}}
}}

function draw() {{
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  // Desenha labirinto
  for (let y = 0; y < GRID_SIZE; y++) {{
    for (let x = 0; x < GRID_SIZE; x++) {{
      if (maze[y][x] === 1) {{
        ctx.fillStyle = "#1f2937";
        ctx.fillRect(x * tileSize, y * tileSize, tileSize, tileSize);
        ctx.strokeStyle = "#374151";
        ctx.lineWidth = 1;
        ctx.strokeRect(x * tileSize + 0.5, y * tileSize + 0.5, tileSize - 1, tileSize - 1);
      }} else {{
        ctx.fillStyle = "#0d1117";
        ctx.fillRect(x * tileSize, y * tileSize, tileSize, tileSize);
      }}
    }}
  }}

  // Desenha fruta variada
  if (fruit) {{
    ctx.font = `${{Math.floor(tileSize * 0.78)}}px serif`;
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(
      fruit.emoji,
      fruit.x * tileSize + tileSize / 2,
      fruit.y * tileSize + tileSize / 2 + 1
    );
  }}

  // Desenha cobrinha
  const corAtual = CORES_COBRINHA[colorIndex];
  snake.forEach((seg, idx) => {{
    ctx.fillStyle = idx === 0 ? corAtual.cabeca : corAtual.corpo;
    const pad = idx === 0 ? 1.5 : 2.5;
    ctx.beginPath();
    ctx.roundRect(
      seg.x * tileSize + pad,
      seg.y * tileSize + pad,
      tileSize - pad * 2,
      tileSize - pad * 2,
      5
    );
    ctx.fill();
  }});
}}

window.addEventListener("keydown", (e) => {{
  const key = e.key;
  if (["ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight"].includes(key)) {{
    e.preventDefault();
    if (key === "ArrowUp")    nextDir = {{ x: 0, y: -1 }};
    if (key === "ArrowDown")  nextDir = {{ x: 0, y: 1 }};
    if (key === "ArrowLeft")  nextDir = {{ x: -1, y: 0 }};
    if (key === "ArrowRight") nextDir = {{ x: 1, y: 0 }};
  }} else if (key === "a" || key === "A") {{
    cycleColor();
    draw();
  }} else if (key === "b" || key === "B") {{
    resetGame();
  }}
}});

canvas.addEventListener("click", () => {{
  canvas.focus();
  window.focus();
}});

resetGame();
</script>
</body>
</html>
"""

components.html(game_html, height=670)

st.divider()
st.subheader("📊 Histórico de Partidas (pandas)")
if st.session_state.historico.empty:
    st.info("Nenhuma partida registrada ainda. Ao encerrar uma rodada, o resumo aparece aqui.")
else:
    st.dataframe(st.session_state.historico, use_container_width=True, hide_index=True)
