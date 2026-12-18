<!DOCTYPE html>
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
      best: Number(localStorage.getItem(BEST_KEY) || 0),
      cat: { x: 86, y: 200, vy: 0, r: 15, rot: 0 },
      pipes: [],
      clouds: [
        { x: 40, y: 78, s: 1.0 },
        { x: 200, y: 122, s: 0.8 },
        { x: 320, y: 66, s: 1.1 }
      ],
      stars: Array.from({ length: 34 }, () => ({
        x: Math.random() * W,
        y: Math.random() * (H - GROUND_H - 40),
        r: 0.8 + Math.random() * 1.6,
        a: Math.random() * Math.PI * 2
      })),
      groundX: 0,
      spawnTimer: 0
    };

    const GRAVITY = 980;
    const JUMP = -320;
    const PIPE_W = 54;

    function getDifficulty(score) {
      const level = Math.floor(score / 5) + 1;
      const biome = BIOMES[Math.min(level - 1, BIOMES.length - 1)];
      const speed = Math.min(275, 148 + score * 3.4);
      const gap = Math.max(92, 128 - score * 0.95);
      const spawnInterval = Math.max(0.88, 222 / speed);
      return { level, biome, speed, gap, spawnInterval };
    }

    const hudScore = document.getElementById('hud-score');
    const hudLevel = document.getElementById('hud-level');
    const ovStart = document.getElementById('overlay-start');
    const ovOver = document.getElementById('overlay-over');
    document.getElementById('start-best').textContent = state.best;

    document.getElementById('btn-sound').onclick = (e) => {
      e.stopPropagation();
      soundOn = !soundOn;
      e.target.textContent = soundOn ? '🔊 ON' : '🔇 OFF';
    };

    function bumpScoreUI(score) {
      hudScore.textContent = String(score);
      const { level, biome } = getDifficulty(score);
      hudLevel.textContent = `Nv. ${level} • ${biome.name}`;
      hudScore.classList.remove('bump');
      void hudScore.offsetWidth;
      hudScore.classList.add('bump');
      setTimeout(() => hudScore.classList.remove('bump'), 150);
    }

    function resetGame() {
      state.mode = 'play';
      state.score = 0;
      state.cat = { x: 86, y: 200, vy: JUMP * 0.55, r: 15, rot: -0.25 };
      state.pipes = [];
      state.spawnTimer = 0.2;
      bumpScoreUI(0);
      ovStart.classList.add('hidden');
      ovOver.classList.add('hidden');
      beep(560, 0.08, 'triangle');
    }

    function flap() {
      if (state.mode === 'start' || state.mode === 'over') {
        resetGame();
        return;
      }
      state.cat.vy = JUMP;
      beep(680, 0.07, 'sine', 0.05);
    }

    function gameOver() {
      if (state.mode === 'over') return;
      state.mode = 'over';
      beep(180, 0.22, 'sawtooth', 0.07);
      if (state.score > state.best) {
        state.best = state.score;
        localStorage.setItem(BEST_KEY, String(state.best));
      }
      const { level } = getDifficulty(state.score);
      document.getElementById('over-score').textContent = state.score;
      document.getElementById('over-level').textContent = String(level);
      document.getElementById('over-best').textContent = state.best;
      document.getElementById('start-best').textContent = state.best;

      let medal = 'Continue tentando!';
      if (state.score >= 30) medal = '🥇 Medalha de Ouro!';
      else if (state.score >= 15) medal = '🥈 Medalha de Prata!';
      else if (state.score >= 5) medal = '🥉 Medalha de Bronze!';
      document.getElementById('over-medal').textContent = medal;
      ovOver.classList.remove('hidden');
    }

    function spawnPipe(gap) {
      const minTop = 58;
      const maxTop = H - GROUND_H - gap - 52;
      const topH = minTop + Math.random() * Math.max(12, maxTop - minTop);
      state.pipes.push({ x: W + 10, topH, gap, scored: false });
    }

    function update(dt) {
      const diff = getDifficulty(state.score);

      for (const c of state.clouds) {
        c.x -= (22 + diff.level * 3) * c.s * dt;
        if (c.x < -70) c.x = W + 50;
      }

      if (state.mode !== 'play') {
        if (state.mode === 'start') {
          state.cat.y = 200 + Math.sin(performance.now() * 0.005) * 8;
        }
        return;
      }

      state.groundX = (state.groundX - diff.speed * dt) % 24;

      state.cat.vy += GRAVITY * dt;
      state.cat.y += state.cat.vy * dt;
      state.cat.rot = Math.max(-0.45, Math.min(1.15, state.cat.vy / 400));

      if (state.cat.y - state.cat.r < 0) {
        state.cat.y = state.cat.r;
        state.cat.vy = 0;
      }
      if (state.cat.y + state.cat.r >= H - GROUND_H) {
        state.cat.y = H - GROUND_H - state.cat.r;
        gameOver();
        return;
      }

      state.spawnTimer -= dt;
      if (state.spawnTimer <= 0) {
        spawnPipe(diff.gap);
        state.spawnTimer = diff.spawnInterval;
      }

      for (let i = state.pipes.length - 1; i >= 0; i--) {
        const p = state.pipes[i];
        p.x -= diff.speed * dt;

        if (!p.scored && p.x + PIPE_W * 0.5 < state.cat.x) {
          p.scored = true;
          state.score += 1;
          const prevLevel = diff.level;
          const nextDiff = getDifficulty(state.score);
          bumpScoreUI(state.score);
          if (nextDiff.level > prevLevel) {
            beep(1046, 0.14, 'triangle', 0.07);
          } else {
            beep(880, 0.09, 'triangle', 0.06);
          }
        }

        const bx = state.cat.x, by = state.cat.y, br = state.cat.r - 2;
        if (bx + br > p.x && bx - br < p.x + PIPE_W) {
          if (by - br < p.topH || by + br > p.topH + p.gap) {
            gameOver();
            return;
          }
        }

        if (p.x + PIPE_W < -20) state.pipes.splice(i, 1);
      }
    }

    function drawSky() {
      const { biome } = getDifficulty(state.score);
      const grad = ctx.createLinearGradient(0, 0, 0, H - GROUND_H);
      grad.addColorStop(0, biome.skyTop);
      grad.addColorStop(1, biome.skyBot);
      ctx.fillStyle = grad;
      ctx.fillRect(0, 0, W, H - GROUND_H);

      if (biome.stars) {
        const t = performance.now() * 0.004;
        for (const s of state.stars) {
          const alpha = 0.45 + 0.55 * Math.sin(t + s.a);
          ctx.fillStyle = `rgba(255, 255, 255, ${alpha.toFixed(2)})`;
          ctx.beginPath();
          ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
          ctx.fill();
        }
      }

      ctx.fillStyle = biome.orb;
      ctx.beginPath();
      ctx.arc(W - 58, 76, 26, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = biome.cloud;
      for (const c of state.clouds) {
        ctx.beginPath();
        ctx.arc(c.x, c.y, 16 * c.s, 0, Math.PI * 2);
        ctx.arc(c.x + 15 * c.s, c.y - 6 * c.s, 20 * c.s, 0, Math.PI * 2);
        ctx.arc(c.x + 32 * c.s, c.y, 15 * c.s, 0, Math.PI * 2);
        ctx.fill();
      }
    }

    function drawPipes() {
      const { biome } = getDifficulty(state.score);
      for (const p of state.pipes) {
        const g = ctx.createLinearGradient(p.x, 0, p.x + PIPE_W, 0);
        g.addColorStop(0, biome.pipeA);
        g.addColorStop(0.35, biome.pipeB);
        g.addColorStop(1, biome.pipeC);

        ctx.fillStyle = g;
        ctx.fillRect(p.x, 0, PIPE_W, p.topH);
        ctx.fillRect(p.x - 4, p.topH - 20, PIPE_W + 8, 20);
        ctx.strokeStyle = biome.stroke;
        ctx.lineWidth = 2;
        ctx.strokeRect(p.x, 0, PIPE_W, p.topH);
        ctx.strokeRect(p.x - 4, p.topH - 20, PIPE_W + 8, 20);

        const botY = p.topH + p.gap;
        const botH = H - GROUND_H - botY;
        ctx.fillStyle = g;
        ctx.fillRect(p.x, botY, PIPE_W, botH);
        ctx.fillRect(p.x - 4, botY, PIPE_W + 8, 20);
        ctx.strokeRect(p.x, botY, PIPE_W, botH);
        ctx.strokeRect(p.x - 4, botY, PIPE_W + 8, 20);
      }
    }

    function drawGround() {
      const { biome } = getDifficulty(state.score);
      const gy = H - GROUND_H;
      ctx.fillStyle = biome.ground;
      ctx.fillRect(0, gy, W, GROUND_H);

      ctx.fillStyle = biome.grass;
      ctx.fillRect(0, gy, W, 16);

      ctx.fillStyle = biome.grassDark;
      for (let x = state.groundX; x < W + 24; x += 24) {
        ctx.fillRect(x, gy + 4, 12, 8);
      }
      ctx.strokeStyle = biome.stroke;
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(0, gy);
      ctx.lineTo(W, gy);
      ctx.stroke();
    }

    function drawOrangeCat() {
      const c = state.cat;
      const t = performance.now() * 0.012;
      ctx.save();
      ctx.translate(c.x, c.y);
      ctx.rotate(c.rot);

      ctx.strokeStyle = '#ea580c';
      ctx.lineWidth = 5;
      ctx.lineCap = 'round';
      ctx.beginPath();
      ctx.moveTo(-13, 2);
      ctx.quadraticCurveTo(-24, -4 + Math.sin(t) * 6, -26, -13 + Math.cos(t) * 4);
      ctx.stroke();

      ctx.fillStyle = '#f97316';
      ctx.strokeStyle = '#7c2d12';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(-11, -7);
      ctx.lineTo(-14, -21);
      ctx.lineTo(-2, -13);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      ctx.beginPath();
      ctx.moveTo(4, -12);
      ctx.lineTo(12, -22);
      ctx.lineTo(13, -8);
      ctx.closePath();
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = '#fda4af';
      ctx.beginPath();
      ctx.moveTo(-10, -9);
      ctx.lineTo(-12, -17);
      ctx.lineTo(-5, -13);
      ctx.closePath();
      ctx.fill();

      ctx.fillStyle = '#fb923c';
      ctx.beginPath();
      ctx.ellipse(0, 0, c.r + 3, c.r, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      ctx.strokeStyle = '#c2410c';
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.moveTo(-3, -13); ctx.lineTo(-3, -8);
      ctx.moveTo(3, -13); ctx.lineTo(3, -8);
      ctx.stroke();

      ctx.fillStyle = '#fff';
      ctx.beginPath();
      ctx.arc(5, -3, 4.5, 0, Math.PI * 2);
      ctx.arc(-4, -3, 4, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = '#431407';
      ctx.lineWidth = 1.4;
      ctx.stroke();

      ctx.fillStyle = '#15803d';
      ctx.beginPath();
      ctx.arc(6.5, -3, 2.2, 0, Math.PI * 2);
      ctx.arc(-3, -3, 2, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = '#fb7185';
      ctx.beginPath();
      ctx.moveTo(9, 2);
      ctx.lineTo(14, 3);
      ctx.lineTo(11, 6);
      ctx.closePath();
      ctx.fill();

      ctx.strokeStyle = '#fff7ed';
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(10, 4); ctx.lineTo(22, 1);
      ctx.moveTo(10, 6); ctx.lineTo(22, 8);
      ctx.moveTo(-11, 4); ctx.lineTo(-21, 2);
      ctx.moveTo(-11, 6); ctx.lineTo(-21, 8);
      ctx.stroke();

      const pawY = 6 + Math.sin(t * 1.4) * 3;
      ctx.fillStyle = '#fdba74';
      ctx.strokeStyle = '#7c2d12';
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.ellipse(-2, pawY, 6, 4, -0.2, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();

      ctx.restore();
    }

    function draw() {
      drawSky();
      drawPipes();
      drawGround();
      drawOrangeCat();
    }

    let last = performance.now();
    function loop(now) {
      const dt = Math.min(0.05, (now - last) / 1000);
      last = now;
      update(dt);
      draw();
      requestAnimationFrame(loop);
    }

    document.getElementById('btn-start').onclick = (e) => { e.stopPropagation(); resetGame(); };
    document.getElementById('btn-restart').onclick = (e) => { e.stopPropagation(); resetGame(); };
    canvas.addEventListener('pointerdown', (e) => { e.preventDefault(); flap(); });
    window.addEventListener('keydown', (e) => {
      if (e.code === 'Space' || e.code === 'ArrowUp' || e.code === 'KeyW') {
        e.preventDefault();
        flap();
      }
    });

    requestAnimationFrame(loop);
  </script>
</body>
</html>
