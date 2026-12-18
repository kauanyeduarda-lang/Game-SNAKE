<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>Chess — Estilo Chess.com</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }
    html, body {
      width: 100%; height: 100%;
      background: #262421; color: #f1f0ed;
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    }
    .app {
      display: flex; gap: 18px; justify-content: center; align-items: flex-start;
      padding: 14px; max-width: 1020px; margin: 0 auto; min-height: 100vh;
    }
    .board-col {
      display: flex; flex-direction: column; gap: 8px;
      width: 100%; max-width: 560px;
    }
    .player-bar {
      display: flex; justify-content: space-between; align-items: center;
      background: #211f1c; border: 1px solid #3c3a37; border-radius: 8px;
      padding: 8px 12px;
    }
    .player-info { display: flex; align-items: center; gap: 10px; }
    .avatar {
      width: 34px; height: 34px; border-radius: 6px;
      background: #3c3a37; display: flex; align-items: center; justify-content: center;
      font-size: 1.2rem;
    }
    .p-name { font-weight: 700; font-size: 0.95rem; }
    .p-cap { font-size: 0.85rem; color: #b7b5b1; min-height: 18px; letter-spacing: 1px; }
    .clock {
      background: #3c3a37; color: #c7c5c1; font-family: ui-monospace, monospace;
      font-weight: 800; font-size: 1.15rem; padding: 6px 12px; border-radius: 6px;
      min-width: 78px; text-align: center;
    }
    .clock.active { background: #fff; color: #262421; }
    .clock.low { background: #ca3431; color: #fff; }

    .board-wrap {
      position: relative; width: 100%; aspect-ratio: 1 / 1;
      border-radius: 6px; overflow: hidden; box-shadow: 0 10px 30px rgba(0,0,0,0.45);
      user-select: none;
    }
    .board {
      display: grid; grid-template-columns: repeat(8, 1fr); grid-template-rows: repeat(8, 1fr);
      width: 100%; height: 100%;
    }
    .sq {
      position: relative; display: flex; align-items: center; justify-content: center;
      cursor: pointer; font-size: clamp(28px, 8.5vw, 54px); line-height: 1;
    }
    .sq.light { background: #eeeed2; color: #769656; }
    .sq.dark { background: #769656; color: #eeeed2; }
    .sq.last-move.light { background: #f6f669; }
    .sq.last-move.dark { background: #baca2b; }
    .sq.selected.light { background: #f6f669; }
    .sq.selected.dark { background: #baca2b; }
    .sq.in-check { background: radial-gradient(circle, #ff4d4d 20%, #b81d1d 85%) !important; }

    .piece {
      position: relative; z-index: 2; pointer-events: none;
      text-shadow: 0 1px 2px rgba(0,0,0,0.25);
    }
    .piece.w { color: #fff; -webkit-text-stroke: 1.2px #1a1a1a; }
    .piece.b { color: #1a1a1a; }

    .dot {
      position: absolute; z-index: 3; width: 28%; height: 28%;
      border-radius: 50%; background: rgba(0,0,0,0.18); pointer-events: none;
    }
    .ring {
      position: absolute; z-index: 3; inset: 4%;
      border-radius: 50%; border: 5px solid rgba(0,0,0,0.18); pointer-events: none;
    }
    .coord-rank {
      position: absolute; top: 3px; left: 4px; font-size: 11px; font-weight: 700; pointer-events: none;
    }
    .coord-file {
      position: absolute; bottom: 2px; right: 4px; font-size: 11px; font-weight: 700; pointer-events: none;
    }

    .side-col {
      flex: 1; min-width: 260px; max-width: 340px; width: 100%;
      background: #211f1c; border: 1px solid #3c3a37; border-radius: 10px;
      padding: 14px; display: flex; flex-direction: column; gap: 12px;
    }
    .brand {
      display: flex; align-items: center; gap: 8px;
      font-size: 1.2rem; font-weight: 800; color: #fff;
      border-bottom: 1px solid #3c3a37; padding-bottom: 10px;
    }
    .brand span { color: #81b64c; }
    .controls { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
    label { font-size: 0.78rem; color: #b7b5b1; display: block; margin-bottom: 3px; font-weight: 600; }
    select, button {
      width: 100%; border-radius: 6px; border: 1px solid #3c3a37;
      padding: 8px 10px; font-size: 0.88rem; font-weight: 700;
      background: #302e2b; color: #f1f0ed; cursor: pointer;
    }
    button.primary {
      background: #81b64c; border-color: #6ea03c; color: #fff;
      box-shadow: 0 3px 0 #4f7529;
    }
    button.primary:active { transform: translateY(1px); box-shadow: 0 2px 0 #4f7529; }
    .status {
      background: #302e2b; border-left: 4px solid #81b64c;
      padding: 9px 11px; border-radius: 6px; font-size: 0.88rem; font-weight: 600;
    }
    .moves-box {
      background: #1a1917; border: 1px solid #3c3a37; border-radius: 6px;
      height: 185px; overflow-y: auto; padding: 6px; font-size: 0.84rem;
    }
    .moves-grid {
      display: grid; grid-template-columns: 36px 1fr 1fr; gap: 2px 6px;
    }
    .m-num { color: #8c8a85; text-align: right; padding: 2px 4px; }
    .m-san { padding: 2px 6px; border-radius: 4px; }
    .m-san:hover { background: #302e2b; }

    .modal {
      position: absolute; inset: 0; z-index: 20;
      background: rgba(0,0,0,0.65); display: none;
      align-items: center; justify-content: center; padding: 16px;
    }
    .modal.active { display: flex; }
    .modal-card {
      background: #262421; border: 2px solid #81b64c; border-radius: 12px;
      padding: 20px; text-align: center; width: 100%; max-width: 280px;
    }
    .modal-card h2 { margin-bottom: 8px; }
    .modal-card p { color: #b7b5b1; font-size: 0.9rem; margin-bottom: 14px; }
    .promo-row { display: flex; gap: 8px; justify-content: center; }
    .promo-btn { font-size: 2rem; padding: 8px 12px; }

    @media (max-width: 820px) {
      .app { flex-direction: column; align-items: center; }
      .side-col { max-width: 560px; }
    }
  </style>
</head>
<body>
  <div class="app">
    <div class="board-col">
      <div class="player-bar">
        <div class="player-info">
          <div class="avatar" id="av-top">🤖</div>
          <div>
            <div class="p-name" id="name-top">Bot (Médio)</div>
            <div class="p-cap" id="cap-top"></div>
          </div>
        </div>
        <div class="clock" id="clock-b">10:00</div>
      </div>

      <div class="board-wrap">
        <div id="board" class="board"></div>

        <div id="promo-modal" class="modal">
          <div class="modal-card">
            <h2>Promoção</h2>
            <p>Escolha a peça:</p>
            <div class="promo-row" id="promo-row"></div>
          </div>
        </div>

        <div id="end-modal" class="modal">
          <div class="modal-card">
            <h2 id="end-title">Fim de Jogo</h2>
            <p id="end-desc"></p>
            <button class="primary" onclick="newGame()">Nova Partida</button>
          </div>
        </div>
      </div>

      <div class="player-bar">
        <div class="player-info">
          <div class="avatar">👤</div>
          <div>
            <div class="p-name" id="name-bot">Você (Brancas)</div>
            <div class="p-cap" id="cap-bot"></div>
          </div>
        </div>
        <div class="clock active" id="clock-w">10:00</div>
      </div>
    </div>

    <div class="side-col">
      <div class="brand">♟️ <span>Chess</span> Arena</div>

      <div class="controls">
        <div>
          <label for="sel-mode">Modo</label>
          <select id="sel-mode">
            <option value="ai">Contra IA</option>
            <option value="2p">2 Jogadores</option>
          </select>
        </div>
        <div>
          <label for="sel-diff">Dificuldade</label>
          <select id="sel-diff">
            <option value="easy">Fácil</option>
            <option value="medium" selected>Médio</option>
            <option value="hard">Difícil</option>
          </select>
        </div>
        <div>
          <label for="sel-time">Tempo</label>
          <select id="sel-time">
            <option value="180">3 min</option>
            <option value="300">5 min</option>
            <option value="600" selected>10 min</option>
            <option value="0">Sem limite</option>
          </select>
        </div>
        <div style="display:flex;align-items:flex-end;">
          <button class="primary" onclick="newGame()">Novo Jogo</button>
        </div>
      </div>

      <div class="status" id="status">Vez das Brancas</div>

      <div class="moves-box">
        <div id="moves-grid" class="moves-grid"></div>
      </div>

      <div class="controls">
        <button onclick="undoMove()">↶ Desfazer</button>
        <button onclick="flipBoard()">⇅ Virar Tabuleiro</button>
        <button id="btn-sound" onclick="toggleSound()">🔊 Som: ON</button>
        <button onclick="resignGame()">🏳️ Desistir</button>
      </div>
    </div>
  </div>

  <script>
    const GLYPH = {
      w: { k: '♔', q: '♕', r: '♖', b: '♗', n: '♘', p: '♙' },
      b: { k: '♚', q: '♛', r: '♜', b: '♝', n: '♞', p: '♟' }
    };
    const VAL = { p: 1, n: 3, b: 3, r: 5, q: 9, k: 0 };
    const FILES = 'abcdefgh';

    let soundOn = true;
    let actx = null;
    function playBeep(freq, dur = 0.06, type = 'sine', vol = 0.05) {
      if (!soundOn) return;
      if (!actx && (window.AudioContext || window.webkitAudioContext)) {
        actx = new (window.AudioContext || window.webkitAudioContext)();
      }
      if (!actx) return;
      if (actx.state === 'suspended') actx.resume().catch(() => {});
      const o = actx.createOscillator();
      const g = actx.createGain();
      o.type = type; o.frequency.value = freq;
      g.gain.setValueAtTime(vol, actx.currentTime);
      g.gain.exponentialRampToValueAtTime(0.001, actx.currentTime + dur);
      o.connect(g); g.connect(actx.destination);
      o.start(); o.stop(actx.currentTime + dur);
    }

    let board = [];
    let turn = 'w';
    let castling = { wK: true, wQ: true, bK: true, bQ: true };
    let ep = null;
    let selected = null;
    let legal = [];
    let lastMove = null;
    let capW = [];
    let capB = [];
    let history = [];
    let sanList = [];
    let flipped = false;
    let gameOver = false;
    let pendingPromo = null;
    let timeW = 600, timeB = 600, timerEnabled = true, timerId = null;

    const inB = (r, c) => r >= 0 && r < 8 && c >= 0 && c < 8;
    const cloneB = b => b.map(row => row.map(cell => cell ? { ...cell } : null));

    function initBoard() {
      const back = ['r', 'n', 'b', 'q', 'k', 'b', 'n', 'r'];
      board = Array.from({ length: 8 }, () => Array(8).fill(null));
      for (let c = 0; c < 8; c++) {
        board[0][c] = { c: 'b', t: back[c] };
        board[1][c] = { c: 'b', t: 'p' };
        board[6][c] = { c: 'w', t: 'p' };
        board[7][c] = { c: 'w', t: back[c] };
      }
    }

    function findKing(b, color) {
      for (let r = 0; r < 8; r++) for (let c = 0; c < 8; c++) {
        if (b[r][c]?.c === color && b[r][c]?.t === 'k') return { r, c };
      }
      return null;
    }

    function isAttacked(b, tr, tc, by) {
      const pDir = by === 'w' ? -1 : 1;
      for (const dc of [-1, 1]) {
        const pr = tr - pDir, pc = tc - dc;
        if (inB(pr, pc) && b[pr][pc]?.c === by && b[pr][pc]?.t === 'p') return true;
      }
      for (const [dr, dc] of [[-2,-1],[-2,1],[-1,-2],[-1,2],[1,-2],[1,2],[2,-1],[2,1]]) {
        const nr = tr + dr, nc = tc + dc;
        if (inB(nr, nc) && b[nr][nc]?.c === by && b[nr][nc]?.t === 'n') return true;
      }
      for (let dr = -1; dr <= 1; dr++) for (let dc = -1; dc <= 1; dc++) {
        if ((dr || dc) && inB(tr + dr, tc + dc) && b[tr + dr][tc + dc]?.c === by && b[tr + dr][tc + dc]?.t === 'k') return true;
      }
      for (const [dr, dc] of [[-1,0],[1,0],[0,-1],[0,1]]) {
        let nr = tr + dr, nc = tc + dc;
        while (inB(nr, nc)) {
          const p = b[nr][nc];
          if (p) { if (p.c === by && (p.t === 'r' || p.t === 'q')) return true; break; }
          nr += dr; nc += dc;
        }
      }
      for (const [dr, dc] of [[-1,-1],[-1,1],[1,-1],[1,1]]) {
        let nr = tr + dr, nc = tc + dc;
        while (inB(nr, nc)) {
          const p = b[nr][nc];
          if (p) { if (p.c === by && (p.t === 'b' || p.t === 'q')) return true; break; }
          nr += dr; nc += dc;
        }
      }
      return false;
    }

    function pseudoMoves(b, r, c, epSq, cast) {
      const p = b[r][c];
      if (!p) return [];
      const opp = p.c === 'w' ? 'b' : 'w';
      const out = [];
      const push = (nr, nc, extra = {}) => {
        if (!inB(nr, nc)) return;
        const tgt = b[nr][nc];
        if (!tgt || tgt.c === opp) out.push({ r: nr, c: nc, ...extra });
      };
      if (p.t === 'p') {
        const d = p.c === 'w' ? -1 : 1;
        const start = p.c === 'w' ? 6 : 1;
        if (inB(r + d, c) && !b[r + d][c]) {
          out.push({ r: r + d, c });
          if (r === start && !b[r + 2 * d][c]) out.push({ r: r + 2 * d, c, dbl: true });
        }
        for (const dc of [-1, 1]) {
          const nr = r + d, nc = c + dc;
          if (!inB(nr, nc)) continue;
          if (b[nr][nc]?.c === opp) out.push({ r: nr, c: nc });
          else if (epSq && epSq.r === nr && epSq.c === nc) out.push({ r: nr, c: nc, ep: true });
        }
      } else if (p.t === 'n') {
        for (const [dr, dc] of [[-2,-1],[-2,1],[-1,-2],[-1,2],[1,-2],[1,2],[2,-1],[2,1]]) push(r + dr, c + dc);
      } else if (p.t === 'k') {
        for (let dr = -1; dr <= 1; dr++) for (let dc = -1; dc <= 1; dc++) if (dr || dc) push(r + dr, c + dc);
        if (p.c === 'w' && r === 7 && c === 4 && !isAttacked(b, 7, 4, 'b')) {
          if (cast.wK && !b[7][5] && !b[7][6] && b[7][7]?.t === 'r' && !isAttacked(b, 7, 5, 'b') && !isAttacked(b, 7, 6, 'b')) out.push({ r: 7, c: 6, castle: 'K' });
          if (cast.wQ && !b[7][3] && !b[7][2] && !b[7][1] && b[7][0]?.t === 'r' && !isAttacked(b, 7, 3, 'b') && !isAttacked(b, 7, 2, 'b')) out.push({ r: 7, c: 2, castle: 'Q' });
        }
        if (p.c === 'b' && r === 0 && c === 4 && !isAttacked(b, 0, 4, 'w')) {
          if (cast.bK && !b[0][5] && !b[0][6] && b[0][7]?.t === 'r' && !isAttacked(b, 0, 5, 'w') && !isAttacked(b, 0, 6, 'w')) out.push({ r: 0, c: 6, castle: 'K' });
          if (cast.bQ && !b[0][3] && !b[0][2] && !b[0][1] && b[0][0]?.t === 'r' && !isAttacked(b, 0, 3, 'w') && !isAttacked(b, 0, 2, 'w')) out.push({ r: 0, c: 2, castle: 'Q' });
        }
      } else {
        const dirs = [];
        if (p.t === 'r' || p.t === 'q') dirs.push([-1,0],[1,0],[0,-1],[0,1]);
        if (p.t === 'b' || p.t === 'q') dirs.push([-1,-1],[-1,1],[1,-1],[1,1]);
        for (const [dr, dc] of dirs) {
          let nr = r + dr, nc = c + dc;
          while (inB(nr, nc)) {
            if (!b[nr][nc]) out.push({ r: nr, c: nc });
            else { if (b[nr][nc].c === opp) out.push({ r: nr, c: nc }); break; }
            nr += dr; nc += dc;
          }
        }
      }
      return out;
    }

    function applyRaw(b, fr, fc, mv, cast, epSq, promo = null) {
      const nb = cloneB(b);
      const nc = { ...cast };
      let nep = null;
      const p = nb[fr][fc];
      nb[fr][fc] = null;
      if (mv.ep) nb[fr][mv.c] = null;
      if (mv.castle) {
        const row = p.c === 'w' ? 7 : 0;
        if (mv.castle === 'K') { nb[row][5] = nb[row][7]; nb[row][7] = null; }
        else { nb[row][3] = nb[row][0]; nb[row][0] = null; }
      }
      nb[mv.r][mv.c] = { c: p.c, t: promo || p.t };
      if (p.t === 'k') {
        if (p.c === 'w') { nc.wK = false; nc.wQ = false; }
        else { nc.bK = false; nc.bQ = false; }
      }
      if (p.t === 'r') {
        if (fr === 7 && fc === 7) nc.wK = false;
        if (fr === 7 && fc === 0) nc.wQ = false;
        if (fr === 0 && fc === 7) nc.bK = false;
        if (fr === 0 && fc === 0) nc.bQ = false;
      }
      if (mv.dbl) nep = { r: (fr + mv.r) / 2, c: fc };
      return { nb, nc, nep };
    }

    function legalMovesAt(r, c) {
      const p = board[r][c];
      if (!p) return [];
      const opp = p.c === 'w' ? 'b' : 'w';
      const out = [];
      for (const mv of pseudoMoves(board, r, c, ep, castling)) {
        const { nb } = applyRaw(board, r, c, mv, castling, ep, p.t === 'p' && (mv.r === 0 || mv.r === 7) ? 'q' : null);
        const k = findKing(nb, p.c);
        if (k && !isAttacked(nb, k.r, k.c, opp)) out.push(mv);
      }
      return out;
    }

    function hasAnyMove(color) {
      for (let r = 0; r < 8; r++) for (let c = 0; c < 8; c++) {
        if (board[r][c]?.c === color && legalMovesAt(r, c).length) return true;
      }
      return false;
    }

    function makeMove(fr, fc, mv, promo = null) {
      const p = board[fr][fc];
      if (!p || gameOver) return;
      if (p.t === 'p' && (mv.r === 0 || mv.r === 7) && !promo) {
        pendingPromo = { fr, fc, mv };
        const row = document.getElementById('promo-row');
        row.innerHTML = '';
        for (const t of ['q', 'r', 'b', 'n']) {
          const btn = document.createElement('button');
          btn.className = 'promo-btn';
          btn.textContent = GLYPH[p.c][t];
          btn.onclick = () => {
            document.getElementById('promo-modal').classList.remove('active');
            const pr = pendingPromo; pendingPromo = null;
            makeMove(pr.fr, pr.fc, pr.mv, t);
          };
          row.appendChild(btn);
        }
        document.getElementById('promo-modal').classList.add('active');
        return;
      }

      history.push({
        board: cloneB(board), turn, castling: { ...castling }, ep: ep ? { ...ep } : null,
        lastMove: lastMove ? { ...lastMove } : null, capW: [...capW], capB: [...capB], sanList: [...sanList]
      });

      const cap = mv.ep ? board[fr][mv.c] : board[mv.r][mv.c];
      if (cap) {
        if (cap.c === 'w') capW.push(cap.t); else capB.push(cap.t);
        playBeep(220, 0.1, 'sawtooth', 0.06);
      } else {
        playBeep(480, 0.05, 'triangle', 0.05);
      }

      const { nb, nc, nep } = applyRaw(board, fr, fc, mv, castling, ep, promo);
      board = nb; castling = nc; ep = nep;
      lastMove = { fr, fc, tr: mv.r, tc: mv.c };
      selected = null; legal = [];

      let san = '';
      if (mv.castle === 'K') san = 'O-O';
      else if (mv.castle === 'Q') san = 'O-O-O';
      else {
        const pt = p.t === 'p' ? '' : p.t.toUpperCase();
        san = pt + (cap ? (p.t === 'p' ? FILES[fc] : '') + 'x' : '') + FILES[mv.c] + (8 - mv.r) + (promo ? '=' + promo.toUpperCase() : '');
      }

      turn = turn === 'w' ? 'b' : 'w';
      const opp = turn === 'w' ? 'b' : 'w';
      const kp = findKing(board, turn);
      const chk = kp && isAttacked(board, kp.r, kp.c, opp);
      const any = hasAnyMove(turn);

      if (!any) {
        gameOver = true;
        if (chk) {
          san += '#';
          showEnd('Xeque-mate!', `Vitória das ${opp === 'w' ? 'Brancas' : 'Pretas'}!`);
        } else {
          showEnd('Empate!', 'Empate por afogamento.');
        }
      } else if (chk) {
        san += '+';
      }

      sanList.push(san);
      render();

      const mode = document.getElementById('sel-mode').value;
      if (!gameOver && mode === 'ai' && turn === 'b') {
        setTimeout(runAI, 240);
      }
    }

    function evalBoard(b) {
      let s = 0;
      for (let r = 0; r < 8; r++) for (let c = 0; c < 8; c++) {
        const p = b[r][c];
        if (!p) continue;
        const center = (3.5 - Math.abs(c - 3.5)) * 0.06 + (3.5 - Math.abs(r - 3.5)) * 0.04;
        const v = VAL[p.t] + center;
        s += p.c === 'b' ? v : -v;
      }
      return s;
    }

    function runAI() {
      if (gameOver || turn !== 'b') return;
      const list = [];
      for (let r = 0; r < 8; r++) for (let c = 0; c < 8; c++) {
        if (board[r][c]?.c === 'b') {
          for (const mv of legalMovesAt(r, c)) list.push({ fr: r, fc: c, mv });
        }
      }
      if (!list.length) return;
      const diff = document.getElementById('sel-diff').value;
      let pick = list[Math.floor(Math.random() * list.length)];
      if (diff !== 'easy') {
        let best = -1e9;
        for (const it of list) {
          const { nb } = applyRaw(board, it.fr, it.fc, it.mv, castling, ep, board[it.fr][it.fc].t === 'p' && it.mv.r === 7 ? 'q' : null);
          let sc = evalBoard(nb) + (diff === 'medium' ? Math.random() * 0.9 : Math.random() * 0.15);
          if (diff === 'hard') {
            const mp = nb[it.mv.r][it.mv.c];
            if (mp && isAttacked(nb, it.mv.r, it.mv.c, 'w')) sc -= VAL[mp.t] * 0.65;
          }
          if (sc > best) { best = sc; pick = it; }
        }
      }
      makeMove(pick.fr, pick.fc, pick.mv);
    }

    function showEnd(title, desc) {
      gameOver = true;
      playBeep(660, 0.2, 'triangle', 0.08);
      document.getElementById('end-title').textContent = title;
      document.getElementById('end-desc').textContent = desc;
      document.getElementById('end-modal').classList.add('active');
    }

    function fmtClock(sec) {
      const m = Math.floor(sec / 60);
      const s = sec % 60;
      return `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
    }

    function renderClocks() {
      const cw = document.getElementById('clock-w');
      const cb = document.getElementById('clock-b');
      if (!timerEnabled) { cw.textContent = '∞'; cb.textContent = '∞'; return; }
      cw.textContent = fmtClock(timeW);
      cb.textContent = fmtClock(timeB);
      cw.classList.toggle('active', turn === 'w' && !gameOver);
      cb.classList.toggle('active', turn === 'b' && !gameOver);
      cw.classList.toggle('low', timeW <= 20);
      cb.classList.toggle('low', timeB <= 20);
    }

    function render() {
      const el = document.getElementById('board');
      el.innerHTML = '';
      const kp = findKing(board, turn);
      const opp = turn === 'w' ? 'b' : 'w';
      const inCheck = kp && isAttacked(board, kp.r, kp.c, opp);

      for (let i = 0; i < 8; i++) {
        for (let j = 0; j < 8; j++) {
          const r = flipped ? 7 - i : i;
          const c = flipped ? 7 - j : j;
          const sq = document.createElement('div');
          const isLight = (r + c) % 2 === 0;
          sq.className = 'sq ' + (isLight ? 'light' : 'dark');
          if (lastMove && ((lastMove.fr === r && lastMove.fc === c) || (lastMove.tr === r && lastMove.tc === c))) {
            sq.classList.add('last-move');
          }
          if (selected && selected.r === r && selected.c === c) sq.classList.add('selected');
          if (inCheck && kp.r === r && kp.c === c) sq.classList.add('in-check');

          if (j === 0) {
            const cr = document.createElement('span'); cr.className = 'coord-rank'; cr.textContent = String(8 - r);
            sq.appendChild(cr);
          }
          if (i === 7) {
            const cf = document.createElement('span'); cf.className = 'coord-file'; cf.textContent = FILES[c];
            sq.appendChild(cf);
          }

          const p = board[r][c];
          if (p) {
            const sp = document.createElement('span');
            sp.className = `piece ${p.c}`;
            sp.textContent = GLYPH[p.c][p.t];
            sq.appendChild(sp);
          }

          const mv = legal.find(m => m.r === r && m.c === c);
          if (mv) {
            const mark = document.createElement('div');
            mark.className = p ? 'ring' : 'dot';
            sq.appendChild(mark);
          }

          sq.onclick = () => onSquareClick(r, c);
          el.appendChild(sq);
        }
      }

      document.getElementById('cap-top').textContent = capW.map(t => GLYPH.w[t]).join('');
      document.getElementById('cap-bot').textContent = capB.map(t => GLYPH.b[t]).join('');
      document.getElementById('status').textContent = gameOver
        ? 'Partida encerrada'
        : `Vez das ${turn === 'w' ? 'Brancas' : 'Pretas'}${inCheck ? ' — XEQUE!' : ''}`;

      const mg = document.getElementById('moves-grid');
      mg.innerHTML = '';
      for (let i = 0; i < sanList.length; i += 2) {
        const n = document.createElement('div'); n.className = 'm-num'; n.textContent = (i / 2 + 1) + '.';
        const w = document.createElement('div'); w.className = 'm-san'; w.textContent = sanList[i] || '';
        const b = document.createElement('div'); b.className = 'm-san'; b.textContent = sanList[i + 1] || '';
        mg.append(n, w, b);
      }
      mg.parentElement.scrollTop = mg.parentElement.scrollHeight;
      renderClocks();
    }

    function onSquareClick(r, c) {
      if (gameOver || pendingPromo) return;
      if (document.getElementById('sel-mode').value === 'ai' && turn === 'b') return;
      if (selected) {
        const mv = legal.find(m => m.r === r && m.c === c);
        if (mv) { makeMove(selected.r, selected.c, mv); return; }
      }
      if (board[r][c]?.c === turn) {
        selected = { r, c };
        legal = legalMovesAt(r, c);
        render();
      } else {
        selected = null; legal = []; render();
      }
    }

    window.undoMove = () => {
      if (!history.length || gameOver) return;
      const steps = document.getElementById('sel-mode').value === 'ai' && history.length >= 2 ? 2 : 1;
      let snap = null;
      for (let i = 0; i < steps; i++) snap = history.pop();
      if (!snap) return;
      board = snap.board; turn = snap.turn; castling = snap.castling; ep = snap.ep;
      lastMove = snap.lastMove; capW = snap.capW; capB = snap.capB; sanList = snap.sanList;
      selected = null; legal = []; render();
    };

    window.flipBoard = () => { flipped = !flipped; render(); };
    window.toggleSound = () => {
      soundOn = !soundOn;
      document.getElementById('btn-sound').textContent = soundOn ? '🔊 Som: ON' : '🔇 Som: OFF';
    };
    window.resignGame = () => {
      if (gameOver) return;
      showEnd('Desistência', `${turn === 'w' ? 'Brancas' : 'Pretas'} desistiram.`);
    };

    window.newGame = () => {
      initBoard();
      turn = 'w';
      castling = { wK: true, wQ: true, bK: true, bQ: true };
      ep = null; selected = null; legal = []; lastMove = null;
      capW = []; capB = []; history = []; sanList = []; gameOver = false; pendingPromo = null;
      document.getElementById('end-modal').classList.remove('active');
      document.getElementById('promo-modal').classList.remove('active');

      const mode = document.getElementById('sel-mode').value;
      const diffTxt = document.getElementById('sel-diff').selectedOptions[0].text;
      document.getElementById('name-top').textContent = mode === 'ai' ? `Bot (${diffTxt})` : 'Pretas';
      document.getElementById('av-top').textContent = mode === 'ai' ? '🤖' : '👤';

      const secs = Number(document.getElementById('sel-time').value);
      timerEnabled = secs > 0;
      timeW = secs; timeB = secs;
      if (timerId) clearInterval(timerId);
      if (timerEnabled) {
        timerId = setInterval(() => {
          if (gameOver || !sanList.length) return;
          if (turn === 'w') timeW = Math.max(0, timeW - 1);
          else timeB = Math.max(0, timeB - 1);
          renderClocks();
          if (timeW === 0) showEnd('Tempo Esgotado', 'Vitória das Pretas!');
          if (timeB === 0) showEnd('Tempo Esgotado', 'Vitória das Brancas!');
        }, 1000);
      }
      render();
    };

    newGame();
  </script>
</body>
</html>
