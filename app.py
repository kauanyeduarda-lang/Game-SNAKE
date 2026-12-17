import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Nosso Universo — Kauany & Kauan",
    page_icon="💗",
    layout="wide",
)

HTML_APP = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>Nosso Universo - Kauany e Kauan</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; -webkit-tap-highlight-color: transparent; }
    html, body {
      width: 100%; height: 100%; overflow: hidden;
      background: #0c081c; color: #fff4fa;
      font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }
    #scene-wrap { position: fixed; inset: 0; z-index: 1; }
    canvas { display: block; width: 100%; height: 100%; touch-action: none; }

    .overlay {
      position: fixed; inset: 0; z-index: 20;
      display: none; align-items: center; justify-content: center;
      padding: 16px; overflow-y: auto;
      background: radial-gradient(circle at top, rgba(138, 63, 184, 0.35), rgba(10, 7, 24, 0.92));
      backdrop-filter: blur(8px);
    }
    .overlay.active { display: flex; }

    .panel {
      width: 100%; max-width: 680px; max-height: 90vh; overflow-y: auto;
      background: rgba(24, 15, 44, 0.92);
      border: 1px solid rgba(255, 168, 218, 0.28);
      border-radius: 22px; padding: 22px;
      box-shadow: 0 20px 60px rgba(0, 0, 0, 0.6), 0 0 32px rgba(255, 115, 185, 0.16);
      animation: popIn 0.25s ease;
    }
    @keyframes popIn {
      from { opacity: 0; transform: translateY(10px) scale(0.98); }
      to { opacity: 1; transform: translateY(0) scale(1); }
    }

    h1 { font-size: 1.75rem; text-align: center; color: #ffbce0; text-shadow: 0 0 18px rgba(255, 128, 196, 0.45); }
    h2 { font-size: 1.2rem; color: #ffd4ec; margin-bottom: 10px; }
    p { font-size: 0.94rem; line-height: 1.5; color: #eadcf5; }

    .subtitle { text-align: center; color: #d5bce8; margin: 6px 0 18px; font-size: 0.95rem; }

    .btn {
      display: inline-flex; align-items: center; justify-content: center; gap: 7px;
      padding: 11px 16px; border: 0; border-radius: 14px; cursor: pointer;
      font-weight: 700; font-size: 0.92rem; color: #fff;
      background: linear-gradient(135deg, #e8559e, #7b4ce2);
      box-shadow: 0 6px 18px rgba(177, 72, 196, 0.35);
      transition: transform 0.14s ease, filter 0.14s ease;
    }
    .btn:hover { filter: brightness(1.08); }
    .btn:active { transform: scale(0.96); }
    .btn.soft { background: rgba(255, 255, 255, 0.1); border: 1px solid rgba(255, 190, 230, 0.25); box-shadow: none; }
    .btn.gold { background: linear-gradient(135deg, #f59e0b, #ec4899); }
    .btn.full { width: 100%; }

    .menu-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 10px; margin-top: 12px; }
    .row { display: flex; flex-wrap: wrap; gap: 8px; margin: 8px 0 14px; }
    .grid2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 12px; }

    .chip {
      padding: 8px 12px; border-radius: 12px; cursor: pointer; font-size: 0.84rem; font-weight: 600;
      background: rgba(255, 255, 255, 0.07); color: #f3e6fc;
      border: 1px solid rgba(255, 195, 232, 0.2);
    }
    .chip.active { background: linear-gradient(135deg, #f062a8, #8a5cf6); border-color: #ffd1ea; color: #fff; }

    .box {
      background: rgba(12, 8, 26, 0.65); border: 1px solid rgba(255, 185, 226, 0.18);
      border-radius: 15px; padding: 13px;
    }

    /* HUD */
    #hud {
      position: fixed; inset: 0; z-index: 10; pointer-events: none;
      display: none; flex-direction: column; justify-content: space-between; padding: 12px;
    }
    #hud.active { display: flex; }

    .top-hud { display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; flex-wrap: wrap; }
    .badge {
      pointer-events: auto;
      background: rgba(22, 13, 40, 0.82); border: 1px solid rgba(255, 175, 222, 0.26);
      border-radius: 14px; padding: 8px 13px; font-size: 0.82rem; backdrop-filter: blur(6px);
    }
    .hud-btns { display: flex; gap: 6px; flex-wrap: wrap; pointer-events: auto; }
    .hud-btns .btn { padding: 8px 11px; font-size: 0.78rem; border-radius: 11px; }

    .bottom-hud { display: flex; flex-direction: column; align-items: center; gap: 8px; }
    .story-card {
      pointer-events: auto; width: 100%; max-width: 720px;
      background: rgba(20, 12, 38, 0.88); border: 1px solid rgba(255, 178, 224, 0.3);
      border-radius: 18px; padding: 13px 16px; backdrop-filter: blur(8px);
    }
    .story-header { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 5px; font-size: 0.8rem; color: #ffbae0; font-weight: 700; }
    .story-text { font-size: 0.92rem; line-height: 1.45; color: #fff5fb; margin-bottom: 10px; }
    .choices { display: flex; flex-wrap: wrap; gap: 8px; }
    .choices .btn { padding: 8px 12px; font-size: 0.82rem; }

    .interact-bar {
      pointer-events: auto; display: flex; gap: 6px; flex-wrap: wrap; justify-content: center;
      max-width: 760px;
    }
    .interact-bar .btn { padding: 7px 11px; font-size: 0.78rem; border-radius: 11px; }

    .toast {
      position: fixed; left: 50%; top: 72px; transform: translateX(-50%); z-index: 30;
      background: rgba(235, 82, 158, 0.92); color: #fff; padding: 8px 16px; border-radius: 999px;
      font-size: 0.84rem; font-weight: 700; display: none; box-shadow: 0 8px 24px rgba(0,0,0,0.4);
    }
    .toast.show { display: block; }
  </style>
</head>
<body>
  <div id="scene-wrap"></div>
  <div id="toast" class="toast"></div>

  <!-- MENU INICIAL -->
  <section id="scr-menu" class="overlay active">
    <div class="panel">
      <h1>💗 Nosso Universo</h1>
      <p class="subtitle">Uma aventura romântica 3D de <strong>Kauany</strong> &amp; <strong>Kauan</strong></p>
      <div class="box" style="margin-bottom:14px;">
        <p id="menu-summary"><strong>Introdução:</strong> Kauany e Kauan embarcam em uma viagem mágica por cenários cheios de luz, surpresas e carinho.</p>
      </div>
      <div class="menu-grid">
        <button id="btn-start" class="btn gold">✨ Começar Aventura</button>
        <button id="btn-continue" class="btn">▶ Continuar</button>
        <button class="btn soft" onclick="openPanel('scr-custom')">👗 Personalizar Casal</button>
        <button class="btn soft" onclick="openPanel('scr-scenes')">🌸 Cenários</button>
        <button class="btn soft" onclick="openPanel('scr-album')">🏆 Conquistas &amp; Itens</button>
        <button class="btn soft" onclick="openPanel('scr-audio')">🎵 Áudio &amp; Controles</button>
      </div>
      <div class="row" style="margin-top:12px;justify-content:space-between;">
        <button class="btn soft" style="padding:8px 12px;font-size:0.8rem;" onclick="resetSave()">↻ Reiniciar Progresso</button>
        <span id="save-status" style="font-size:0.78rem;color:#cfaee8;align-self:center;">Salvamento automático ativo</span>
      </div>
    </div>
  </section>

  <!-- PERSONALIZAÇÃO -->
  <section id="scr-custom" class="overlay">
    <div class="panel">
      <h2>👗 Personalizar Kauany &amp; Kauan</h2>
      <div class="grid2">
        <div class="box">
          <p style="font-weight:700;color:#ffc4e4;">Kauany (Pele parda • Cabelo liso escuro médio)</p>
          <p style="font-size:0.78rem;margin-top:6px;">Roupa</p>
          <div id="k-cloth" class="row"></div>
          <p style="font-size:0.78rem;">Cor da roupa</p>
          <div id="k-color" class="row"></div>
          <p style="font-size:0.78rem;">Penteado / Acessório / Sapato</p>
          <div id="k-hair" class="row"></div>
          <div id="k-acc" class="row"></div>
          <div id="k-shoe" class="row"></div>
        </div>
        <div class="box">
          <p style="font-weight:700;color:#bae6fd;">Kauan (Pele branca • Cabelo liso escuro)</p>
          <p style="font-size:0.78rem;margin-top:6px;">Roupa</p>
          <div id="m-cloth" class="row"></div>
          <p style="font-size:0.78rem;">Cor da roupa</p>
          <div id="m-color" class="row"></div>
          <p style="font-size:0.78rem;">Penteado / Acessório / Sapato</p>
          <div id="m-hair" class="row"></div>
          <div id="m-acc" class="row"></div>
          <div id="m-shoe" class="row"></div>
        </div>
      </div>
      <button class="btn full" style="margin-top:14px;" onclick="openPanel(null)">💗 Salvar e Voltar</button>
    </div>
  </section>

  <!-- CENÁRIOS -->
  <section id="scr-scenes" class="overlay">
    <div class="panel">
      <h2>🌸 Escolher Cenário 3D</h2>
      <p style="font-size:0.84rem;margin-bottom:10px;">Explore qualquer um dos 8 cenários românticos com Kauany e Kauan:</p>
      <div id="scenes-list" class="menu-grid"></div>
      <button class="btn full" style="margin-top:14px;" onclick="openPanel(null)">Voltar</button>
    </div>
  </section>

  <!-- CONQUISTAS & COLECIONÁVEIS -->
  <section id="scr-album" class="overlay">
    <div class="panel">
      <h2>🏆 Conquistas &amp; Itens Colecionáveis</h2>
      <div class="box" style="margin-bottom:12px;">
        <p><strong>Pontuação do Amor:</strong> <span id="alb-score">0</span> pts • <strong>Final Atual:</strong> <span id="alb-ending">Em andamento</span></p>
        <p style="margin-top:6px;"><strong>Itens Colecionáveis:</strong> <span id="alb-items">Nenhum ainda</span></p>
      </div>
      <div id="alb-ach" class="grid2"></div>
      <button class="btn full" style="margin-top:14px;" onclick="openPanel(null)">Voltar</button>
    </div>
  </section>

  <!-- ÁUDIO & CONTROLES -->
  <section id="scr-audio" class="overlay">
    <div class="panel">
      <h2>🎵 Áudio &amp; Controles</h2>
      <div class="row">
        <button id="tog-music" class="btn">🎶 Música Romântica: ON</button>
        <button id="tog-sfx" class="btn">🔔 Efeitos Sonoros: ON</button>
      </div>
      <div class="box">
        <p><strong>Computador:</strong> Arraste para girar a câmera, role para zoom, use WASD/Setas para andar juntos e Espaço para abraçar.</p>
        <p style="margin-top:6px;"><strong>Celular / Touch:</strong> Toque nos botões de interação, deslize para girar a câmera e use os controles na tela.</p>
      </div>
      <button class="btn full" style="margin-top:14px;" onclick="openPanel(null)">Voltar</button>
    </div>
  </section>

  <!-- HUD DURANTE A AVENTURA -->
  <div id="hud">
    <div class="top-hud">
      <div class="badge">
        <div><strong>💗 Kauany &amp; Kauan</strong> • <span id="hud-scene">Jardim Mágico</span></div>
        <div style="margin-top:3px;color:#ffd0ea;">
          Cap. <span id="hud-chap">1</span> • Pontos: <strong id="hud-pts">0</strong> • Itens: <span id="hud-items">0</span>/6
        </div>
      </div>
      <div class="hud-btns">
        <button class="btn soft" onclick="openPanel('scr-scenes')">🌸 Cenários</button>
        <button class="btn soft" onclick="openPanel('scr-custom')">👗 Visual</button>
        <button class="btn soft" onclick="openPanel('scr-album')">🏆 Álbum</button>
        <button class="btn soft" onclick="openPanel('scr-menu')">🏠 Menu</button>
      </div>
    </div>

    <div class="bottom-hud">
      <div class="interact-bar">
        <button class="btn soft" onclick="doAction('walk')">🚶 Andar Juntos</button>
        <button class="btn soft" onclick="doAction('hands')">🤝 Dar as Mãos</button>
        <button class="btn soft" onclick="doAction('hug')">🤗 Abraçar</button>
        <button class="btn soft" onclick="doAction('gift')">🎁 Trocar Presente</button>
        <button class="btn soft" onclick="doAction('talk')">💬 Conversar</button>
        <button class="btn soft" onclick="doAction('photo')">📸 Foto Juntos</button>
        <button class="btn soft" onclick="doAction('dance')">💃 Dançar</button>
        <button class="btn soft" onclick="doAction('sky')">✨ Observar Céu</button>
      </div>

      <div class="story-card">
        <div class="story-header">
          <span id="story-chapter-title">Capítulo 1 — O Encontro no Jardim Mágico</span>
          <span id="story-mission">Missão: Encontre a Flor Estelar e faça um gesto carinhoso</span>
        </div>
        <div id="story-text" class="story-text"></div>
        <div id="story-choices" class="choices"></div>
      </div>
    </div>
  </div>

  <script type="module">
    import * as THREE from 'https://unpkg.com/three@0.162.0/build/three.module.js';

    const SCENES = [
      { id: 'garden', name: 'Jardim Mágico', bg: 0x1a1036, ground: 0x2b4c3f, accent: 0xff85c0, light: 0xffd6ec },
      { id: 'beach', name: 'Praia ao Pôr do Sol', bg: 0x3b1842, ground: 0xf2c68d, accent: 0xff7b54, light: 0xffb38a },
      { id: 'forest', name: 'Floresta Encantada', bg: 0x0b241d, ground: 0x1d4d3b, accent: 0x72efdd, light: 0xb8f2e6 },
      { id: 'castle', name: 'Castelo Romântico', bg: 0x24133d, ground: 0x563c78, accent: 0xffb5e8, light: 0xfbe7c6 },
      { id: 'city', name: 'Cidade Iluminada à Noite', bg: 0x090d24, ground: 0x1c2242, accent: 0x64dfdf, light: 0x90e0ef },
      { id: 'galaxy', name: 'Céu Galáctico Cheio de Estrelas', bg: 0x070517, ground: 0x1c123b, accent: 0xc77dff, light: 0xe0aaff },
      { id: 'room', name: 'Quarto Aconchegante', bg: 0x2b192e, ground: 0x6b4256, accent: 0xff9ebb, light: 0xffe5d9 },
      { id: 'park', name: 'Parque de Diversões', bg: 0x191238, ground: 0x2e2759, accent: 0xffd166, light: 0xffb3c6 }
    ];

    const CLOTHS_K = ['Vestido Floral', 'Conjunto Romântico', 'Blusa & Saia'];
    const CLOTHS_M = ['Camisa Casual', 'Moletom Estilo', 'Blazer Moderno'];
    const COLORS_OPT = [
      { label: 'Rosa', hex: 0xff70a6 },
      { label: 'Lilás', hex: 0xb583f7 },
      { label: 'Azul Céu', hex: 0x64dfdf },
      { label: 'Vinho', hex: 0xb5175b },
      { label: 'Branco', hex: 0xf8f9fa }
    ];
    const HAIRS = ['Liso Solto', 'Meio Preso', 'Franja Delicada'];
    const ACCS = ['Nenhum', 'Colar Coração', 'Brinco Estrela', 'Faixa'];
    const SHOES = ['Tênis', 'Sapatilha', 'Bota'];

    const CHAPTERS = [
      {
        num: 1,
        title: 'Capítulo 1 — O Encontro no Jardim Mágico',
        mission: 'Missão: Colha a Flor Estelar e dê as mãos',
        scene: 'garden',
        item: 'Flor Estelar',
        text: 'Kauany sorri ao ver as luzes suaves do Jardim Mágico enquanto Kauan se aproxima com carinho. O que vocês querem fazer primeiro?',
        choices: [
          { label: 'Pegar a Flor Estelar e dar as mãos (+25 pts)', pts: 25, item: 'Flor Estelar', next: 1, tag: 'sweet' },
          { label: 'Explorar o caminho das lanternas (+15 pts)', pts: 15, item: 'Lanterna de Luz', next: 1, tag: 'adventurous' }
        ]
      },
      {
        num: 2,
        title: 'Capítulo 2 — Brisa da Praia ao Pôr do Sol',
        mission: 'Missão: Encontre a Concha Perolada e tirem uma foto',
        scene: 'beach',
        item: 'Concha Perolada',
        text: 'O céu fica rosa e dourado sobre o mar. Kauan segura a mão de Kauany perto das ondas tranquilas.',
        choices: [
          { label: 'Guardar a Concha Perolada e tirar foto (+30 pts)', pts: 30, item: 'Concha Perolada', next: 2, tag: 'sweet' },
          { label: 'Caminhar até o pier ao entardecer (+20 pts)', pts: 20, item: 'Estrela do Mar', next: 2, tag: 'adventurous' }
        ]
      },
      {
        num: 3,
        title: 'Capítulo 3 — O Portal da Floresta & Castelo',
        mission: 'Missão: Encontre o Cristal do Coração',
        scene: 'castle',
        item: 'Cristal do Coração',
        text: 'Entre árvores brilhantes e torres de um castelo romântico, uma surpresa escondida aguarda o casal.',
        choices: [
          { label: 'Abrir o baú do Cristal do Coração (+35 pts)', pts: 35, item: 'Cristal do Coração', next: 3, tag: 'sweet' },
          { label: 'Dançar no pátio iluminado (+25 pts)', pts: 25, item: 'Chave Dourada', next: 3, tag: 'adventurous' }
        ]
      },
      {
        num: 4,
        title: 'Capítulo 4 — Noite na Cidade, Parque e Céu Galáctico',
        mission: 'Missão: Faça um pedido sob as estrelas e escolha o final',
        scene: 'galaxy',
        item: 'Estrela Cadente',
        text: 'Das luzes da cidade e da roda-gigante até o céu galáctico, Kauany e Kauan vivem o momento mais especial de Nosso Universo.',
        choices: [
          { label: 'Final Eterno: Promessa sob as Estrelas (+50 pts)', pts: 50, item: 'Estrela Cadente', ending: 'Final Eterno — Nosso Universo Iluminado' },
          { label: 'Final Aventura: Viagem sem Fim pelo Cosmos (+45 pts)', pts: 45, item: 'Bússola Cósmica', ending: 'Final Aventura — Exploradores do Amor' }
        ]
      }
    ];

    const ACHIEVEMENTS = [
      { id: 'first_hug', name: 'Abraço Apertado', desc: 'Abracem-se durante a aventura' },
      { id: 'collector', name: 'Caçadores de Memórias', desc: 'Colete 3 ou mais itens' },
      { id: 'photo_star', name: 'Casal Fotogênico', desc: 'Tire uma foto juntos' },
      { id: 'ending_reached', name: 'Nosso Final Feliz', desc: 'Complete o Capítulo 4' }
    ];

    const SAVE_KEY = 'nosso_universo_kauany_kauan_v1';

    const state = {
      chapterIdx: 0,
      sceneId: 'garden',
      points: 0,
      items: [],
      achievements: [],
      ending: null,
      sweetCount: 0,
      musicOn: true,
      sfxOn: true,
      couplePos: { x: 0, z: 0 },
      holdingHands: false,
      kauany: { cloth: 0, color: 0, hair: 0, acc: 1, shoe: 0 },
      kauan: { cloth: 0, color: 2, hair: 0, acc: 1, shoe: 0 }
    };

    function saveGame() {
      try {
        localStorage.setItem(SAVE_KEY, JSON.stringify(state));
        document.getElementById('save-status').textContent = 'Progresso salvo no navegador';
      } catch (_) {}
    }

    function loadGame() {
      try {
        const raw = localStorage.getItem(SAVE_KEY);
        if (!raw) return;
        const parsed = JSON.parse(raw);
        Object.assign(state, parsed);
      } catch (_) {}
    }

    window.resetSave = () => {
      localStorage.removeItem(SAVE_KEY);
      state.chapterIdx = 0; state.sceneId = 'garden'; state.points = 0;
      state.items = []; state.achievements = []; state.ending = null; state.sweetCount = 0;
      state.couplePos = { x: 0, z: 0 }; state.holdingHands = false;
      applyScene(state.sceneId);
      rebuildCharacters();
      updateHUD();
      toast('Progresso reiniciado!');
    };

    function toast(msg) {
      const el = document.getElementById('toast');
      el.textContent = msg;
      el.classList.add('show');
      clearTimeout(toast._t);
      toast._t = setTimeout(() => el.classList.remove('show'), 2200);
    }

    function unlockAch(id, title) {
      if (!state.achievements.includes(id)) {
        state.achievements.push(id);
        toast(`🏆 Conquista: ${title}!`);
        saveGame();
      }
    }

    // --- ÁUDIO ROMÂNTICO (WEB AUDIO API) ---
    let actx = null;
    function initAudio() {
      if (!actx && (window.AudioContext || window.webkitAudioContext)) {
        actx = new (window.AudioContext || window.webkitAudioContext)();
      }
      if (actx && actx.state === 'suspended') actx.resume().catch(() => {});
    }
    function sfx(freq = 587.33, dur = 0.14, type = 'sine', vol = 0.05) {
      if (!state.sfxOn) return;
      initAudio();
      if (!actx) return;
      const o = actx.createOscillator();
      const g = actx.createGain();
      o.type = type; o.frequency.value = freq;
      g.gain.setValueAtTime(vol, actx.currentTime);
      g.gain.exponentialRampToValueAtTime(0.001, actx.currentTime + dur);
      o.connect(g); g.connect(actx.destination);
      o.start(); o.stop(actx.currentTime + dur);
    }

    const romanticNotes = [523.25, 659.25, 783.99, 659.25, 587.33, 493.88, 523.25, 392.0];
    let mStep = 0;
    setInterval(() => {
      if (!state.musicOn) return;
      sfx(romanticNotes[mStep++ % romanticNotes.length], 0.28, 'sine', 0.018);
    }, 520);

    // --- THREE.JS CENÁRIOS E PERSONAGENS 3D ---
    const wrap = document.getElementById('scene-wrap');
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(45, innerWidth / innerHeight, 0.1, 150);
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 1.5));
    renderer.setSize(innerWidth, innerHeight);
    renderer.shadowMap.enabled = true;
    wrap.appendChild(renderer.domElement);

    const hemi = new THREE.HemisphereLight(0xffd6ec, 0x261742, 1.0);
    const dirLight = new THREE.DirectionalLight(0xfff0f8, 1.15);
    dirLight.position.set(8, 14, 10);
    dirLight.castShadow = true;
    scene.add(hemi, dirLight);

    const envGroup = new THREE.Group();
    const coupleGroup = new THREE.Group();
    const heartBursts = [];
    scene.add(envGroup, coupleGroup);

    const groundMat = new THREE.MeshStandardMaterial({ color: 0x2b4c3f, roughness: 0.75 });
    const groundMesh = new THREE.Mesh(new THREE.CircleGeometry(28, 40), groundMat);
    groundMesh.rotation.x = -Math.PI / 2;
    groundMesh.receiveShadow = true;
    scene.add(groundMesh);

    function applyScene(id) {
      state.sceneId = id;
      const sc = SCENES.find(s => s.id === id) || SCENES[0];
      scene.background = new THREE.Color(sc.bg);
      scene.fog = new THREE.FogExp2(sc.bg, 0.022);
      groundMat.color.setHex(sc.ground);
      dirLight.color.setHex(sc.light);

      while (envGroup.children.length) envGroup.remove(envGroup.children[0]);

      // Estrelas / partículas discretas
      const starGeo = new THREE.SphereGeometry(0.08, 6, 6);
      const starMat = new THREE.MeshBasicMaterial({ color: sc.accent });
      for (let i = 0; i < 36; i++) {
        const a = (i / 36) * Math.PI * 2;
        const rad = 5 + (i % 5) * 2.2;
        const m = new THREE.Mesh(starGeo, starMat);
        m.position.set(Math.cos(a) * rad, 1.2 + (i % 4) * 1.4, Math.sin(a) * rad);
        envGroup.add(m);
      }

      // Elementos temáticos por cenário
      const propMat = new THREE.MeshStandardMaterial({ color: sc.accent, roughness: 0.45 });
      if (id === 'castle') {
        const tower = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.4, 5.5, 12), new THREE.MeshStandardMaterial({ color: 0xf4e8ff }));
        tower.position.set(-5, 2.75, -5);
        envGroup.add(tower);
      } else if (id === 'park') {
        const wheel = new THREE.Mesh(new THREE.TorusGeometry(2.6, 0.1, 8, 24), propMat);
        wheel.position.set(5, 3.2, -5);
        envGroup.add(wheel);
      } else if (id === 'beach') {
        const sea = new THREE.Mesh(new THREE.PlaneGeometry(60, 20), new THREE.MeshStandardMaterial({ color: 0x3a86ff, roughness: 0.2 }));
        sea.rotation.x = -Math.PI / 2;
        sea.position.set(0, -0.05, -14);
        envGroup.add(sea);
      } else {
        const treeMat = new THREE.MeshStandardMaterial({ color: 0x2d6a4f, roughness: 0.8 });
        for (let i = 0; i < 6; i++) {
          const ang = (i / 6) * Math.PI * 2;
          const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.22, 1.2, 8), new THREE.MeshStandardMaterial({ color: 0x6f4518 }));
          trunk.position.set(Math.cos(ang) * 6.5, 0.6, Math.sin(ang) * 6.5);
          const crown = new THREE.Mesh(new THREE.ConeGeometry(0.9, 2.1, 8), treeMat);
          crown.position.set(Math.cos(ang) * 6.5, 2.1, Math.sin(ang) * 6.5);
          envGroup.add(trunk, crown);
        }
      }
      updateHUD();
    }

    let kauanyMesh = null;
    let kauanMesh = null;

    function buildPerson3D({ skinHex, hairHex, cfg, isFemale }) {
      const g = new THREE.Group();
      const skinMat = new THREE.MeshStandardMaterial({ color: skinHex, roughness: 0.55 });
      const hairMat = new THREE.MeshStandardMaterial({ color: hairHex, roughness: 0.65 });
      const clothHex = COLORS_OPT[cfg.color]?.hex || 0xff70a6;
      const clothMat = new THREE.MeshStandardMaterial({ color: clothHex, roughness: 0.45 });
      const shoeMat = new THREE.MeshStandardMaterial({ color: 0x2b2238, roughness: 0.6 });

      // Pernas e sapatos
      const legL = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.1, 0.65, 10), skinMat);
      legL.position.set(-0.14, 0.35, 0);
      const legR = legL.clone(); legR.position.x = 0.14;
      const shoeL = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.12, 0.26), shoeMat);
      shoeL.position.set(-0.14, 0.06, 0.04);
      const shoeR = shoeL.clone(); shoeR.position.x = 0.14;

      // Tronco / Roupa
      const torsoGeo = cfg.cloth === 0 && isFemale
        ? new THREE.ConeGeometry(0.36, 0.88, 12)
        : new THREE.CylinderGeometry(0.24, 0.27, 0.85, 12);
      const torso = new THREE.Mesh(torsoGeo, clothMat);
      torso.position.y = 1.05;
      torso.castShadow = true;

      // Cabeça e cabelo liso escuro
      const head = new THREE.Mesh(new THREE.SphereGeometry(0.27, 14, 14), skinMat);
      head.position.y = 1.72;
      head.castShadow = true;

      const hairCap = new THREE.Mesh(new THREE.SphereGeometry(0.285, 14, 12, 0, Math.PI * 2, 0, Math.PI * 0.65), hairMat);
      hairCap.position.set(0, 1.75, -0.02);

      const hairLen = isFemale ? 0.62 : 0.34;
      const hairBack = new THREE.Mesh(new THREE.BoxGeometry(0.46, hairLen, 0.2), hairMat);
      hairBack.position.set(0, 1.72 - hairLen * 0.42, -0.14);

      // Braços
      const armL = new THREE.Mesh(new THREE.CylinderGeometry(0.08, 0.07, 0.62, 8), skinMat);
      armL.position.set(-0.34, 1.12, 0);
      const armR = armL.clone(); armR.position.x = 0.34;

      g.add(legL, legR, shoeL, shoeR, torso, head, hairCap, hairBack, armL, armR);
      g.userData = { armL, armR, head };

      if (cfg.acc === 1) {
        const pendant = new THREE.Mesh(new THREE.SphereGeometry(0.06, 8, 8), new THREE.MeshStandardMaterial({ color: 0xffd166 }));
        pendant.position.set(0, 1.38, 0.24);
        g.add(pendant);
      } else if (cfg.acc === 2) {
        const star = new THREE.Mesh(new THREE.OctahedronGeometry(0.07), new THREE.MeshStandardMaterial({ color: 0x72efdd }));
        star.position.set(0.29, 1.7, 0.04);
        g.add(star);
      }

      return g;
    }

    function rebuildCharacters() {
      while (coupleGroup.children.length) coupleGroup.remove(coupleGroup.children[0]);
      // Kauany: pele parda (#9c6644), cabelo liso escuro (#1b141a)
      kauanyMesh = buildPerson3D({ skinHex: 0x9c6644, hairHex: 0x1b141a, cfg: state.kauany, isFemale: true });
      // Kauan: pele branca (#f3d2be), cabelo liso escuro (#18151c)
      kauanMesh = buildPerson3D({ skinHex: 0xf3d2be, hairHex: 0x18151c, cfg: state.kauan, isFemale: false });

      coupleGroup.add(kauanyMesh, kauanMesh);
      positionCouple();
    }

    function positionCouple() {
      const gap = state.holdingHands ? 0.52 : 1.05;
      if (kauanyMesh) kauanyMesh.position.set(state.couplePos.x - gap * 0.5, 0, state.couplePos.z);
      if (kauanMesh) kauanMesh.position.set(state.couplePos.x + gap * 0.5, 0, state.couplePos.z);
    }

    function spawnHearts() {
      const hGeo = new THREE.SphereGeometry(0.09, 8, 8);
      const hMat = new THREE.MeshBasicMaterial({ color: 0xff70a6 });
      for (let i = 0; i < 10; i++) {
        const m = new THREE.Mesh(hGeo, hMat);
        m.position.set(state.couplePos.x + (Math.random() - 0.5) * 1.4, 1.4 + Math.random() * 0.6, state.couplePos.z + (Math.random() - 0.5) * 1.4);
        scene.add(m);
        heartBursts.push({ mesh: m, vy: 1.1 + Math.random() * 0.8, life: 1.0 });
      }
    }

    // --- INTERAÇÕES DO CASAL ---
    let animMode = 'idle';
    let animTimer = 0;

    window.doAction = (act) => {
      sfx(659.25, 0.12, 'triangle', 0.06);
      animMode = act;
      animTimer = 1.6;
      spawnHearts();

      if (act === 'walk') {
        state.couplePos.z -= 0.45;
        state.points += 5;
        toast('🚶 Kauany e Kauan caminham juntos!');
      } else if (act === 'hands') {
        state.holdingHands = !state.holdingHands;
        state.points += 5;
        toast(state.holdingHands ? '🤝 De mãos dadas!' : 'Mãos soltas');
      } else if (act === 'hug') {
        state.holdingHands = true;
        state.points += 10;
        unlockAch('first_hug', 'Abraço Apertado');
        toast('🤗 Um abraço bem carinhoso!');
      } else if (act === 'gift') {
        state.points += 12;
        toast('🎁 Kauan e Kauany trocam um presente especial!');
      } else if (act === 'talk') {
        state.points += 5;
        toast('💬 "Amo viver cada momento ao seu lado!"');
      } else if (act === 'photo') {
        state.points += 10;
        unlockAch('photo_star', 'Casal Fotogênico');
        toast('📸 Foto registrada em Nosso Universo!');
      } else if (act === 'dance') {
        state.points += 10;
        toast('💃 Dançando sob as luzes do cenário!');
      } else if (act === 'sky') {
        state.points += 8;
        toast('✨ Observando o céu juntos...');
      }
      positionCouple();
      updateHUD();
      saveGame();
    };

    // --- HISTÓRIA E ESCOLHAS ---
    function renderStory() {
      const ch = CHAPTERS[Math.min(state.chapterIdx, CHAPTERS.length - 1)];
      document.getElementById('story-chapter-title').textContent = ch.title;
      document.getElementById('story-mission').textContent = ch.mission;

      if (state.ending) {
        document.getElementById('story-text').textContent =
          `💗 ${state.ending}! Pontos finais: ${state.points} • Itens coletados: ${state.items.length}/6.`;
        const box = document.getElementById('story-choices');
        box.innerHTML = '';
        const b = document.createElement('button');
        b.className = 'btn gold';
        b.textContent = '✨ Recomeçar História';
        b.onclick = () => {
          state.chapterIdx = 0; state.ending = null; state.points = 0; state.items = [];
          applyScene(CHAPTERS[0].scene);
          renderStory(); updateHUD(); saveGame();
        };
        box.appendChild(b);
        return;
      }

      document.getElementById('story-text').textContent = ch.text;
      const box = document.getElementById('story-choices');
      box.innerHTML = '';
      ch.choices.forEach(c => {
        const btn = document.createElement('button');
        btn.className = 'btn';
        btn.textContent = c.label;
        btn.onclick = () => {
          sfx(783.99, 0.16, 'sine', 0.06);
          spawnHearts();
          state.points += c.pts;
          if (c.item && !state.items.includes(c.item)) state.items.push(c.item);
          if (c.tag === 'sweet') state.sweetCount += 1;
          if (state.items.length >= 3) unlockAch('collector', 'Caçadores de Memórias');

          if (c.ending) {
            state.ending = c.ending;
            unlockAch('ending_reached', 'Nosso Final Feliz');
          } else if (typeof c.next === 'number') {
            state.chapterIdx = c.next;
            const nextCh = CHAPTERS[state.chapterIdx];
            if (nextCh) applyScene(nextCh.scene);
          }
          renderStory();
          updateHUD();
          saveGame();
        };
        box.appendChild(btn);
      });
    }

    function updateHUD() {
      const sc = SCENES.find(s => s.id === state.sceneId) || SCENES[0];
      document.getElementById('hud-scene').textContent = sc.name;
      document.getElementById('hud-chap').textContent = String(state.chapterIdx + 1);
      document.getElementById('hud-pts').textContent = String(state.points);
      document.getElementById('hud-items').textContent = String(state.items.length);
    }

    // --- MENUS E PERSONALIZAÇÃO UI ---
    window.openPanel = (id) => {
      sfx(523.25, 0.07, 'sine', 0.04);
      document.querySelectorAll('.overlay').forEach(o => o.classList.remove('active'));
      const hud = document.getElementById('hud');
      if (id) {
        document.getElementById(id).classList.add('active');
        hud.classList.remove('active');
        if (id === 'scr-scenes') renderScenesGrid();
        if (id === 'scr-album') renderAlbum();
      } else {
        hud.classList.add('active');
        renderStory();
        updateHUD();
      }
    };

    function makeChipGroup(elId, labels, getVal, setVal) {
      const el = document.getElementById(elId);
      el.innerHTML = '';
      labels.forEach((lbl, idx) => {
        const b = document.createElement('button');
        b.type = 'button';
        b.className = 'chip' + (getVal() === idx ? ' active' : '');
        b.textContent = lbl;
        b.onclick = () => {
          setVal(idx);
          rebuildCharacters();
          saveGame();
          makeChipGroup(elId, labels, getVal, setVal);
        };
        el.appendChild(b);
      });
    }

    function initCustomPanel() {
      const cNames = COLORS_OPT.map(x => x.label);
      makeChipGroup('k-cloth', CLOTHS_K, () => state.kauany.cloth, v => state.kauany.cloth = v);
      makeChipGroup('k-color', cNames, () => state.kauany.color, v => state.kauany.color = v);
      makeChipGroup('k-hair', HAIRS, () => state.kauany.hair, v => state.kauany.hair = v);
      makeChipGroup('k-acc', ACCS, () => state.kauany.acc, v => state.kauany.acc = v);
      makeChipGroup('k-shoe', SHOES, () => state.kauany.shoe, v => state.kauany.shoe = v);

      makeChipGroup('m-cloth', CLOTHS_M, () => state.kauan.cloth, v => state.kauan.cloth = v);
      makeChipGroup('m-color', cNames, () => state.kauan.color, v => state.kauan.color = v);
      makeChipGroup('m-hair', HAIRS, () => state.kauan.hair, v => state.kauan.hair = v);
      makeChipGroup('m-acc', ACCS, () => state.kauan.acc, v => state.kauan.acc = v);
      makeChipGroup('m-shoe', SHOES, () => state.kauan.shoe, v => state.kauan.shoe = v);
    }

    function renderScenesGrid() {
      const box = document.getElementById('scenes-list');
      box.innerHTML = '';
      SCENES.forEach(sc => {
        const b = document.createElement('button');
        b.className = 'chip' + (state.sceneId === sc.id ? ' active' : '');
        b.textContent = sc.name;
        b.onclick = () => {
          applyScene(sc.id);
          saveGame();
          renderScenesGrid();
          toast(`Cenário: ${sc.name}`);
        };
        box.appendChild(b);
      });
    }

    function renderAlbum() {
      document.getElementById('alb-score').textContent = String(state.points);
      document.getElementById('alb-ending').textContent = state.ending || 'Em andamento';
      document.getElementById('alb-items').textContent = state.items.length ? state.items.join(', ') : 'Nenhum ainda';
      const box = document.getElementById('alb-ach');
      box.innerHTML = '';
      ACHIEVEMENTS.forEach(a => {
        const unlocked = state.achievements.includes(a.id);
        const d = document.createElement('div');
        d.className = 'box';
        d.style.opacity = unlocked ? '1' : '0.55';
        d.innerHTML = `<strong>${unlocked ? '✅' : '🔒'} ${a.name}</strong><p style="font-size:0.8rem;margin-top:4px;">${a.desc}</p>`;
        box.appendChild(d);
      });
    }

    document.getElementById('btn-start').onclick = () => {
      initAudio();
      state.chapterIdx = 0; state.ending = null;
      applyScene(CHAPTERS[0].scene);
      openPanel(null);
    };
    document.getElementById('btn-continue').onclick = () => {
      initAudio();
      applyScene(state.sceneId);
      openPanel(null);
    };
    document.getElementById('tog-music').onclick = (e) => {
      state.musicOn = !state.musicOn;
      e.target.textContent = `🎶 Música Romântica: ${state.musicOn ? 'ON' : 'OFF'}`;
      saveGame();
    };
    document.getElementById('tog-sfx').onclick = (e) => {
      state.sfxOn = !state.sfxOn;
      e.target.textContent = `🔔 Efeitos Sonoros: ${state.sfxOn ? 'ON' : 'OFF'}`;
      saveGame();
    };

    // --- CÂMERA & TECLADO/TOQUE ---
    let camYaw = 0.25, camPitch = 0.42, camDist = 6.2;
    let dragging = false, lx = 0, ly = 0;
    const keys = {};

    function updateCamera() {
      const tx = state.couplePos.x;
      const tz = state.couplePos.z;
      const y = Math.sin(camPitch) * camDist + 1.1;
      const r = Math.cos(camPitch) * camDist;
      camera.position.set(tx + Math.sin(camYaw) * r, y, tz + Math.cos(camYaw) * r);
      camera.lookAt(tx, 1.05, tz);
    }

    renderer.domElement.addEventListener('pointerdown', e => { dragging = true; lx = e.clientX; ly = e.clientY; });
    renderer.domElement.addEventListener('pointermove', e => {
      if (!dragging) return;
      camYaw -= (e.clientX - lx) * 0.008;
      camPitch = Math.max(0.12, Math.min(1.1, camPitch + (e.clientY - ly) * 0.006));
      lx = e.clientX; ly = e.clientY;
    });
    window.addEventListener('pointerup', () => { dragging = false; });
    renderer.domElement.addEventListener('wheel', e => {
      camDist = Math.max(3.2, Math.min(12, camDist + e.deltaY * 0.004));
    }, { passive: true });

    window.addEventListener('keydown', e => {
      keys[e.key.toLowerCase()] = true;
      if (e.code === 'Space' && document.getElementById('hud').classList.contains('active')) {
        e.preventDefault();
        doAction('hug');
      }
    });
    window.addEventListener('keyup', e => { keys[e.key.toLowerCase()] = false; });

    addEventListener('resize', () => {
      camera.aspect = innerWidth / innerHeight;
      camera.updateProjectionMatrix();
      renderer.setSize(innerWidth, innerHeight);
    });

    loadGame();
    initCustomPanel();
    applyScene(state.sceneId);
    rebuildCharacters();

    let prev = performance.now();
    function loop(now) {
      requestAnimationFrame(loop);
      const dt = Math.min(0.05, (now - prev) / 1000);
      prev = now;

      if (document.getElementById('hud').classList.contains('active')) {
        const spd = 2.4 * dt;
        let moved = false;
        if (keys['w'] || keys['arrowup']) { state.couplePos.z -= spd; moved = true; }
        if (keys['s'] || keys['arrowdown']) { state.couplePos.z += spd; moved = true; }
        if (keys['a'] || keys['arrowleft']) { state.couplePos.x -= spd; moved = true; }
        if (keys['d'] || keys['arrowright']) { state.couplePos.x += spd; moved = true; }
        if (moved) positionCouple();
      }

      if (animTimer > 0) {
        animTimer -= dt;
        const pulse = Math.sin(now * 0.012) * 0.12;
        if (kauanyMesh) kauanyMesh.position.y = Math.abs(pulse);
        if (kauanMesh) kauanMesh.position.y = Math.abs(pulse);
        if (animMode === 'dance' && kauanyMesh && kauanMesh) {
          kauanyMesh.rotation.y += dt * 4;
          kauanMesh.rotation.y -= dt * 4;
        }
      } else {
        if (kauanyMesh) { kauanyMesh.position.y = 0; kauanyMesh.rotation.y = 0; }
        if (kauanMesh) { kauanMesh.position.y = 0; kauanMesh.rotation.y = 0; }
      }

      for (let i = heartBursts.length - 1; i >= 0; i--) {
        const hb = heartBursts[i];
        hb.life -= dt;
        hb.mesh.position.y += hb.vy * dt;
        if (hb.life <= 0) {
          scene.remove(hb.mesh);
          heartBursts.splice(i, 1);
        }
      }

      updateCamera();
      renderer.render(scene, camera);
    }
    requestAnimationFrame(loop);
  </script>
</body>
</html>
"""

components.html(HTML_APP, height=820, scrolling=False)
