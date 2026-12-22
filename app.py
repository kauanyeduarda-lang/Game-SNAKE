import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Nosso Universo — 3D Couple Adventure",
    page_icon="💗",
    layout="wide",
)

GAME_HTML = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>Nosso Universo</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; -webkit-tap-highlight-color: transparent; }
    html, body {
      width: 100%; height: 100%; overflow: hidden;
      background: #120d1d; color: #fdf2f8;
      font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
    }
    #canvas-wrap { position: fixed; inset: 0; }

    .topbar {
      position: fixed; top: 12px; left: 12px; right: 12px; z-index: 20;
      display: flex; justify-content: space-between; align-items: center; gap: 8px;
      pointer-events: none;
    }
    .pill {
      pointer-events: auto;
      background: rgba(24, 16, 38, 0.78);
      border: 1px solid rgba(244, 114, 182, 0.4);
      backdrop-filter: blur(8px);
      border-radius: 999px; padding: 7px 14px;
      font-size: 0.85rem; font-weight: 700;
      display: flex; align-items: center; gap: 8px;
    }
    .btn {
      pointer-events: auto;
      background: rgba(36, 23, 56, 0.88);
      border: 1px solid rgba(251, 113, 133, 0.5);
      color: #fff; border-radius: 10px; padding: 7px 12px;
      font-size: 0.82rem; font-weight: 700; cursor: pointer;
    }
    .btn.primary { background: linear-gradient(135deg, #ec4899, #f43f5e); border: none; }
    .btn:active { transform: scale(0.97); }

    .menu-screen, .drawer, .dialog-box {
      position: fixed; z-index: 30;
      background: rgba(20, 13, 33, 0.92);
      border: 1px solid rgba(244, 114, 182, 0.45);
      backdrop-filter: blur(12px);
      border-radius: 18px;
      box-shadow: 0 20px 60px rgba(0, 0, 0, 0.6);
    }
    .menu-screen {
      inset: 0; border-radius: 0;
      display: flex; flex-direction: column; align-items: center; justify-content: center;
      gap: 14px; padding: 24px; text-align: center;
    }
    .menu-screen.hidden { display: none; }
    .menu-card {
      width: 100%; max-width: 460px;
      background: rgba(32, 20, 52, 0.95);
      border: 1px solid rgba(244, 114, 182, 0.4);
      border-radius: 22px; padding: 26px;
      display: flex; flex-direction: column; gap: 11px;
    }
    .title { font-size: 2rem; font-weight: 900; letter-spacing: 0.5px; color: #fbcfe8; }
    .subtitle { font-size: 0.9rem; color: #e9d5ff; margin-bottom: 6px; }

    .drawer {
      top: 62px; right: 12px; width: min(350px, calc(100vw - 24px));
      max-height: calc(100vh - 180px); overflow-y: auto;
      padding: 16px; display: none; flex-direction: column; gap: 10px;
    }
    .drawer.open { display: flex; }
    .section-title { font-size: 0.85rem; text-transform: uppercase; color: #f9a8d4; font-weight: 800; margin-top: 4px; }
    .item-row {
      background: rgba(255,255,255,0.06); border-radius: 10px; padding: 9px 11px;
      font-size: 0.84rem; display: flex; justify-content: space-between; align-items: center;
    }

    .dialog-box {
      left: 50%; bottom: 18px; transform: translateX(-50%);
      width: min(640px, calc(100vw - 24px));
      padding: 16px 18px; display: none; flex-direction: column; gap: 10px; z-index: 35;
    }
    .dialog-box.open { display: flex; }
    .speaker { font-weight: 900; color: #f472b6; font-size: 0.95rem; }
    .choices { display: flex; flex-wrap: wrap; gap: 8px; }

    .prompt-toast {
      position: fixed; left: 50%; bottom: 132px; transform: translateX(-50%);
      background: rgba(15, 23, 42, 0.85); border: 1px solid #f472b6;
      padding: 6px 14px; border-radius: 999px; font-size: 0.82rem; font-weight: 700;
      display: none; z-index: 25;
    }
    .prompt-toast.show { display: block; }

    /* Controles Mobile / Android */
    .touch-controls {
      position: fixed; inset: 0; pointer-events: none; z-index: 22; display: none;
    }
    .touch-controls.active { display: block; }
    .joy-base {
      position: fixed; left: 22px; bottom: 22px; width: 118px; height: 118px;
      border-radius: 50%; background: rgba(255,255,255,0.12);
      border: 2px solid rgba(244,114,182,0.5); pointer-events: auto;
    }
    .joy-stick {
      position: absolute; left: 34px; top: 34px; width: 46px; height: 46px;
      border-radius: 50%; background: rgba(244,114,182,0.75);
    }
    .action-pad {
      position: fixed; right: 20px; bottom: 24px;
      display: flex; gap: 10px; pointer-events: auto;
    }
    .pad-btn {
      width: 62px; height: 62px; border-radius: 50%;
      border: 2px solid rgba(255,255,255,0.35);
      background: rgba(236,72,153,0.78); color: #fff;
      font-weight: 800; font-size: 0.78rem; cursor: pointer;
    }
    .cam-pad {
      position: fixed; right: 20px; top: 68px; width: 160px; height: 110px;
      border-radius: 14px; border: 1px dashed rgba(255,255,255,0.25);
      background: rgba(255,255,255,0.04); color: rgba(255,255,255,0.65);
      font-size: 0.72rem; display: flex; align-items: center; justify-content: center;
      pointer-events: auto;
    }
  </style>
</head>
<body>
  <div id="canvas-wrap"></div>

  <div class="topbar">
    <div class="pill">
      <span id="hud-chapter">Cap. 1</span>
      <span>•</span>
      <span id="hud-biome">Jardim Romântico</span>
    </div>
    <div style="display:flex;gap:6px;flex-wrap:wrap;">
      <button class="btn" onclick="toggleCoupleMode()">🤝 Mãos Dadas</button>
      <button class="btn" onclick="doHug()">🤗 Abraçar</button>
      <button class="btn" onclick="doSit()">🪑 Sentar</button>
      <button class="btn" onclick="openDrawer('quests')">📜 Missões</button>
      <button class="btn" onclick="openDrawer('bag')">🎒 Inventário</button>
      <button class="btn" onclick="openDrawer('cfg')">⚙️ Menu</button>
    </div>
  </div>

  <div id="toast" class="prompt-toast">Pressione E ou toque em Interagir</div>

  <div id="drawer" class="drawer"></div>

  <div id="dialog" class="dialog-box">
    <div id="dlg-speaker" class="speaker">Kauany</div>
    <div id="dlg-text"></div>
    <div id="dlg-choices" class="choices"></div>
  </div>

  <div id="touch-ui" class="touch-controls">
    <div id="joy-base" class="joy-base"><div id="joy-stick" class="joy-stick"></div></div>
    <div id="cam-pad" class="cam-pad">Arraste: Câmera</div>
    <div class="action-pad">
      <button class="pad-btn" id="btn-run">CORRER</button>
      <button class="pad-btn" id="btn-jump">PULAR</button>
      <button class="pad-btn" id="btn-act">AGIR</button>
    </div>
  </div>

  <div id="menu" class="menu-screen">
    <div class="menu-card">
      <div class="title">💗 NOSSO UNIVERSO</div>
      <div class="subtitle">Aventura Romântica 3D — Kauany &amp; Kauan</div>
      <button class="btn primary" onclick="startNewGame()">Novo Jogo</button>
      <button class="btn" id="btn-continue" onclick="continueGame()">Continuar Progresso</button>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
        <button class="btn" id="btn-lead-kauany" onclick="setLead('kauany')">Líder: Kauany</button>
        <button class="btn" id="btn-lead-kauan" onclick="setLead('kauan')">Líder: Kauan</button>
      </div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
        <button class="btn" onclick="setControlMode('auto')">Controles: Auto</button>
        <button class="btn" onclick="setControlMode('mobile')">Controles: Mobile</button>
      </div>
    </div>
  </div>

  <script src="https://unpkg.com/three@0.160.0/build/three.min.js"></script>
  <script>
    const SAVE_KEY = 'nosso_universo_save_v1';

    const CHAPTERS = [
      { id: 1, title: 'O Primeiro Encontro', biome: 'Jardim Romântico', goal: 'Converse no banco do jardim e colete 1 Rosa.', reward: 'Conquista: Primeiro Olhar' },
      { id: 2, title: 'A Floresta Encantada', biome: 'Floresta Encantada', goal: 'Explore os vaga-lumes e encontre o Cristal Lunar.', reward: 'Conquista: Guardiões da Floresta' },
      { id: 3, title: 'O Segredo da Praia', biome: 'Praia ao Pôr do Sol', goal: 'Caminhe até a concha dourada à beira-mar.', reward: 'Conquista: Maré de Amor' },
      { id: 4, title: 'Nossa Casa', biome: 'Casa do Casal', goal: 'Personalize o tapete/parede do seu lar.', reward: 'Conquista: Lar Doce Lar' },
      { id: 5, title: 'O Grande Segredo', biome: 'Parque', goal: 'Faça um abraço no mirante ao final da jornada.', reward: 'Conquista: Universo Completo' }
    ];

    const BIOMES = {
      'Jardim Romântico': { sky: 0xf9a8d4, fog: 0xfbcfe8, ground: 0x4ade80, accent: 0xf43f5e },
      'Floresta Encantada': { sky: 0x1e1b4b, fog: 0x312e81, ground: 0x15803d, accent: 0x34d399 },
      'Praia ao Pôr do Sol': { sky: 0xfb923c, fog: 0xfdba74, ground: 0xfde68a, accent: 0x0284c7 },
      'Cidade': { sky: 0x38bdf8, fog: 0xbae6fd, ground: 0x64748b, accent: 0xeab308 },
      'Parque': { sky: 0x86efac, fog: 0xdcfce7, ground: 0x22c55e, accent: 0xa855f7 },
      'Casa do Casal': { sky: 0x3b2f2f, fog: 0x5c4033, ground: 0xd6b47c, accent: 0xfb7185 }
    };

    const state = {
      chapter: 1,
      biome: 'Jardim Romântico',
      lead: 'kauany',
      holdingHands: true,
      sitting: false,
      hugTimer: 0,
      inventory: ['Carta de Boas-Vindas'],
      achievements: [],
      houseTheme: 0,
      soundEnabled: true,
      controlMode: 'auto',
      paused: true,
      drawerTab: null,
      dialog: null
    };

    // Áudio WebAudio procedural
    let audioCtx = null;
    function ensureAudio() {
      if (!state.soundEnabled) return null;
      if (!audioCtx && (window.AudioContext || window.webkitAudioContext)) {
        audioCtx = new (window.AudioContext || window.webkitAudioContext)();
      }
      if (audioCtx && audioCtx.state === 'suspended') audioCtx.resume().catch(() => {});
      return audioCtx;
    }
    function playTone(freq, dur = 0.09, type = 'sine', vol = 0.04) {
      const ctx = ensureAudio();
      if (!ctx) return;
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = type; osc.frequency.value = freq;
      gain.gain.setValueAtTime(vol, ctx.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + dur);
      osc.connect(gain); gain.connect(ctx.destination);
      osc.start(); osc.stop(ctx.currentTime + dur);
    }

    // Cena Three.js
    const wrap = document.getElementById('canvas-wrap');
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 200);
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(window.innerWidth, window.innerHeight);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.shadowMap.enabled = true;
    wrap.appendChild(renderer.domElement);

    const hemiLight = new THREE.HemisphereLight(0xfff1f2, 0x3f3f46, 0.95);
    scene.add(hemiLight);
    const dirLight = new THREE.DirectionalLight(0xffffff, 1.1);
    dirLight.position.set(16, 26, 14);
    dirLight.castShadow = true;
    scene.add(dirLight);

    const groundMat = new THREE.MeshStandardMaterial({ color: 0x4ade80, roughness: 0.9 });
    const ground = new THREE.Mesh(new THREE.BoxGeometry(90, 1, 90), groundMat);
    ground.position.y = -0.5;
    ground.receiveShadow = true;
    scene.add(ground);

    function createCharacter(opts) {
      const g = new THREE.Group();
      const skin = new THREE.MeshStandardMaterial({ color: opts.skin, roughness: 0.7 });
      const hair = new THREE.MeshStandardMaterial({ color: opts.hair, roughness: 0.8 });
      const outfit = new THREE.MeshStandardMaterial({ color: opts.outfit, roughness: 0.6 });

      const torso = new THREE.Mesh(new THREE.CapsuleGeometry(0.32, 0.65, 6, 10), outfit);
      torso.position.y = 1.05; torso.castShadow = true; g.add(torso);

      const head = new THREE.Mesh(new THREE.SphereGeometry(0.34, 16, 16), skin);
      head.position.y = 1.82; head.castShadow = true; g.add(head);

      const hairMesh = new THREE.Mesh(new THREE.SphereGeometry(0.36, 16, 16), hair);
      hairMesh.position.set(0, 1.9, -0.06); hairMesh.scale.set(1.04, 1.08, 1.1); g.add(hairMesh);

      const leftLeg = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.1, 0.68, 8), skin);
      leftLeg.position.set(-0.15, 0.34, 0); g.add(leftLeg);
      const rightLeg = leftLeg.clone(); rightLeg.position.x = 0.15; g.add(rightLeg);

      g.userData = { leftLeg, rightLeg };
      return g;
    }

    // Kauany (pele parda, cabelos escuros lisos médios, roupa romântica)
    const kauany = createCharacter({ skin: 0x9c6644, hair: 0x1c1917, outfit: 0xf472b6 });
    // Kauan (pele branca, cabelos escuros lisos, roupa estilosa)
    const kauan = createCharacter({ skin: 0xf3d5b5, hair: 0x18181b, outfit: 0x38bdf8 });
    kauany.position.set(-0.55, 0, 0);
    kauan.position.set(0.55, 0, 0);
    scene.add(kauany, kauan);

    // Objetos interativos do mundo
    const interactables = [];
    const propGroup = new THREE.Group();
    scene.add(propGroup);

    function rebuildProps() {
      while (propGroup.children.length) propGroup.remove(propGroup.children[0]);
      interactables.length = 0;

      // Banco romântico
      const bench = new THREE.Mesh(new THREE.BoxGeometry(2.8, 0.5, 0.9), new THREE.MeshStandardMaterial({ color: 0x92400e }));
      bench.position.set(0, 0.25, -5); bench.castShadow = true;
      propGroup.add(bench);
      interactables.push({ name: 'Banco do Casal', pos: bench.position.clone(), action: () => openDialog('Kauany', 'Sentar aqui com você deixa tudo mais calmo.', [
        { label: 'Sentar juntos', fn: () => { state.sitting = true; unlockAchievement('Momento Calmo'); closeDialog(); } },
        { label: 'Continuar explorando', fn: closeDialog }
      ])});

      // Item de missão do capítulo
      const relicColor = BIOMES[state.biome]?.accent || 0xf43f5e;
      const relic = new THREE.Mesh(new THREE.OctahedronGeometry(0.55, 0), new THREE.MeshStandardMaterial({ color: relicColor, emissive: relicColor, emissiveIntensity: 0.35 }));
      relic.position.set(6, 1.1, -6); relic.castShadow = true;
      propGroup.add(relic);
      interactables.push({ name: 'Relíquia do Capítulo', pos: relic.position.clone(), action: () => collectChapterRelic() });

      // Árvores/decoração otimizada
      const treeMat = new THREE.MeshStandardMaterial({ color: 0x166534 });
      for (let i = 0; i < 14; i++) {
        const angle = (i / 14) * Math.PI * 2;
        const dist = 14 + (i % 3) * 5;
        const tree = new THREE.Mesh(new THREE.ConeGeometry(1.7, 4.2, 7), treeMat);
        tree.position.set(Math.cos(angle) * dist, 2.1, Math.sin(angle) * dist);
        propGroup.add(tree);
      }
    }

    function applyBiome(biomeName) {
      state.biome = biomeName;
      const b = BIOMES[biomeName] || BIOMES['Jardim Romântico'];
      scene.background = new THREE.Color(b.sky);
      scene.fog = new THREE.FogExp2(b.fog, 0.018);
      groundMat.color.setHex(b.ground);
      document.getElementById('hud-biome').textContent = biomeName;
      rebuildProps();
    }

    function unlockAchievement(name) {
      if (!state.achievements.includes(name)) {
        state.achievements.push(name);
        playTone(880, 0.18, 'triangle', 0.06);
        showToast(`🏆 Conquista: ${name}`);
      }
    }

    function collectChapterRelic() {
      const ch = CHAPTERS[state.chapter - 1];
      const itemName = `Relíquia Cap. ${ch.id}`;
      if (!state.inventory.includes(itemName)) state.inventory.push(itemName);
      unlockAchievement(ch.reward.replace('Conquista: ', ''));
      if (state.chapter < CHAPTERS.length) {
        state.chapter += 1;
        const nextCh = CHAPTERS[state.chapter - 1];
        applyBiome(nextCh.biome);
        openDialog('Kauan', `Avançamos para o Capítulo ${nextCh.id}: ${nextCh.title}!`, [ { label: 'Vamos nessa!', fn: closeDialog } ]); } else { openDialog('Nosso Universo', 'Vocês concluíram os 5 capítulos da campanha!', [ { label: 'Celebrar', fn: closeDialog } ]); } saveGame(); updateHud(); }  // Física e câmera const keys = {}; let yaw = 0, pitch = 0.35; let vy = 0, grounded = true, walkPhase = 0; let joyVec = { x: 0, y: 0 };  function getLeader() { return state.lead === 'kauany' ? kauany : kauan; } function getPartner() { return state.lead === 'kauany' ? kauan : kauany; }  function updateHud() { document.getElementById('hud-chapter').textContent = `Cap. ${state.chapter}/5`;
      document.getElementById('hud-biome').textContent = state.biome;
    }

    function showToast(msg) {
      const t = document.getElementById('toast');
      t.textContent = msg; t.classList.add('show');
      clearTimeout(t._timer);
      t._timer = setTimeout(() => t.classList.remove('show'), 2400);
    }

    function openDialog(speaker, text, choices) {
      state.dialog = { speaker, text, choices };
      document.getElementById('dlg-speaker').textContent = speaker;
      document.getElementById('dlg-text').textContent = text;
      const box = document.getElementById('dlg-choices');
      box.innerHTML = '';
      for (const ch of choices) {
        const b = document.createElement('button');
        b.className = 'btn primary'; b.textContent = ch.label;
        b.onclick = ch.fn; box.appendChild(b);
      }
      document.getElementById('dialog').classList.add('open');
    }
    function closeDialog() {
      state.dialog = null;
      document.getElementById('dialog').classList.remove('open');
    }

    function openDrawer(tab) {
      const d = document.getElementById('drawer');
      if (state.drawerTab === tab && d.classList.contains('open')) {
        d.classList.remove('open'); state.drawerTab = null; return;
      }
      state.drawerTab = tab; d.classList.add('open');
      if (tab === 'quests') {
        const ch = CHAPTERS[state.chapter - 1];
        d.innerHTML = `
          <div class="section
