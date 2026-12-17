<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>Xadrez 3D dos Gatos — Edição Leve</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }
    html, body { width: 100%; height: 100%; overflow: hidden; background: #090c16; color: #f4f6fb; font-family: system-ui, -apple-system, sans-serif; }
    #canvas-wrap { position: fixed; inset: 0; z-index: 1; }
    canvas { display: block; width: 100%; height: 100%; touch-action: none; }

    .screen {
      position: fixed; inset: 0; z-index: 20;
      display: none; flex-direction: column; align-items: center; justify-content: center;
      padding: 18px; background: rgba(9, 12, 22, 0.92); backdrop-filter: blur(6px);
      overflow-y: auto;
    }
    .screen.active { display: flex; }

    .card {
      width: 100%; max-width: 540px; background: #14192b; border: 1px solid rgba(255,255,255,0.12);
      border-radius: 18px; padding: 20px; box-shadow: 0 12px 32px rgba(0,0,0,0.45);
    }
    h1 { font-size: 1.45rem; margin-bottom: 8px; text-align: center; }
    h2 { font-size: 1.15rem; margin-bottom: 10px; }
    p { font-size: 0.92rem; color: #c7d0e6; line-height: 1.4; }

    .speech {
      background: #1e2642; border-left: 4px solid #7c6cff; border-radius: 12px;
      padding: 12px 14px; margin: 12px 0 16px; font-size: 1rem; color: #fff;
    }

    .btn {
      display: inline-flex; align-items: center; justify-content: center; gap: 6px;
      padding: 11px 16px; border: 0; border-radius: 12px; cursor: pointer;
      font-weight: 700; font-size: 0.95rem; color: #fff; background: #5c4df5;
      transition: transform 0.12s ease, opacity 0.12s ease;
    }
    .btn:active { transform: scale(0.97); }
    .btn.sec { background: #262f4d; color: #dce3f7; }
    .btn.ok { background: #1b9e66; }
    .btn.warn { background: #c93b4b; }
    .btn:disabled { opacity: 0.4; cursor: not-allowed; }
    .full { width: 100%; }

    .row { display: flex; gap: 8px; flex-wrap: wrap; margin: 8px 0 14px; }
    .grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin: 8px 0 14px; }
    .chip {
      padding: 8px 11px; border-radius: 10px; border: 1px solid rgba(255,255,255,0.14);
      background: #1b223a; color: #d8e0f5; font-size: 0.85rem; cursor: pointer; font-weight: 600;
    }
    .chip.sel { border-color: #8f82ff; background: #312b6e; color: #fff; }
    .chip.locked { opacity: 0.55; }

    input[type="text"] {
      width: 100%; padding: 11px 13px; border-radius: 11px; border: 1px solid rgba(255,255,255,0.2);
      background: #0d111e; color: #fff; font-size: 1rem; margin: 10px 0 14px; outline: none;
    }

    .cat-preview {
      display: flex; align-items: center; gap: 14px; background: #0f1322;
      padding: 12px; border-radius: 14px; margin-bottom: 12px; border: 1px solid rgba(255,255,255,0.08);
    }

    /* HUD */
    #hud {
      position: fixed; inset: 0; z-index: 10; pointer-events: none;
      display: none; flex-direction: column; justify-content: space-between; padding: 10px;
    }
    #hud.active { display: flex; }
    .hud-bar {
      display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap;
      background: rgba(14, 18, 32, 0.82); border: 1px solid rgba(255,255,255,0.12);
      border-radius: 12px; padding: 8px 12px; pointer-events: auto; font-size: 0.84rem;
    }
    .hud-actions { display: flex; gap: 6px; pointer-events: auto; }
    .hud-actions .btn { padding: 7px 10px; font-size: 0.78rem; border-radius: 9px; }

    .cam-pad {
      position: fixed; right: 10px; bottom: 72px; z-index: 12; pointer-events: auto;
      display: none; flex-direction: column; gap: 5px;
    }
    .cam-pad.active { display: flex; }
    .cam-pad .btn { width: 38px; height: 38px; padding: 0; font-size: 0.9rem; border-radius: 10px; background: rgba(25,32,56,0.88); }

    #modal-end {
      position: fixed; inset: 0; z-index: 30; display: none; align-items: center; justify-content: center;
      background: rgba(0,0,0,0.72); padding: 18px;
    }
    #modal-end.active { display: flex; }

    #promo-bar {
      position: fixed; left: 50%; top: 50%; transform: translate(-50%, -50%); z-index: 25;
      display: none; gap: 8px; background: #171d33; padding: 14px; border-radius: 14px;
      border: 1px solid #8f82ff;
    }
    #promo-bar.active { display: flex; }
  </style>
</head>
<body>
  <div id="canvas-wrap"></div>

  <!-- 1. GATO GALÁCTICO -->
  <section id="scr-intro" class="screen active">
    <div class="card">
      <h1>🌌 Xadrez 3D dos Gatos</h1>
      <div class="cat-preview">
        <canvas id="cv-gal" width="84" height="84" style="width:84px;height:84px;border-radius:12px;"></canvas>
        <div>
          <strong>Gato Galáctico</strong>
          <p style="font-size:0.8rem;">Guia cósmico do tabuleiro</p>
        </div>
      </div>
      <div class="speech">"Olá, humano! Que tal personalizar seu xadrez?"</div>
      <button id="btn-to-name" class="btn full">Prosseguir ➜</button>
      <div class="row" style="margin-top:10px;justify-content:center;">
        <button class="btn sec" style="padding:7px 12px;font-size:0.8rem;" onclick="openScreen('scr-menu')">Ir direto ao Menu</button>
      </div>
    </div>
  </section>

  <!-- 2. NOME -->
  <section id="scr-name" class="screen">
    <div class="card">
      <h2>Qual é o seu nome, humano?</h2>
      <p>Seu nome aparecerá no placar e ao lado do seu gato no tabuleiro.</p>
      <input id="inp-name" type="text" maxlength="18" placeholder="Digite seu nome..." value="Jogador" />
      <button id="btn-confirm-name" class="btn ok full">Confirmar Nome</button>
    </div>
  </section>

  <!-- 3. PERSONALIZAR -->
  <section id="scr-custom" class="screen">
    <div class="card">
      <h2>Personalize seu Gato</h2>
      <div class="cat-preview">
        <canvas id="cv-custom" width="90" height="90" style="width:90px;height:90px;border-radius:12px;"></canvas>
        <div>
          <div id="lbl-custom-title" style="font-weight:700;">Gato Laranja</div>
          <div id="lbl-custom-sub" style="font-size:0.8rem;color:#b8c4e0;">Sem roupa • Sem acessório</div>
        </div>
      </div>

      <p style="font-size:0.8rem;font-weight:700;">Cor do gato</p>
      <div id="opts-color" class="row"></div>

      <p style="font-size:0.8rem;font-weight:700;">Roupa</p>
      <div id="opts-cloth" class="row"></div>

      <p style="font-size:0.8rem;font-weight:700;">Acessório</p>
      <div id="opts-acc" class="row"></div>

      <p style="font-size:0.8rem;font-weight:700;">Aparência</p>
      <div id="opts-look" class="row"></div>

      <button id="btn-save-custom" class="btn ok full">Salvar e Continuar ➜</button>
    </div>
  </section>

  <!-- 4. MENU PRINCIPAL -->
  <section id="scr-menu" class="screen">
    <div class="card">
      <h1>♟️ Xadrez 3D dos Gatos</h1>
      <p id="lbl-welcome" style="text-align:center;margin-bottom:12px;">Bem-vindo, Jogador!</p>

      <p style="font-size:0.8rem;font-weight:700;">Modo de jogo</p>
      <div id="opts-mode" class="row"></div>

      <div id="ai-box">
        <p style="font-size:0.8rem;font-weight:700;">Adversário (Gatos)</p>
        <div id="opts-bot" class="row"></div>
        <p style="font-size:0.8rem;font-weight:700;">Dificuldade da IA</p>
        <div id="opts-diff" class="row"></div>
      </div>

      <div class="grid2" style="margin-top:6px;">
        <button id="btn-play" class="btn ok" style="grid-column:span 2;padding:13px;">▶ Jogar</button>
        <button class="btn sec" onclick="openScreen('scr-custom')">🐱 Personalizar</button>
        <button class="btn sec" onclick="openScreen('scr-themes')">🎨 Temas</button>
        <button class="btn sec" onclick="openScreen('scr-config')">⚙ Configurações</button>
        <button class="btn sec" onclick="openScreen('scr-credits')">✨ Créditos</button>
      </div>
    </div>
  </section>

  <!-- 5. TEMAS -->
  <section id="scr-themes" class="screen">
    <div class="card">
      <h2>Temas do Cenário e Tabuleiro</h2>
      <p style="font-size:0.82rem;margin-bottom:8px;">Vitórias desbloqueiam novos temas e gatos!</p>
      <div id="list-themes" class="grid2"></div>
      <button class="btn full" onclick="openScreen('scr-menu')">Voltar ao Menu</button>
    </div>
  </section>

  <!-- 6. CONFIGURAÇÕES -->
  <section id="scr-config" class="screen">
    <div class="card">
      <h2>Configurações</h2>
      <div class="row">
        <button id="btn-tog-sound" class="btn sec">🔊 Sons: ON</button>
        <button id="btn-tog-music" class="btn sec">🎵 Música: ON</button>
        <button id="btn-tog-timer" class="btn sec">⏱ Cronômetro: OFF</button>
        <button id="btn-tog-cam" class="btn sec">📷 Visão: Inclinada</button>
      </div>
      <button class="btn full" onclick="openScreen('scr-menu')">Voltar ao Menu</button>
    </div>
  </section>

  <!-- 7. CRÉDITOS -->
  <section id="scr-credits" class="screen">
    <div class="card">
      <h2>Créditos</h2>
      <p>Xadrez 3D dos Gatos (Edição Leve) — Desenvolvido com HTML5, Three.js e Web Audio API. Personagens: Sahur, Amora, Romeu e gatos desbloqueáveis.</p>
      <button class="btn full" style="margin-top:14px;" onclick="openScreen('scr-menu')">Voltar ao Menu</button>
    </div>
  </section>

  <!-- PROMOÇÃO DE PEÃO -->
  <div id="promo-bar">
    <button class="btn" onclick="choosePromo('Q')">♛ Rainha</button>
    <button class="btn sec" onclick="choosePromo('R')">♜ Torre</button>
    <button class="btn sec" onclick="choosePromo('B')">♝ Bispo</button>
    <button class="btn sec" onclick="choosePromo('N')">♞ Cavalo</button>
  </div>

  <!-- HUD EM JOGO -->
  <div id="hud">
    <div class="hud-bar">
      <div>
        <strong id="hud-players">Jogador vs Sahur</strong>
        <span id="hud-turn" style="margin-left:8px;color:#9cf0b8;">Vez: Brancas</span>
        <span id="hud-status" style="margin-left:8px;color:#ffd166;"></span>
        <span id="hud-timer" style="margin-left:8px;display:none;">00:00</span>
      </div>
      <div class="hud-actions">
        <button id="btn-pause" class="btn sec">⏸ Pausar</button>
        <button id="btn-restart" class="btn sec">↻ Reiniciar</button>
        <button id="btn-exit" class="btn warn">✕ Sair</button>
      </div>
    </div>

    <div class="hud-bar">
      <div id="hud-captured" style="font-size:0.78rem;color:#c7d0e6;">Capturadas: nenhuma</div>
      <div id="hud-cat-mood" style="font-size:0.78rem;color:#a8b8ff;">😺 Pronto para jogar!</div>
    </div>
  </div>

  <!-- BOTÕES DE CÂMERA (MOBILE & DESKTOP) -->
  <div id="cam-pad" class="cam-pad">
    <button class="btn" title="Girar Esquerda" onclick="camOrbit(-0.25, 0)">⟲</button>
    <button class="btn" title="Girar Direita" onclick="camOrbit(0.25, 0)">⟳</button>
    <button class="btn" title="Inclinar" onclick="camOrbit(0, 0.16)">↕</button>
    <button class="btn" title="Aproximar" onclick="camZoom(-1.4)">＋</button>
    <button class="btn" title="Afastar" onclick="camZoom(1.4)">－</button>
    <button class="btn" title="Alternar Vista" onclick="toggleTopView()">⊤</button>
  </div>

  <!-- FIM DE JOGO -->
  <div id="modal-end">
    <div class="card" style="text-align:center;">
      <h1 id="end-title">Fim de Jogo</h1>
      <p id="end-desc" style="margin:10px 0 16px;"></p>
      <div class="row" style="justify-content:center;">
        <button class="btn ok" onclick="startGame()">Jogar Novamente</button>
        <button class="btn sec" onclick="exitToMenu()">Menu</button>
      </div>
    </div>
  </div>

  <script type="module">
    import * as THREE from 'https://unpkg.com/three@0.162.0/build/three.module.js';

    const COLORS_CAT = [
      { id: 'orange', name: 'Laranja', hex: 0xf48c36 },
      { id: 'black', name: 'Preto', hex: 0x262833 },
      { id: 'white', name: 'Branco', hex: 0xf5f7fc },
      { id: 'gray', name: 'Cinza', hex: 0x8a93a6 },
      { id: 'caramel', name: 'Caramelo', hex: 0xc97b42 },
      { id: 'galaxy', name: 'Galáctico', hex: 0x8a5cf6 }
    ];
    const CLOTHS = ['Sem roupa', 'Manto Real', 'Colete Espacial', 'Cachecol'];
    const ACCS = ['Sem acessório', 'Coroa', 'Óculos', 'Laço'];
    const LOOKS = ['Clássico', 'Fofo', 'Sombrio'];

    const BOTS = [
      { id: 'sahur', name: 'Sahur', desc: 'Gato Laranja Galáctico', hex: 0xf48c36, unlockWins: 0 },
      { id: 'amora', name: 'Amora', desc: 'Gata Preta', hex: 0x262833, unlockWins: 0 },
      { id: 'romeu', name: 'Romeu', desc: 'Gato Branco', hex: 0xf5f7fc, unlockWins: 0 },
      { id: 'luna', name: 'Luna Estelar', desc: 'Gata Desbloqueável', hex: 0x4cc9f0, unlockWins: 1 },
      { id: 'miau_rei', name: 'Imperador Miau', desc: 'Gato Desbloqueável', hex: 0xffb703, unlockWins: 2 }
    ];

    const THEMES = [
      { id: 'galaxy', name: 'Universo Galáctico', bg: 0x090d22, fog: 0x090d22, wTile: 0xdbe3ff, bTile: 0x38417a, pieceW: 0xf7f9ff, pieceB: 0x25283a, light: 0x9ec5ff, mat: 'standard', unlockWins: 0 },
      { id: 'forest', name: 'Floresta Mágica', bg: 0x0c2118, fog: 0x0c2118, wTile: 0xd8f3dc, bTile: 0x2d6a4f, pieceW: 0xfff8e7, pieceB: 0x1b4332, light: 0x95d5b2, mat: 'standard', unlockWins: 0 },
      { id: 'medieval', name: 'Reino Medieval', bg: 0x1d1610, fog: 0x1d1610, wTile: 0xe6ccb2, bTile: 0x7f4f24, pieceW: 0xfaf0e6, pieceB: 0x3b2314, light: 0xffd199, mat: 'standard', unlockWins: 0 },
      { id: 'gold', name: 'Luxo Dourado', bg: 0x17130a, fog: 0x17130a, wTile: 0xfff3c4, bTile: 0x9c6f19, pieceW: 0xffe680, pieceB: 0x2c2212, light: 0xffe066, mat: 'standard', unlockWins: 1 },
      { id: 'neon', name: 'Futurista Neon', bg: 0x090818, fog: 0x090818, wTile: 0x3a3666, bTile: 0x151329, pieceW: 0x4ef2ff, pieceB: 0xff4ecd, light: 0x72efdd, mat: 'standard', unlockWins: 2 },
      { id: 'ice', name: 'Castelo de Gelo', bg: 0x0c1e2e, fog: 0x0c1e2e, wTile: 0xe0fbfc, bTile: 0x3d82ab, pieceW: 0xffffff, pieceB: 0x1d4e6b, light: 0xa8dadc, mat: 'standard', unlockWins: 2 }
    ];

    const state = {
      playerName: 'Jogador',
      catColor: COLORS_CAT[0],
      catCloth: CLOTHS[0],
      catAcc: ACCS[0],
      catLook: LOOKS[0],
      mode: 'ai', // ai | friend | solo
      botId: 'sahur',
      diff: 'medium', // easy | medium | hard
      themeId: 'galaxy',
      wins: Number(localStorage.getItem('cat_chess_wins') || 0),
      sound: true,
      music: true,
      timerOn: false,
      topView: false,
      paused: false,
      elapsed: 0
    };

    // --- ÁUDIO LE
