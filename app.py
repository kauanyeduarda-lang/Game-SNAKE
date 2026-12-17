<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>Nosso Universo — Aventura Romântica de Kauany & Kauan</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
  <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    * {
      box-sizing: border-box;
      user-select: none;
      -webkit-tap-highlight-color: transparent;
    }

    html, body {
      margin: 0;
      padding: 0;
      width: 100%;
      height: 100%;
      overflow: hidden;
      font-family: 'Inter', system-ui, -apple-system, sans-serif;
      background: radial-gradient(circle at 20% 20%, #2e1065 0%, #1e1b4b 45%, #090d22 100%);
      color: #fdf4ff;
    }

    #scene-canvas {
      position: fixed;
      inset: 0;
      width: 100vw;
      height: 100vh;
      display: block;
      z-index: 1;
      touch-action: none;
    }

    /* Ambient floating hearts & stars layer */
    .ambient-decor {
      position: fixed;
      inset: 0;
      pointer-events: none;
      z-index: 2;
      overflow: hidden;
    }

    .sparkle-item {
      position: absolute;
      opacity: 0.22;
      animation: floatSparkle 8s ease-in-out infinite;
      filter: drop-shadow(0 0 8px rgba(244, 114, 182, 0.45));
    }

    @keyframes floatSparkle {
      0%, 100% { transform: translateY(0px) rotate(0deg) scale(1); opacity: 0.16; }
      50% { transform: translateY(-16px) rotate(12deg) scale(1.12); opacity: 0.34; }
    }

    /* Glass romantic panels */
    .glass-romantic {
      background: linear-gradient(145deg, rgba(38, 18, 66, 0.84), rgba(19, 24, 58, 0.86));
      backdrop-filter: blur(14px);
      -webkit-backdrop-filter: blur(14px);
      border: 1px solid rgba(244, 114, 182, 0.28);
      box-shadow: 0 18px 45px rgba(9, 7, 26, 0.55), inset 0 1px 0 rgba(255, 255, 255, 0.12);
    }

    .glass-pill {
      background: linear-gradient(135deg, rgba(49, 22, 82, 0.78), rgba(23, 37, 84, 0.82));
      backdrop-filter: blur(10px);
      border: 1px solid rgba(192, 132, 252, 0.3);
    }

    .btn-romance {
      background: linear-gradient(135deg, #ec4899 0%, #a855f7 52%, #6366f1 100%);
      box-shadow: 0 8px 24px rgba(168, 85, 247, 0.38);
      transition: transform 0.16s ease, box-shadow 0.2s ease, filter 0.2s ease;
    }
    .btn-romance:hover {
      transform: translateY(-2px);
      box-shadow: 0 12px 28px rgba(236, 72, 153, 0.48);
      filter: brightness(1.06);
    }
    .btn-romance:active {
      transform: scale(0.97);
    }

    .btn-soft {
      background: rgba(255, 255, 255, 0.08);
      border: 1px solid rgba(244, 114, 182, 0.28);
      transition: transform 0.15s ease, background 0.2s ease, border-color 0.2s ease;
    }
    .btn-soft:hover {
      background: rgba(236, 72, 153, 0.18);
      border-color: rgba(244, 114, 182, 0.55);
      transform: translateY(-1px);
    }
    .btn-soft:active {
      transform: scale(0.97);
    }

    .screen-fade {
      transition: opacity 0.32s ease, transform 0.32s ease;
    }
    .screen-hidden {
      opacity: 0;
      pointer-events: none;
      transform: scale(0.98);
    }
    .screen-visible {
      opacity: 1;
      pointer-events: auto;
      transform: scale(1);
    }

    /* Custom subtle scrollbar inside modals */
    .custom-scroll::-webkit-scrollbar {
      width: 6px;
    }
    .custom-scroll::-webkit-scrollbar-track {
      background: rgba(255, 255, 255, 0.04);
      border-radius: 999px;
    }
    .custom-scroll::-webkit-scrollbar-thumb {
      background: rgba(244, 114, 182, 0.45);
      border-radius: 999px;
    }

    @keyframes pulseHeart {
      0%, 100% { transform: scale(1); }
      50% { transform: scale(1.14); }
    }
    .heart-pulse {
      animation: pulseHeart 1.8s ease-in-out infinite;
    }

    @keyframes flashPhoto {
      0% { opacity: 0.95; }
      100% { opacity: 0; }
    }
    .photo-flash {
      animation: flashPhoto 0.65s ease-out forwards;
    }
  </style>
</head>
<body>
  <!-- 3D Canvas -->
  <canvas id="scene-canvas"></canvas>

  <!-- Subtle Floating Romantic Hearts & Stars -->
  <div id="ambient-decor" class="ambient-decor"></div>

  <!-- Photo Flash Overlay -->
  <div id="photo-flash" class="hidden fixed inset-0 bg-pink-100 z-50 pointer-events-none"></div>

  <!-- Floating Notification Toast -->
  <div id="toast-box" class="hidden fixed top-20 left-1/2 -translate-x-1/2 z-50 glass-pill px-4 py-2.5 rounded-full text-xs sm:text-sm font-semibold text-pink-100 shadow-xl pointer-events-none flex items-center gap-2 max-w-[92vw] text-center">
    <span id="toast-icon">💗</span>
    <span id="toast-text"></span>
  </div>

  <!-- =========================================================
       MENU INICIAL
       ========================================================= -->
  <div id="screen-menu" class="screen-fade screen-visible fixed inset-0 z-20 flex items-center justify-center p-4 overflow-y-auto">
    <div class="glass-romantic w-full max-w-xl rounded-3xl p-6 sm:p-8 my-auto text-center relative overflow-hidden">
      <div class="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-pink-500/15 border border-pink-300/30 text-pink-200 text-xs font-semibold mb-3">
        <span class="heart-pulse">💗</span>
        <span>Aventura Romântica 3D • Kauany &amp; Kauan</span>
        <span>✦</span>
      </div>

      <h1 class="text-3xl sm:text-5xl font-extrabold tracking-tight bg-gradient-to-r from-pink-200 via-fuchsia-200 to-sky-200 bg-clip-text text-transparent mb-2">
        Nosso Universo
      </h1>
      <p class="text-sm sm:text-base text-purple-100/85 max-w-md mx-auto mb-6 leading-relaxed">
        Uma jornada mágica por oito cenários encantadores, escolhas que transformam a história, momentos românticos e memórias inesquecíveis.
      </p>

      <div class="flex flex-col gap-3 max-w-sm mx-auto">
        <button id="btn-start-new" class="btn-romance w-full py-3.5 px-6 rounded-2xl font-bold text-white text-base flex items-center justify-center gap-2 cursor-pointer">
          <span>✨</span>
          <span>Começar Nova Aventura</span>
        </button>

        <button id="btn-continue-save" class="hidden btn-soft w-full py-3 px-6 rounded-2xl font-semibold text-pink-100 text-sm flex items-center justify-center gap-2 cursor-pointer">
          <span>🌙</span>
          <span id="continue-label">Continuar de Onde Parou</span>
        </button>

        <div class="grid grid-cols-2 gap-2.5 pt-1">
          <button id="btn-menu-custom" class="btn-soft py-2.5 px-4 rounded-2xl font-semibold text-purple-100 text-sm flex items-center justify-center gap-1.5 cursor-pointer">
            <span>👗</span>
            <span>Personalizar</span>
          </button>
          <button id="btn-menu-chapters" class="btn-soft py-2.5 px-4 rounded-2xl font-semibold text-purple-100 text-sm flex items-center justify-center gap-1.5 cursor-pointer">
            <span>📖</span>
            <span>Capítulos</span>
          </button>
          <button id="btn-menu-album" class="btn-soft py-2.5 px-4 rounded-2xl font-semibold text-purple-100 text-sm flex items-center justify-center gap-1.5 cursor-pointer">
            <span>🏆</span>
            <span>Conquistas &amp; Itens</span>
          </button>
          <button id="btn-menu-audio" class="btn-soft py-2.5 px-4 rounded-2xl font-semibold text-purple-100 text-sm flex items-center justify-center gap-1.5 cursor-pointer">
            <span>🎵</span>
            <span>Áudio &amp; Ajuda</span>
          </button>
        </div>

        <button id="btn-menu-restart" class="hidden text-xs text-pink-200/75 hover:text-pink-200 underline pt-1 cursor-pointer">
          Reiniciar aventura salva
        </button>
      </div>
    </div>
  </div>

  <!-- =========================================================
       INTRODUÇÃO APRESENTANDO KAUANY & KAUAN
       ========================================================= -->
  <div id="screen-intro" class="screen-fade screen-hidden fixed inset-0 z-20 flex items-center justify-center p-4 overflow-y-auto">
    <div class="glass-romantic w-full max-w-3xl rounded-3xl p-5 sm:p-7 my-auto max-h-[92vh] overflow-y-auto custom-scroll">
      <div class="flex items-center justify-between gap-2 mb-4">
        <span class="text-xs uppercase tracking-widest text-pink-300 font-bold">✦ Prólogo • Nosso Universo</span>
        <button id="btn-intro-back" class="btn-soft px-3 py-1.5 rounded-xl text-xs font-semibold text-pink-100 cursor-pointer">← Menu</button>
      </div>

      <h2 class="text-2xl sm:text-3xl font-extrabold text-center text-white mb-2">
        Dois Corações, Um Só Universo
      </h2>
      <p class="text-center text-sm text-purple-100/85 max-w-xl mx-auto mb-6">
        Em cada cenário, Kauany e Kauan descobrem que o verdadeiro encanto está nos gestos de carinho, nas risadas compartilhadas e nas escolhas feitas juntos.
      </p>

      <div class="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
        <!-- Kauany -->
        <div class="rounded-2xl p-4 bg-pink-500/10 border border-pink-300/25">
          <div class="flex items-center gap-3 mb-2.5">
            <div class="w-11 h-11 rounded-2xl bg-gradient-to-br from-amber-600/60 to-pink-500/60 flex items-center justify-center text-xl border border-pink-200/30">🌸</div>
            <div>
              <h3 class="font-bold text-lg text-pink-200">Kauany</h3>
              <p class="text-xs text-purple-200/80">Delicada, sonhadora e carinhosa</p>
            </div>
          </div>
          <p class="text-xs sm:text-sm text-purple-100/90 leading-relaxed">
            De pele parda iluminada, cabelo liso, escuro e de comprimento médio, Kauany traz leveza e romantismo a cada passo. Adora roupas modernas e românticas, presentes simbólicos e olhar o céu ao lado de Kauan.
          </p>
        </div>

        <!-- Kauan -->
        <div class="rounded-2xl p-4 bg-indigo-500/15 border border-sky-300/25">
          <div class="flex items-center gap-3 mb-2.5">
            <div class="w-11 h-11 rounded-2xl bg-gradient-to-br from-sky-500/60 to-purple-600/60 flex items-center justify-center text-xl border border-sky-200/30">🌠</div>
            <div>
              <h3 class="font-bold text-lg text-sky-200">Kauan</h3>
              <p class="text-xs text-purple-200/80">Atencioso, elegante e apaixonado</p>
            </div>
          </div>
          <p class="text-xs sm:text-sm text-purple-100/90 leading-relaxed">
            De pele branca, cabelo liso e escuro, e visual moderno e bonito, Kauan cuida de cada detalhe com roupas estilosas e gestos afetuosos. Sempre pronto para proteger, surpreender e tornar cada instante memorável.
          </p>
        </div>
      </div>

      <div class="rounded-2xl p-4 bg-purple-950/50 border border-purple-300/20 mb-6 text-xs sm:text-sm text-purple-100/90 italic text-center">
        “Não importa qual cenário surja no horizonte — quando estamos lado a lado, qualquer lugar vira o nosso universo.”
      </div>

      <div class="flex flex-col sm:flex-row gap-3 justify-end">
        <button id="btn-intro-customize" class="btn-soft py-3 px-5 rounded-2xl font-semibold text-sm text-pink-100 cursor-pointer">
          👗 Personalizar Antes
        </button>
        <button id="btn-intro-begin" class="btn-romance py-3 px-7 rounded-2xl font-bold text-sm text-white cursor-pointer">
          Iniciar História Romântica →
        </button>
      </div>
    </div>
  </div>

  <!-- =========================================================
       HUD EM JOGO (COMPACT, CLEAN, NON-OBSTRUCTIVE)
       ========================================================= -->
  <div id="game-hud" class="screen-fade screen-hidden fixed inset-0 z-10 pointer-events-none flex flex-col justify-between p-2.5 sm:p-4">
    <!-- Top Bar -->
    <div class="flex flex-wrap items-start justify-between gap-2 pointer-events-auto">
      <!-- Left: Chapter, Scene, Score, Hearts -->
      <div class="glass-pill rounded-2xl px-3 py-2 flex flex-wrap items-center gap-2.5 text-xs">
        <div>
          <div id="hud-chapter" class="font-extrabold text-pink-200">Cap. 1 • Jardim Mágico</div>
          <div id="hud-scene-name" class="text-[11px] text-sky-200/85">Cenário: Jardim mágico</div>
        </div>
        <div class="h-6 w-px bg-purple-300/20"></div>
        <div class="flex items-center gap-1 text-pink-300 font-bold" title="Sintonia & Amor">
          <span>💗</span>
          <span id="hud-love">10</span>
        </div>
        <div class="flex items-center gap-1 text-amber-200 font-bold" title="Pontuação">
          <span>✦</span>
          <span id="hud-score">0 pts</span>
        </div>
        <div class="hidden sm:flex items-center gap-1 text-purple-200/90" title="Colecionáveis">
          <span>🎁</span>
          <span id="hud-collectibles">0/8</span>
        </div>
      </div>

      <!-- Right: Quick Actions -->
      <div class="flex items-center gap-1.5">
        <button id="hud-btn-story" class="btn-romance px-3 py-2 rounded-xl text-xs font-bold text-white flex items-center gap-1 cursor-pointer">
          <span>💌</span>
          <span>História &amp; Escolhas</span>
        </button>
        <button id="hud-btn-custom" class="btn-soft px-2.5 py-2 rounded-xl text-xs font-semibold text-pink-100 cursor-pointer" title="Personalizar">
          👗
        </button>
        <button id="hud-btn-scenes" class="btn-soft px-2.5 py-2 rounded-xl text-xs font-semibold text-sky-100 cursor-pointer" title="Cenários">
          🌌
        </button>
        <button id="hud-btn-album" class="btn-soft px-2.5 py-2 rounded-xl text-xs font-semibold text-amber-100 cursor-pointer" title="Conquistas e Itens">
          🏆
        </button>
        <button id="hud-btn-sound" class="btn-soft px-2.5 py-2 rounded-xl text-xs font-semibold text-purple-100 cursor-pointer" title="Música e Sons">
          🎵
        </button>
        <button id="hud-btn-menu" class="btn-soft px-2.5 py-2 rounded-xl text-xs font-semibold text-pink-200 cursor-pointer" title="Menu Inicial">
          ☰
        </button>
      </div>
    </div>

    <!-- Quest & Hidden Surprise Strip -->
    <div class="flex flex-col items-center gap-1.5 pointer-events-none my-auto">
      <div id="quest-pill" class="glass-pill rounded-2xl px-3.5 py-2 text-xs text-purple-100/95 max-w-md text-center shadow-lg">
        <span class="text-pink-300 font-bold">Missão:</span>
        <span id="hud-quest-text">Dê as mãos a Kauan e encontre a Flor Estelar escondida no jardim.</span>
      </div>
    </div>

    <!-- Bottom Controls: Mobile Virtual D-Pad + Couple Interactions Dock -->
    <div class="flex flex-col gap-2 pointer-events-auto">
      <!-- Couple Interactions Bar -->
      <div class="glass-romantic rounded-2xl p-2 max-w-4xl w-full mx-auto">
        <div class="flex items-center justify-between px-1 pb-1.5 text-[11px] text-purple-200/85">
          <span id="hud-couple-status" class="font-semibold text-pink-200">💞 Kauany &amp; Kauan estão caminhando juntos</span>
          <span id="hud-surprise-hint" class="text-sky-200/80">Toque no cenário para explorar &amp; achar surpresas</span>
        </div>
        <div class="flex gap-1.5 overflow-x-auto pb-0.5 custom-scroll">
          <button data-act="walk" class="act-btn btn-soft shrink-0 px-3 py-2 rounded-xl text-xs font-semibold text-pink-100 cursor-pointer">🚶‍♀️🚶‍♂️ Andar Juntos</button>
          <button data-act="hold_hands" class="act-btn btn-soft shrink-0 px-3 py-2 rounded-xl text-xs font-semibold text-pink-100 cursor-pointer">🤝 Dar as Mãos</button>
          <button data-act="hug" class="act-btn btn-soft shrink-0 px-3 py-2 rounded-xl text-xs font-semibold text-pink-100 cursor-pointer">🤗 Abraçar</button>
          <button data-act="gift" class="act-btn btn-soft shrink-0 px-3 py-2 rounded-xl text-xs font-semibold text-pink-100 cursor-pointer">🎁 Trocar Presente</button>
          <button data-act="talk" class="act-btn btn-soft shrink-0 px-3 py-2 rounded-xl text-xs font-semibold text-pink-100 cursor-pointer">💬 Conversar</button>
          <button data-act="photo" class="act-btn btn-soft shrink-0 px-3 py-2 rounded-xl text-xs font-semibold text-pink-100 cursor-pointer">📸 Tirar Foto</button>
          <button data-act="dance" class="act-btn btn-soft shrink-0 px-3 py-2 rounded-xl text-xs font-semibold text-pink-100 cursor-pointer">💃🕺 Dançar</button>
          <button data-act="stargaze" class="act-btn btn-soft shrink-0 px-3 py-2 rounded-xl text-xs font-semibold text-pink-100 cursor-pointer">✨ Observar o Céu</button>
          <button data-act="mission" class="act-btn btn-soft shrink-0 px-3 py-2 rounded-xl text-xs font-semibold text-amber-200 cursor-pointer">🌟 Missão Romântica</button>
        </div>
      </div>

      <!-- Mobile Touch Pad + Camera Buttons -->
      <div class="flex items-end justify-between max-w-4xl w-full mx-auto">
        <!-- Virtual D-Pad for Mobile / Touch -->
        <div class="glass-pill rounded-2xl p-1.5 grid grid-cols-3 gap-1 w-28 h-28 sm:w-32 sm:h-32">
          <div></div>
          <button id="pad-up" class="btn-soft rounded-xl flex items-center justify-center text-sm font-bold text-pink-100 cursor-pointer">▲</button>
          <div></div>
          <button id="pad-left" class="btn-soft rounded-xl flex items-center justify-center text-sm font-bold text-pink-100 cursor-pointer">◀</button>
          <button id="pad-center" class="rounded-xl bg-pink-500/20 border border-pink-300/30 flex items-center justify-center text-xs text-pink-200 cursor-pointer" title="Interagir">💗</button>
          <button id="pad-right" class="btn-soft rounded-xl flex items-center justify-center text-sm font-bold text-pink-100 cursor-pointer">▶</button>
          <div></div>
          <button id="pad-down" class="btn-soft rounded-xl flex items-center justify-center text-sm font-bold text-pink-100 cursor-pointer">▼</button>
          <div></div>
        </div>

        <!-- Camera Angle / Zoom Buttons -->
        <div class="glass-pill rounded-2xl p-1.5 flex items-center gap-1.5">
          <button id="cam-rot-l" class="btn-soft w-9 h-9 rounded-xl flex items-center justify-center text-sm font-bold text-sky-100 cursor-pointer" title="Girar Câmera Esquerda">↺</button>
          <button id="cam-rot-r" class="btn-soft w-9 h-9 rounded-xl flex items-center justify-center text-sm font-bold text-sky-100 cursor-pointer" title="Girar Câmera Direita">↻</button>
          <button id="cam-zoom-in" class="btn-soft w-9 h-9 rounded-xl flex items-center justify-center text-sm font-bold text-sky-100 cursor-pointer" title="Aproximar">＋</button>
          <button id="cam-zoom-out" class="btn-soft w-9 h-9 rounded-xl flex items-center justify-center text-sm font-bold text-sky-100 cursor-pointer" title="Afastar">－</button>
        </div>
      </div>
    </div>
  </div>

  <!-- =========================================================
       MODAL: HISTÓRIA, CAPÍTULOS, ESCOLHAS & FINAIS
       ========================================================= -->
  <div id="modal-story" class="hidden fixed inset-0 z-30 bg-slate-950/70 backdrop-blur-sm flex items-center justify-center p-4 overflow-y-auto">
    <div class="glass-romantic w-full max-w-2xl rounded-3xl p-5 sm:p-6 my-auto max-h-[90vh] overflow-y-auto custom-scroll">
      <div class="flex items-center justify-between gap-2 mb-3">
        <span id="story-badge" class="px-3 py-1 rounded-full bg-pink-500/20 border border-pink-300/30 text-pink-200 text-xs font-bold">Capítulo 1</span>
        <button id="close-story" class="btn-soft px-3 py-1.5 rounded-xl text-xs font-semibold text-pink-100 cursor-pointer">Fechar ✕</button>
      </div>

      <h3 id="story-title" class="text-xl sm:text-2xl font-extrabold text-white mb-2"></h3>
      <p id="story-text" class="text-sm text-purple-100/90 leading-relaxed mb-4"></p>

      <div id="story-special-scene" class="hidden rounded-2xl p-3.5 mb-4 bg-gradient-to-r from-pink-500/15 via-purple-500/15 to-sky-500/15 border border-pink-300/30 text-xs sm:text-sm text-pink-100"></div>

      <div id="story-choices" class="flex flex-col gap-2.5 mb-4"></div>

      <div id="story-ending-actions" class="hidden flex flex-col sm:flex-row gap-2.5 pt-2 border-t border-purple-300/20">
        <button id="btn-ending-restart" class="btn-romance flex-1 py-3 px-4 rounded-2xl text-sm font-bold text-white cursor-pointer">
          ↻ Viver Outra História (Reiniciar)
        </button>
        <button id="btn-ending-free" class="btn-soft flex-1 py-3 px-4 rounded-2xl text-sm font-semibold text-pink-100 cursor-pointer">
          🌌 Continuar Explorando os 8 Cenários
        </button>
      </div>
    </div>
  </div>

  <!-- =========================================================
       MODAL: PERSONALIZAÇÃO DE KAUANY & KAUAN
       ========================================================= -->
  <div id="modal-custom" class="hidden fixed inset-0 z-30 bg-slate-950/70 backdrop-blur-sm flex items-center justify-center p-4 overflow-y-auto">
    <div class="glass-romantic w-full max-w-2xl rounded-3xl p-5 sm:p-6 my-auto max-h-[90vh] overflow-y-auto custom-scroll">
      <div class="flex items-center justify-between gap-2 mb-4">
        <h3 class="text-xl font-extrabold text-white">👗 Personalizar Kauany &amp; Kauan</h3>
        <button id="close-custom" class="btn-soft px-3 py-1.5 rounded-xl text-xs font-semibold text-pink-100 cursor-pointer">Salvar &amp; Fechar ✓</button>
      </div>

      <div class="grid grid-cols-2 gap-2 mb-4">
        <button id="tab-char-kauany" class="btn-romance py-2.5 rounded-2xl text-sm font-bold text-white cursor-pointer">🌸 Kauany</button>
        <button id="tab-char-kauan" class="btn-soft py-2.5 rounded-2xl text-sm font-bold text-sky-100 cursor-pointer">🌠 Kauan</button>
      </div>

      <div id="custom-controls" class="space-y-3.5 text-xs sm:text-sm"></div>
    </div>
  </div>

  <!-- =========================================================
       MODAL: 8 CENÁRIOS
       ========================================================= -->
  <div id="modal-scenes" class="hidden fixed inset-0 z-30 bg-slate-950/70 backdrop-blur-sm flex items-center justify-center p-4 overflow-y-auto">
    <div class="glass-romantic w-full max-w-2xl rounded-3xl p-5 sm:p-6 my-auto max-h-[90vh] overflow-y-auto custom-scroll">
      <div class="flex items-center justify-between gap-2 mb-4">
        <h3 class="text-xl font-extrabold text-white">🌌 Cenários de Nosso Universo (8)</h3>
        <button id="close-scenes" class="btn-soft px-3 py-1.5 rounded-xl text-xs font-semibold text-pink-100 cursor-pointer">Fechar ✕</button>
      </div>
      <div id="scenes-grid" class="grid grid-cols-1 sm:grid-cols-2 gap-2.5"></div>
    </div>
  </div>

  <!-- =========================================================
       MODAL: CONQUISTAS, COLECIONÁVEIS & FOTOS
       ========================================================= -->
  <div id="modal-album" class="hidden fixed inset-0 z-30 bg-slate-950/70 backdrop-blur-sm flex items-center justify-center p-4 overflow-y-auto">
    <div class="glass-romantic w-full max-w-2xl rounded-3xl p-5 sm:p-6 my-auto max-h-[90vh] overflow-y-auto custom-scroll">
      <div class="flex items-center justify-between gap-2 mb-4">
        <h3 class="text-xl font-extrabold text-white">🏆 Conquistas, Presentes &amp; Memórias</h3>
        <button id="close-album" class="btn-soft px-3 py-1.5 rounded-xl text-xs font-semibold text-pink-100 cursor-pointer">Fechar ✕</button>
      </div>

      <div class="mb-5">
        <h4 class="text-sm font-bold text-pink-200 mb-2">🎁 Objetos Colecionáveis &amp; Surpresas</h4>
        <div id="collectibles-list" class="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs"></div>
      </div>

      <div class="mb-5">
        <h4 class="text-sm font-bold text-sky-200 mb-2">🏅 Conquistas Românticas</h4>
        <div id="achievements-list" class="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs"></div>
      </div>

      <div>
        <h4 class="text-sm font-bold text-purple-200 mb-2">📸 Fotos Tiradas Juntos (<span id="photo-count">0</span>)</h4>
        <div id="photos-list" class="flex flex-wrap gap-2 text-xs"></div>
      </div>
    </div>
  </div>

  <!-- =========================================================
       MODAL: ÁUDIO & CONTROLES
       ========================================================= -->
  <div id="modal-audio" class="hidden fixed inset-0 z-30 bg-slate-950/70 backdrop-blur-sm flex items-center justify-center p-4 overflow-y-auto">
    <div class="glass-romantic w-full max-w-md rounded-3xl p-5 sm:p-6 my-auto">
      <div class="flex items-center justify-between gap-2 mb-4">
        <h3 class="text-xl font-extrabold text-white">🎵 Áudio &amp; Controles</h3>
        <button id="close-audio" class="btn-soft px-3 py-1.5 rounded-xl text-xs font-semibold text-pink-100 cursor-pointer">Fechar ✕</button>
      </div>

      <div class="space-y-3 mb-5 text-sm">
        <button id="toggle-music-btn" class="btn-soft w-full py-3 px-4 rounded-2xl flex items-center justify-between font-semibold text-pink-100 cursor-pointer">
          <span>🎶 Música Ambiente Romântica</span>
          <span id="music-status-lbl" class="text-pink-300 font-bold">Ligada</span>
        </button>

        <button id="toggle-sfx-btn" class="btn-soft w-full py-3 px-4 rounded-2xl flex items-center justify-between font-semibold text-sky-100 cursor-pointer">
          <span>🔔 Sons de Clique, Interação &amp; Especiais</span>
          <span id="sfx-status-lbl" class="text-sky-300 font-bold">Ligados</span>
        </button>
      </div>

      <div class="rounded-2xl p-3.5 bg-purple-950/50 border border-purple-300/20 text-xs text-purple-100/90 space-y-1.5">
        <div class="font-bold text-pink-200">Controles:</div>
        <div>• <b>Computador:</b> WASD / Setas para caminhar, arrastar mouse para girar câmera, scroll para zoom, clique em objetos brilhantes para descobrir surpresas.</div>
        <div>• <b>Celular / Toque:</b> Use o direcional na tela, botões de câmera ou toque nas interações do casal e no cenário.</div>
      </div>
    </div>
  </div>

  <script>
    (function () {
      'use strict';

      const STORAGE_KEY = 'nosso_universo_kauany_kauan_v1';

      // =========================================================
      // DADOS DE CENÁRIOS, PERSONALIZAÇÃO, CAPÍTULOS E CONQUISTAS
      // =========================================================
      const SCENES = [
        {
          id: 'jardim_magico',
          name: 'Jardim mágico',
          icon: '🌷',
          skyTop: 0x3b1d6e,
          skyBot: 0xf472b6,
          ground: 0x1e3a34,
          path: 0xf9a8d4,
          fog: 0x3b1d6e,
          ambient: 0xffd6ec,
          light: 0xffb3d9,
          particleColor: 0xf9a8d4,
          surprise: 'Flor Estelar Luminosa',
          surpriseDesc: 'Uma flor de pétalas lilases que brilha quando Kauany e Kauan se aproximam.'
        },
        {
          id: 'praia_por_do_sol',
          name: 'Praia ao pôr do sol',
          icon: '🌅',
          skyTop: 0x4c1d95,
          skyBot: 0xfb7185,
          ground: 0xfde68a,
          path: 0xfdba74,
          fog: 0x7c2d64,
          ambient: 0xffedd5,
          light: 0xfb923c,
          particleColor: 0xfef08a,
          surprise: 'Concha do Eco Doce',
          surpriseDesc: 'Uma concha nacarada encontrada à beira da areia dourada.'
        },
        {
          id: 'floresta_encantada',
          name: 'Floresta encantada',
          icon: '🧚‍♀️',
          skyTop: 0x0f2942,
          skyBot: 0x312e81,
          ground: 0x13382e,
          path: 0x67e8f9,
          fog: 0x112a46,
          ambient: 0xa5f3fc,
          light: 0x7dd3fc,
          particleColor: 0x86efac,
          surprise: 'Lanterna das Fadas',
          surpriseDesc: 'Uma pequena lanterna flutuante que ilumina o caminho do casal.'
        },
        {
          id: 'castelo_romantico',
          name: 'Castelo romântico',
          icon: '🏰',
          skyTop: 0x31105f,
          skyBot: 0xc084fc,
          ground: 0x2e234d,
          path: 0xf5d0fe,
          fog: 0x3b1764,
          ambient: 0xf3e8ff,
          light: 0xf0abfc,
          particleColor: 0xfde047,
          surprise: 'Chave da Torre das Rosas',
          surpriseDesc: 'Uma chave prateada com laço rosa guardada nos jardins do castelo.'
        },
        {
          id: 'cidade_noite',
          name: 'Cidade iluminada à noite',
          icon: '🌃',
          skyTop: 0x090d26,
          skyBot: 0x3730a3,
          ground: 0x181c36,
          path: 0x93c5fd,
          fog: 0x111840,
          ambient: 0xbfdbfe,
          light: 0x60a5fa,
          particleColor: 0xfde68a,
          surprise: 'Bilhete da Cobertura',
          surpriseDesc: 'Um bilhete carinhoso deixado sob as luzes da cidade.'
        },
        {
          id: 'ceu_galactico',
          name: 'Céu galáctico cheio de estrelas',
          icon: '🌌',
          skyTop: 0x050514,
          skyBot: 0x4c1d95,
          ground: 0x19123b,
          path: 0xc4b5fd,
          fog: 0x120b2e,
          ambient: 0xe9d5ff,
          light: 0xc084fc,
          particleColor: 0xf472b6,
          surprise: 'Estrela Cadente de Cristal',
          surpriseDesc: 'Um fragmento estelar que guarda um desejo feito a dois.'
        },
        {
          id: 'quarto_aconchegante',
          name: 'Quarto aconchegante',
          icon: '🕯️',
          skyTop: 0x2a123d,
          skyBot: 0x831843,
          ground: 0x3b1d36,
          path: 0xfbcfe8,
          fog: 0x2e133b,
          ambient: 0xfce7f3,
          light: 0xf9a8d4,
          particleColor: 0xfda4af,
          surprise: 'Ursinho de Pelúcia Azul',
          surpriseDesc: 'Um ursinho macio com fita azul no cantinho mais acolhedor.'
        },
        {
          id: 'parque_diversoes',
          name: 'Parque de diversões',
          icon: '🎡',
          skyTop: 0x1e1b4b,
          skyBot: 0xdb2777,
          ground: 0x251b47,
          path: 0xf9a8d4,
          fog: 0x2a184d,
          ambient: 0xfde2e4,
          light: 0xf472b6,
          particleColor: 0x67e8f9,
          surprise: 'Ticket Dourado da Roda-Gigante',
          surpriseDesc: 'Um ingresso brilhante para dar uma volta bem alto ao pôr da noite.'
        }
      ];

      const OUTFIT_COLORS = [
        { id: 'rosa', name: 'Rosa Romântico', hex: 0xf472b6 },
        { id: 'lilas', name: 'Lilás Suave', hex: 0xc084fc },
        { id: 'roxo', name: 'Roxo Crepúsculo', hex: 0x7e22ce },
        { id: 'azul', name: 'Azul Céu', hex: 0x38bdf8 },
        { id: 'marinho', name: 'Azul Noite', hex: 0x2563eb },
        { id: 'perola', name: 'Pérola Elegante', hex: 0xf8fafc }
      ];

      const KAUANY_OUTFITS = ['Vestido Romântico', 'Conjunto Moderno', 'Cardigã & Saia'];
      const KAUAN_OUTFITS = ['Camisa Casual Chic', 'Jaqueta Moderna', 'Suéter Estilo'];
      const HAIRSTYLES = ['Liso Clássico', 'Meio Preso', 'Franja Delicada'];
      const ACCESSORIES = ['Nenhum', 'Presilha Estrela', 'Colar Coração', 'Óculos Estil'];
      const SHOES = ['Tênis Fashion', 'Sapatilha / Loafer', 'Botinha Suave'];
      const APPEARANCES = ['Radiante', 'Doce & Sereno', 'Encantador'];

      const CHAPTERS = [
        {
          id: 1,
          title: 'Capítulo 1 — O Encontro no Jardim Mágico',
          sceneId: 'jardim_magico',
          text: 'Sob pétalas lilases e luzes suaves, Kauany sorri ao ver Kauan chegar com um olhar cheio de carinho. O jardim parece responder à alegria dos dois.',
          special: 'Cena Especial: As flores ao redor abrem-se em tons de rosa e azul quando os dois caminham juntos.',
          choices: [
            {
              label: 'Pegar na mão de Kauan e convidar para um passeio calmo',
              loveDelta: 3,
              scoreDelta: 120,
              pathTag: 'romantico',
              nextChapter: 2,
              reply: 'Kauan entrelaça os dedos com suavidade: “Cada passo com você é o meu lugar favorito.”'
            },
            {
              label: 'Trocar um abraço apertado e brincar sobre o jardim',
              loveDelta: 2,
              scoreDelta: 110,
              pathTag: 'alegre',
              nextChapter: 2,
              reply: 'Kauany ri com o coração quentinho enquanto o abraço transforma o momento em pura magia.'
            }
          ]
        },
        {
          id: 2,
          title: 'Capítulo 2 — Brisa Dourada na Praia ao Pôr do Sol',
          sceneId: 'praia_por_do_sol',
          text: 'O céu se pinta de rosa, lilás e dourado sobre o mar. As ondas tocam a areia macia enquanto Kauany e Kauan observam o horizonte.',
          special: 'Cena Especial: O reflexo do pôr do sol cria uma trilha luminosa que acompanha o casal.',
          choices: [
            {
              label: 'Sentar na areia e tirar uma foto especial do pôr do sol',
              loveDelta: 3,
              scoreDelta: 140,
              pathTag: 'romantico',
              nextChapter: 3,
              reply: 'A foto guarda o sorriso dos dois emoldurado pelo céu alaranjado e lilás.'
            },
            {
              label: 'Procurar uma surpresa escondida perto das ondas e presentear',
              loveDelta: 2,
              scoreDelta: 150,
              pathTag: 'aventureiro',
              nextChapter: 3,
              reply: 'Uma troca de presentes cheia de carinho faz os olhos dos dois brilharem.'
            }
          ]
        },
        {
          id: 3,
          title: 'Capítulo 3 — Sussurros na Floresta Encantada',
          sceneId: 'floresta_encantada',
          text: 'Na floresta encantada, luzes suaves dançam entre as árvores. Kauany e Kauan conversam sobre sonhos futuros e o quanto já cresceram juntos.',
          special: 'Cena Especial: Pequenas luzes encantadas giram ao redor do casal durante a conversa.',
          choices: [
            {
              label: 'Compartilhar um sonho íntimo sobre o futuro de vocês',
              loveDelta: 3,
              scoreDelta: 160,
              pathTag: 'romantico',
              nextChapter: 4,
              reply: 'Kauan escuta com atenção e promete estar ao lado de Kauany em cada capítulo.'
            },
            {
              label: 'Seguir uma trilha luminosa em busca de um segredo da floresta',
              loveDelta: 2,
              scoreDelta: 160,
              pathTag: 'aventureiro',
              nextChapter: 4,
              reply: 'A aventura fortalece a cumplicidade do casal entre risadas e descobertas.'
            }
          ]
        },
        {
          id: 4,
          title: 'Capítulo 4 — Valsa no Castelo Romântico',
          sceneId: 'castelo_romantico',
          text: 'No pátio iluminado do Castelo Romântico, uma melodia suave ecoa no ar. É o convite perfeito para dançar de rosto colado.',
          special: 'Cena Especial: Kauany e Kauan giram em uma dança harmoniosa sob luzes lilases e douradas.',
          choices: [
            {
              label: 'Dançar suavemente sob as luzes do castelo',
              loveDelta: 3,
              scoreDelta: 180,
              pathTag: 'romantico',
              nextChapter: 5,
              reply: 'Cada giro parece congelar o tempo em pura elegância e afeto.'
            },
            {
              label: 'Subir até o mirante e admirar o reino juntos',
              loveDelta: 2,
              scoreDelta: 170,
              pathTag: 'alegre',
              nextChapter: 5,
              reply: 'Lá do alto, o casal sente que nada pode abalar o que construíram.'
            }
          ]
        },
        {
          id: 5,
          title: 'Capítulo 5 — Luzes da Cidade Iluminada à Noite',
          sceneId: 'cidade_noite',
          text: 'As janelas e luzes da cidade cintilam como um céu invertido. Kauany e Kauan caminham lado a lado sentindo a energia da noite.',
          special: 'Cena Especial: Reflexos azuis e rosados iluminam o caminho enquanto eles trocam carinho.',
          choices: [
            {
              label: 'Parar num mirante e abraçar Kauan em silêncio carinhoso',
              loveDelta: 3,
              scoreDelta: 190,
              pathTag: 'romantico',
              nextChapter: 6,
              reply: 'Um abraço demorado que diz tudo sem precisar de palavras.'
            },
            {
              label: 'Surpreender com um pequeno presente da noite',
              loveDelta: 2,
              scoreDelta: 190,
              pathTag: 'aventureiro',
              nextChapter: 6,
              reply: 'O gesto inesperado arranca um sorriso radiante e cheio de gratidão.'
            }
          ]
        },
        {
          id: 6,
          title: 'Capítulo 6 — Sob o Céu Galáctico Cheio de Estrelas',
          sceneId: 'ceu_galactico',
          text: 'Nebulosas roxas, rosas e azuis envolvem o casal. Estrelas cruzam o céu enquanto Kauany e Kauan sentam juntos para observar o universo.',
          special: 'Cena Especial: Uma chuva suave de estrelas cadentes acompanha o pedido de um desejo a dois.',
          choices: [
            {
              label: 'Fazer um desejo juntos olhando para as estrelas',
              loveDelta: 4,
              scoreDelta: 220,
              pathTag: 'romantico',
              nextChapter: 7,
              reply: '“Que o nosso universo continue crescendo em amor e paz.”'
            },
            {
              label: 'Registrar esse momento mágico em uma foto estelar',
              loveDelta: 3,
              scoreDelta: 210,
              pathTag: 'alegre',
              nextChapter: 7,
              reply: 'Uma lembrança eterna iluminada por galáxias e corações.'
            }
          ]
        },
        {
          id: 7,
          title: 'Capítulo 7 — Refúgio no Quarto Aconchegante',
          sceneId: 'quarto_aconchegante',
          text: 'Após tantas paisagens grandiosas, o Quarto Aconchegante traz paz, luz quente e conforto. É o momento de relaxar e celebrar a conexão.',
          special: 'Cena Especial: Luzes quentes criam um clima íntimo e sereno para o casal.',
          choices: [
            {
              label: 'Conversar baixinho e relembrar os melhores momentos',
              loveDelta: 3,
              scoreDelta: 200,
              pathTag: 'romantico',
              nextChapter: 8,
              reply: 'Cada memória recontada reforça o quanto eles se entendem.'
            },
            {
              label: 'Preparar uma surpresa carinhosa antes da grande festa',
              loveDelta: 2,
              scoreDelta: 210,
              pathTag: 'aventureiro',
              nextChapter: 8,
              reply: 'A cumplicidade deixa tudo mais leve, divertido e especial.'
            }
          ]
        },
        {
          id: 8,
          title: 'Capítulo 8 — Final no Parque de Diversões',
          sceneId: 'parque_diversoes',
          text: 'Luzes coloridas, alegria e magia iluminam o Parque de Diversões para encerrar a jornada de Kauany e Kauan.',
          special: 'Cena Especial: A roda-gigante brilha ao fundo enquanto o casal celebra sua história.',
          choices: [
            {
              label: 'Escolher o Final Eterno: Promessa de Universo Infinito',
              loveDelta: 4,
              scoreDelta: 250,
              pathTag: 'romantico',
              nextChapter: 'ending_eternal',
              reply: ''
            },
            {
              label: 'Escolher o Final Radiante: Aventura Sem Fim',
              loveDelta: 3,
              scoreDelta: 240,
              pathTag: 'aventureiro',
              nextChapter: 'ending_adventure',
              reply: ''
            },
            {
              label: 'Escolher o Final Doce: Melodia do Coração',
              loveDelta: 3,
              scoreDelta: 240,
              pathTag: 'alegre',
              nextChapter: 'ending_harmony',
              reply: ''
            }
          ]
        }
      ];

      const ENDINGS = {
        ending_eternal: {
          title: 'Final Especial I — Nosso Universo Infinito 💗',
          text: 'De mãos dadas sob as luzes do parque e das estrelas, Kauany e Kauan celebram um amor profundo, sereno e eterno. Não importa o tempo ou a distância: o universo deles é feito de carinho diário e presença verdadeira.'
        },
        ending_adventure: {
          title: 'Final Especial II — Aventura Sem Fim ✨',
          text: 'Curiosos, unidos e cheios de energia, Kauany e Kauan transformam cada novo cenário em uma nova conquista. A viagem está apenas começando, e cada surpresa guardada pelo mundo tem o brilho do sorriso dos dois.'
        },
        ending_harmony: {
          title: 'Final Especial III — Melodia do Coração 🎶',
          text: 'Entre risadas, danças e olhares cúmplices, Kauany e Kauan encontram o ritmo perfeito da vida a dois. Uma história leve, luminosa e inesquecível que ficará guardada para sempre.'
        }
      };

      const ACHIEVEMENTS = [
        { id: 'first_touch', title: 'Primeiro Passo Juntos', desc: 'Realize sua primeira interação romântica com o casal.' },
        { id: 'hand_in_hand', title: 'Mãos Entrelaçadas', desc: 'Faça Kauany e Kauan andarem de mãos dadas.' },
        { id: 'warm_hug', title: 'Abraço Que Aquece', desc: 'Dê um abraço carinhoso entre Kauany e Kauan.' },
        { id: 'gift_giver', title: 'Coração Generoso', desc: 'Troque um presente especial entre o casal.' },
        { id: 'photo_memory', title: 'Álbum de Memórias', desc: 'Tire uma foto juntos durante a aventura.' },
        { id: 'star_seeker', title: 'Caçador de Surpresas', desc: 'Encontre pelo menos 3 objetos colecionáveis escondidos.' },
        { id: 'world_traveler', title: 'Exploradores de Universos', desc: 'Visite todos os 8 cenários mágicos.' },
        { id: 'ending_reached', title: 'História Concluída', desc: 'Alcance um dos finais da história de Kauany e Kauan.' }
      ];

      // =========================================================
      // ESTADO DO JOGO & SAVE/LOAD (LOCALSTORAGE)
      // =========================================================
      function defaultState() {
        return {
          hasStarted: false,
          chapterId: 1,
          sceneId: 'jardim_magico',
          love: 12,
          score: 0,
          pathTags: [],
          collectibles: [],
          achievements: [],
          photos: [],
          visitedScenes: ['jardim_magico'],
          completedQuests: [],
          endingId: null,
          coupleAction: 'walk',
          coupleStatusText: '💞 Kauany & Kauan estão caminhando juntos',
          playerPos: { x: 0, z: 1.5 },
          audio: {
            musicOn: true,
            sfxOn: true
          },
          kauany: {
            outfit: 'Vestido Romântico',
            colorId: 'rosa',
            hair: 'Liso Clássico',
            accessory: 'Presilha Estrela',
            shoes: 'Tênis Fashion',
            appearance: 'Radiante'
          },
          kauan: {
            outfit: 'Camisa Casual Chic',
            colorId: 'azul',
            hair: 'Liso Clássico',
            accessory: 'Colar Coração',
            shoes: 'Tênis Fashion',
            appearance: 'Encantador'
          }
        };
      }

      let gameState = loadSave() || defaultState();

      function loadSave() {
        try {
          const raw = localStorage.getItem(STORAGE_KEY);
          if (!raw) return null;
          const parsed = JSON.parse(raw);
          const base = defaultState();
          return {
            ...base,
            ...parsed,
            audio: { ...base.audio, ...(parsed.audio || {}) },
            kauany: { ...base.kauany, ...(parsed.kauany || {}) },
            kauan: { ...base.kauan, ...(parsed.kauan || {}) },
            playerPos: { ...base.playerPos, ...(parsed.playerPos || {}) }
          };
        } catch (_) {
          return null;
        }
      }

      function persistState() {
        try {
          localStorage.setItem(STORAGE_KEY, JSON.stringify(gameState));
          refreshMenuButtons();
        } catch (_) {}
      }

      // =========================================================
      // ÁUDIO ROMÂNTICO (WEB AUDIO API — SEM ARQUIVOS EXTERNOS)
      // =========================================================
      const AudioEngine = {
        ctx: null,
        musicTimer: null,
        stepIndex: 0,
        // Gentle romantic chord progression (Fmaj7 - Em7 - Dm7 - Cmaj7) in Hz
        melody: [
          349.23, 440.00, 523.25, 659.25,
          329.63, 392.00, 493.88, 587.33,
          293.66, 349.23, 440.00, 523.25,
          261.63, 329.63, 392.00, 523.25
        ],

        ensureCtx() {
          if (!this.ctx) {
            const AC = window.AudioContext || window.webkitAudioContext;
            if (AC) {
              this.ctx = new AC();
            }
          }
          if (this.ctx && this.ctx.state === 'suspended') {
            this.ctx.resume().catch(() => {});
          }
        },

        playClick() {
          if (!gameState.audio.sfxOn) return;
          this.ensureCtx();
          if (!this.ctx) return;
          const now = this.ctx.currentTime;
          const osc = this.ctx.createOscillator();
          const gain = this.ctx.createGain();
          osc.type = 'sine';
          osc.frequency.setValueAtTime(660, now);
          osc.frequency.exponentialRampToValueAtTime(880, now + 0.07);
          gain.gain.setValueAtTime(0.06, now);
          gain.gain.exponentialRampToValueAtTime(0.0008, now + 0.08);
          osc.connect(gain);
          gain.connect(this.ctx.destination);
          osc.start(now);
          osc.stop(now + 0.085);
        },

        playInteraction() {
          if (!gameState.audio.sfxOn) return;
          this.ensureCtx();
          if (!this.ctx) return;
          const notes = [523.25, 659.25, 783.99];
          notes.forEach((freq, idx) => {
            const now = this.ctx.currentTime + idx * 0.075;
            const osc = this.ctx.createOscillator();
            const gain = this.ctx.createGain();
            osc.type = 'triangle';
            osc.frequency.setValueAtTime(freq, now);
            gain.gain.setValueAtTime(0.065, now);
            gain.gain.exponentialRampToValueAtTime(0.0008, now + 0.18);
            osc.connect(gain);
            gain.connect(this.ctx.destination);
            osc.start(now);
            osc.stop(now + 0.19);
          });
        },

        playSpecial() {
          if (!gameState.audio.sfxOn) return;
          this.ensureCtx();
          if (!this.ctx) return;
          const chord = [523.25, 659.25, 783.99, 1046.5];
          chord.forEach((freq, idx) => {
            const now = this.ctx.currentTime + idx * 0.06;
            const osc = this.ctx.createOscillator();
            const gain = this.ctx.createGain();
            osc.type = 'sine';
            osc.frequency.setValueAtTime(freq, now);
            gain.gain.setValueAtTime(0.075, now);
            gain.gain.exponentialRampToValueAtTime(0.0008, now + 0.42);
            osc.connect(gain);
            gain.connect(this.ctx.destination);
            osc.start(now);
            osc.stop(now + 0.44);
          });
        },

        startMusicLoop() {
          if (this.musicTimer) return;
          this.musicTimer = setInterval(() => {
            if (!gameState.audio.musicOn) return;
            this.ensureCtx();
            if (!this.ctx || this.ctx.state !== 'running') return;
            const now = this.ctx.currentTime;
            const freq = this.melody[this.stepIndex % this.melody.length];
            this.stepIndex++;
            const osc = this.ctx.createOscillator();
            const gain = this.ctx.createGain();
            osc.type = 'sine';
            osc.frequency.setValueAtTime(freq, now);
            gain.gain.setValueAtTime(0.0001, now);
            gain.gain.linearRampToValueAtTime(0.028, now + 0.08);
            gain.gain.exponentialRampToValueAtTime(0.0005, now + 0.52);
            osc.connect(gain);
            gain.connect(this.ctx.destination);
            osc.start(now);
            osc.stop(now + 0.55);
          }, 480);
        }
      };

      // =========================================================
      // NOTIFICAÇÕES, PONTUAÇÃO & CONQUISTAS
      // =========================================================
      let toastTimeout = null;
      function showToast(text, icon = '💗') {
        const box = document.getElementById('toast-box');
        document.getElementById('toast-icon').textContent = icon;
        document.getElementById('toast-text').textContent = text;
        box.classList.remove('hidden');
        if (toastTimeout) clearTimeout(toastTimeout);
        toastTimeout = setTimeout(() => {
          box.classList.add('hidden');
        }, 3000);
      }

      function addScore(pts) {
        gameState.score = Math.max(0, gameState.score + pts);
      }

      function addLove(delta) {
        gameState.love = Math.max(0, gameState.love + delta);
      }

      function unlockAchievement(id) {
        if (gameState.achievements.includes(id)) return;
        gameState.achievements.push(id);
        const ach = ACHIEVEMENTS.find(a => a.id === id);
        if (ach) {
          addScore(100);
          AudioEngine.playSpecial();
          showToast(`Conquista desbloqueada: ${ach.title} (+100 pts)`, '🏅');
        }
      }

      function collectSceneSurprise(sceneObj) {
        if (!gameState.collectibles.includes(sceneObj.id)) {
          gameState.collectibles.push(sceneObj.id);
          addScore(150);
          addLove(2);
          AudioEngine.playSpecial();
          spawnBurst(gameState.playerPos.x, 1.3, gameState.playerPos.z, 0xfde047);
          showToast(`Surpresa encontrada: ${sceneObj.surprise}! (+150 pts)`, '🎁');
          if (gameState.collectibles.length >= 3) {
            unlockAchievement('star_seeker');
          }
          persistState();
          updateHUD();
        } else {
          AudioEngine.playInteraction();
          showToast(`${sceneObj.surprise} já faz parte do seu álbum!`, '✨');
        }
      }

      // =========================================================
      // CENA 3D (THREE.JS) — 8 CENÁRIOS, PERSONAGENS & ANIMAÇÕES
      // =========================================================
      const canvas = document.getElementById('scene-canvas');
      const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'default' });
      renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.75));
      renderer.setSize(window.innerWidth, window.innerHeight);
      renderer.shadowMap.enabled = true;
      renderer.shadowMap.type = THREE.PCFSoftShadowMap;

      const scene = new THREE.Scene();
      const camera = new THREE.PerspectiveCamera(48, window.innerWidth / window.innerHeight, 0.1, 140);

      // Lighting
      const hemiLight = new THREE.HemisphereLight(0xffd6ec, 0x1e1b4b, 0.9);
      scene.add(hemiLight);

      const dirLight = new THREE.DirectionalLight(0xfff1f2, 1.15);
      dirLight.position.set(8, 15, 10);
      dirLight.castShadow = true;
      dirLight.shadow.mapSize.width = 1024;
      dirLight.shadow.mapSize.height = 1024;
      dirLight.shadow.camera.near = 2;
      dirLight.shadow.camera.far = 42;
      const dCam = 13;
      dirLight.shadow.camera.left = -dCam;
      dirLight.shadow.camera.right = dCam;
      dirLight.shadow.camera.top = dCam;
      dirLight.shadow.camera.bottom = -dCam;
      scene.add(dirLight);

      const rimLight = new THREE.PointLight(0xc084fc, 0.85, 25);
      rimLight.position.set(-6, 5, -5);
      scene.add(rimLight);

      // Groups
      const envGroup = new THREE.Group();
      const propsGroup = new THREE.Group();
      const particlesGroup = new THREE.Group();
      const burstGroup = new THREE.Group();
      scene.add(envGroup, propsGroup, particlesGroup, burstGroup);

      // Collectible marker mesh (clickable / touchable in 3D)
      let surpriseMesh = null;

      function getColorHex(colorId) {
        const found = OUTFIT_COLORS.find(c => c.id === colorId);
        return found ? found.hex : 0xf472b6;
      }

      // Build expressive stylized 3D character for Kauany or Kauan
      function buildCharacterMesh(role) {
        const root = new THREE.Group();

        const skinHex = role === 'kauany' ? 0xb87a56 : 0xf2ccb5;
        const hairHex = 0x1b1626;
        const cfg = role === 'kauany' ? gameState.kauany : gameState.kauan;
        const outfitHex = getColorHex(cfg.colorId);
        const shoeHex = cfg.shoes === 'Tênis Fashion' ? 0xf8fafc : (cfg.shoes === 'Sapatilha / Loafer' ? 0xf472b6 : 0x6d28d9);

        const skinMat = new THREE.MeshStandardMaterial({ color: skinHex, roughness: 0.55 });
        const hairMat = new THREE.MeshStandardMaterial({ color: hairHex, roughness: 0.45 });
        const outfitMat = new THREE.MeshStandardMaterial({ color: outfitHex, roughness: 0.45, metalness: 0.08 });
        const shoeMat = new THREE.MeshStandardMaterial({ color: shoeHex, roughness: 0.5 });

        // Legs & Shoes
        const legGeo = new THREE.CylinderGeometry(0.11, 0.095, 0.65, 12);
        const leftLeg = new THREE.Mesh(legGeo, skinMat);
        leftLeg.position.set(-0.16, 0.34, 0);
        leftLeg.castShadow = true;

        const rightLeg = new THREE.Mesh(legGeo, skinMat);
        rightLeg.position.set(0.16, 0.34, 0);
        rightLeg.castShadow = true;

        const shoeGeo = new THREE.BoxGeometry(0.22, 0.14, 0.34);
        const leftShoe = new THREE.Mesh(shoeGeo, shoeMat);
        leftShoe.position.set(0, -0.32, 0.05);
        leftShoe.castShadow = true;
        leftLeg.add(leftShoe);

        const rightShoe = new THREE.Mesh(shoeGeo, shoeMat);
        rightShoe.position.set(0, -0.32, 0.05);
        rightShoe.castShadow = true;
        rightLeg.add(rightShoe);

        root.add(leftLeg, rightLeg);

        // Torso / Outfit
        const torsoGroup = new THREE.Group();
        torsoGroup.position.set(0, 0.96, 0);

        if (role === 'kauany') {
          if (cfg.outfit === 'Vestido Romântico') {
            const bodice = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.26, 0.42, 14), outfitMat);
            bodice.position.y = 0.14;
            bodice.castShadow = true;
            const skirt = new THREE.Mesh(new THREE.ConeGeometry(0.46, 0.55, 18), outfitMat);
            skirt.position.y = -0.22;
            skirt.castShadow = true;
            torsoGroup.add(bodice, skirt);
          } else if (cfg.outfit === 'Conjunto Moderno') {
            const top = new THREE.Mesh(new THREE.BoxGeometry(0.48, 0.34, 0.28), outfitMat);
            top.position.y = 0.18;
            top.castShadow = true;
            const skirt = new THREE.Mesh(new THREE.CylinderGeometry(0.24, 0.38, 0.32, 16), outfitMat);
            skirt.position.y = -0.14;
            skirt.castShadow = true;
            torsoGroup.add(top, skirt);
          } else {
            const top = new THREE.Mesh(new THREE.CylinderGeometry(0.21, 0.23, 0.36, 14), skinMat);
            top.position.y = 0.14;
            const cardi = new THREE.Mesh(new THREE.BoxGeometry(0.54, 0.46, 0.32), outfitMat);
            cardi.position.y = 0.08;
            cardi.castShadow = true;
            torsoGroup.add(top, cardi);
          }
        } else {
          // Kauan
          if (cfg.outfit === 'Jaqueta Moderna') {
            const jacket = new THREE.Mesh(new THREE.BoxGeometry(0.56, 0.58, 0.32), outfitMat);
            jacket.position.y = 0.08;
            jacket.castShadow = true;
            torsoGroup.add(jacket);
          } else if (cfg.outfit === 'Suéter Estilo') {
            const sweater = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.24, 0.56, 14), outfitMat);
            sweater.position.y = 0.08;
            sweater.castShadow = true;
            torsoGroup.add(sweater);
          } else {
            const shirt = new THREE.Mesh(new THREE.BoxGeometry(0.52, 0.56, 0.29), outfitMat);
            shirt.position.y = 0.08;
            shirt.castShadow = true;
            torsoGroup.add(shirt);
          }
        }

        // Arms
        const armGeo = new THREE.CylinderGeometry(0.085, 0.075, 0.56, 10);
        const leftArmPivot = new THREE.Group();
        leftArmPivot.position.set(-0.34, 0.28, 0);
        const leftArmMesh = new THREE.Mesh(armGeo, skinMat);
        leftArmMesh.position.y = -0.24;
        leftArmMesh.castShadow = true;
        leftArmPivot.add(leftArmMesh);

        const rightArmPivot = new THREE.Group();
        rightArmPivot.position.set(0.34, 0.28, 0);
        const rightArmMesh = new THREE.Mesh(armGeo, skinMat);
        rightArmMesh.position.y = -0.24;
        rightArmMesh.castShadow = true;
        rightArmPivot.add(rightArmMesh);

        torsoGroup.add(leftArmPivot, rightArmPivot);
        root.add(torsoGroup);

        // Head & Hair
        const headGroup = new THREE.Group();
        headGroup.position.set(0, 1.54, 0);

        const headScaleY = cfg.appearance === 'Doce & Sereno' ? 1.03 : 1.0;
        const headMesh = new THREE.Mesh(new THREE.SphereGeometry(0.27, 18, 16), skinMat);
        headMesh.scale.set(1, headScaleY, 0.98);
        headMesh.castShadow = true;
        headGroup.add(headMesh);

        // Delicate eyes & gentle blush
        const eyeMat = new THREE.MeshBasicMaterial({ color: 0x1e1b4b });
        const eyeL = new THREE.Mesh(new THREE.SphereGeometry(0.032, 8, 8), eyeMat);
        eyeL.position.set(-0.09, 0.02, 0.24);
        const eyeR = new THREE.Mesh(new THREE.SphereGeometry(0.032, 8, 8), eyeMat);
        eyeR.position.set(0.09, 0.02, 0.24);

        const blushMat = new THREE.MeshBasicMaterial({ color: 0xf472b6 });
        const blushL = new THREE.Mesh(new THREE.SphereGeometry(0.04, 8, 8), blushMat);
        blushL.scale.set(1.2, 0.6, 0.5);
        blushL.position.set(-0.14, -0.04, 0.23);
        const blushR = blushL.clone();
        blushR.position.x = 0.14;

        headGroup.add(eyeL, eyeR, blushL, blushR);

        // Straight dark hair (medium length for Kauany, stylish straight dark for Kauan)
        const crownHair = new THREE.Mesh(
          new THREE.SphereGeometry(0.288, 18, 16, 0, Math.PI * 2, 0, Math.PI * 0.62),
          hairMat
        );
        crownHair.position.set(0, 0.03, -0.02);
        crownHair.castShadow = true;
        headGroup.add(crownHair);

        if (role === 'kauany') {
          // Straight dark medium-length hair falling around shoulders
          const backHair = new THREE.Mesh(new THREE.BoxGeometry(0.52, 0.56, 0.18), hairMat);
          backHair.position.set(0, -0.18, -0.14);
          backHair.castShadow = true;

          const sideL = new THREE.Mesh(new THREE.BoxGeometry(0.11, 0.48, 0.24), hairMat);
          sideL.position.set(-0.24, -0.14, -0.02);
          sideL.castShadow = true;

          const sideR = sideL.clone();
          sideR.position.x = 0.24;

          headGroup.add(backHair, sideL, sideR);
        } else {
          // Kauan straight dark neat hair
          const fringe = new THREE.Mesh(new THREE.BoxGeometry(0.46, 0.14, 0.16), hairMat);
          fringe.position.set(0, 0.14, 0.16);
          fringe.rotation.x = 0.15;
          const nape = new THREE.Mesh(new THREE.BoxGeometry(0.48, 0.22, 0.16), hairMat);
          nape.position.set(0, -0.04, -0.16);
          headGroup.add(fringe, nape);
        }

        if (cfg.hair === 'Meio Preso') {
          const bun = new THREE.Mesh(new THREE.SphereGeometry(0.11, 10, 10), hairMat);
          bun.position.set(0, 0.24, -0.18);
          headGroup.add(bun);
        } else if (cfg.hair === 'Franja Delicada') {
          const bangs = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.1, 0.08), hairMat);
          bangs.position.set(0, 0.11, 0.23);
          headGroup.add(bangs);
        }

        // Accessories
        if (cfg.accessory === 'Presilha Estrela') {
          const star = new THREE.Mesh(
            new THREE.OctahedronGeometry(0.075, 0),
            new THREE.MeshStandardMaterial({ color: 0xfde047, emissive: 0xf59e0b, emissiveIntensity: 0.35 })
          );
          star.position.set(0.18, 0.2, 0.15);
          headGroup.add(star);
        } else if (cfg.accessory === 'Colar Coração') {
          const pendant = new THREE.Mesh(
            new THREE.OctahedronGeometry(0.065, 0),
            new THREE.MeshStandardMaterial({ color: 0xf472b6, emissive: 0xec4899, emissiveIntensity: 0.4 })
          );
          pendant.position.set(0, -0.34, 0.22);
          headGroup.add(pendant);
        } else if (cfg.accessory === 'Óculos Estil') {
          const gMat = new THREE.MeshStandardMaterial({ color: 0x38bdf8, metalness: 0.5, roughness: 0.2 });
          const gl = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.08, 0.04), gMat);
          gl.position.set(-0.09, 0.02, 0.26);
          const gr = gl.clone();
          gr.position.x = 0.09;
          headGroup.add(gl, gr);
        }

        root.add(headGroup);

        root.userData = {
          role,
          leftLeg,
          rightLeg,
          leftArmPivot,
          rightArmPivot,
          torsoGroup,
          headGroup
        };
        return root;
      }

      let kauanyMesh = buildCharacterMesh('kauany');
      let kauanMesh = buildCharacterMesh('kauan');
      scene.add(kauanyMesh, kauanMesh);

      function rebuildCharacters() {
        scene.remove(kauanyMesh);
        scene.remove(kauanMesh);
        kauanyMesh = buildCharacterMesh('kauany');
        kauanMesh = buildCharacterMesh('kauan');
        scene.add(kauanyMesh, kauanMesh);
      }

      // Build 1 of the 8 distinct 3D environments
      let particlesData = [];
      function buildEnvironment(sceneId) {
        while (envGroup.children.length) envGroup.remove(envGroup.children[0]);
        while (propsGroup.children.length) propsGroup.remove(propsGroup.children[0]);
        while (particlesGroup.children.length) particlesGroup.remove(particlesGroup.children[0]);
        particlesData = [];

        const sObj = SCENES.find(s => s.id === sceneId) || SCENES[0];
        scene.background = new THREE.Color(sObj.skyTop);
        scene.fog = new THREE.FogExp2(sObj.fog, 0.022);
        hemiLight.color.setHex(sObj.ambient);
        dirLight.color.setHex(sObj.light);

        // Ground & romantic path
        const ground = new THREE.Mesh(
          new THREE.CircleGeometry(24, 40),
          new THREE.MeshStandardMaterial({ color: sObj.ground, roughness: 0.85 })
        );
        ground.rotation.x = -Math.PI / 2;
        ground.receiveShadow = true;
        envGroup.add(ground);

        const path = new THREE.Mesh(
          new THREE.RingGeometry(1.2, 4.4, 32),
          new THREE.MeshStandardMaterial({ color: sObj.path, roughness: 0.7 })
        );
        path.rotation.x = -Math.PI / 2;
        path.position.y = 0.02;
        path.receiveShadow = true;
        envGroup.add(path);

        // Environment-specific 3D landmarks
        const addTreeOrPillar = (x, z, h, r, col, topCol) => {
          const trunk = new THREE.Mesh(
            new THREE.CylinderGeometry(r * 0.4, r * 0.55, h, 8),
            new THREE.MeshStandardMaterial({ color: col, roughness: 0.8 })
          );
          trunk.position.set(x, h * 0.5, z);
          trunk.castShadow = true;
          const crown = new THREE.Mesh(
            new THREE.DodecahedronGeometry(r * 1.4, 0),
            new THREE.MeshStandardMaterial({ color: topCol, roughness: 0.5 })
          );
          crown.position.set(x, h + r * 0.8, z);
          crown.castShadow = true;
          propsGroup.add(trunk, crown);
        };

        if (sceneId === 'jardim_magico') {
          for (let i = 0; i < 8; i++) {
            const ang = (i / 8) * Math.PI * 2;
            addTreeOrPillar(Math.cos(ang) * 7.5, Math.sin(ang) * 7.5, 2.2, 0.75, 0x5c3a63, i % 2 === 0 ? 0xf472b6 : 0xc084fc);
          }
        } else if (sceneId === 'praia_por_do_sol') {
          const sea = new THREE.Mesh(
            new THREE.PlaneGeometry(45, 16),
            new THREE.MeshStandardMaterial({ color: 0x38bdf8, roughness: 0.25, metalness: 0.2 })
          );
          sea.rotation.x = -Math.PI / 2;
          sea.position.set(0, -0.05, -12);
          envGroup.add(sea);
          addTreeOrPillar(-6.5, 3.5, 3.2, 0.5, 0x7c4a2d, 0xfb7185);
          addTreeOrPillar(6.8, 2.8, 3.0, 0.5, 0x7c4a2d, 0xfbbf24);
        } else if (sceneId === 'floresta_encantada') {
          for (let i = 0; i < 10; i++) {
            const ang = (i / 10) * Math.PI * 2;
            addTreeOrPillar(Math.cos(ang) * 7.2, Math.sin(ang) * 7.2, 3.0, 0.85, 0x2d2438, 0x34d399);
          }
        } else if (sceneId === 'castelo_romantico') {
          const towerMat = new THREE.MeshStandardMaterial({ color: 0xe9d5ff, roughness: 0.5 });
          const roofMat = new THREE.MeshStandardMaterial({ color: 0xec4899, roughness: 0.4 });
          [[-5.5, -5.5], [5.5, -5.5], [-5.5, 5.5], [5.5, 5.5]].forEach(([tx, tz]) => {
            const base = new THREE.Mesh(new THREE.CylinderGeometry(0.95, 1.1, 4.2, 12), towerMat);
            base.position.set(tx, 2.1, tz);
            base.castShadow = true;
            const roof = new THREE.Mesh(new THREE.ConeGeometry(1.25, 1.8, 12), roofMat);
            roof.position.set(tx, 5.1, tz);
            roof.castShadow = true;
            propsGroup.add(base, roof);
          });
        } else if (sceneId === 'cidade_noite') {
          const bCols = [0x1e293b, 0x312e81, 0x1e1b4b];
          for (let i = 0; i < 8; i++) {
            const ang = (i / 8) * Math.PI * 2;
            const h = 3.5 + (i % 4) * 1.4;
            const bldg = new THREE.Mesh(
              new THREE.BoxGeometry(1.6, h, 1.6),
              new THREE.MeshStandardMaterial({ color: bCols[i % bCols.length], roughness: 0.4, metalness: 0.3 })
            );
            bldg.position.set(Math.cos(ang) * 8.2, h * 0.5, Math.sin(ang) * 8.2);
            bldg.castShadow = true;
            propsGroup.add(bldg);
          }
        } else if (sceneId === 'ceu_galactico') {
          for (let i = 0; i < 7; i++) {
            const ang = (i / 7) * Math.PI * 2;
            const orb = new THREE.Mesh(
              new THREE.OctahedronGeometry(0.75, 1),
              new THREE.MeshStandardMaterial({ color: 0xc084fc, emissive: 0x7e22ce, emissiveIntensity: 0.45 })
            );
            orb.position.set(Math.cos(ang) * 6.8, 1.8 + (i % 3) * 0.7, Math.sin(ang) * 6.8);
            propsGroup.add(orb);
          }
        } else if (sceneId === 'quarto_aconchegante') {
          const lamp = new THREE.Mesh(
            new THREE.CylinderGeometry(0.45, 0.65, 1.5, 14),
            new THREE.MeshStandardMaterial({ color: 0xf472b6, emissive: 0xdb2777, emissiveIntensity: 0.35 })
          );
          lamp.position.set(-4.5, 0.75, -3.5);
          lamp.castShadow = true;
          const cushion = new THREE.Mesh(
            new THREE.SphereGeometry(0.7, 14, 12),
            new THREE.MeshStandardMaterial({ color: 0x93c5fd, roughness: 0.7 })
          );
          cushion.scale.set(1.2, 0.55, 1.2);
          cushion.position.set(4.2, 0.35, -3.2);
          propsGroup.add(lamp, cushion);
        } else if (sceneId === 'parque_diversoes') {
          // Stylized Ferris wheel arch
          const wheel = new THREE.Mesh(
            new THREE.TorusGeometry(3.2, 0.14, 10, 28),
            new THREE.MeshStandardMaterial({ color: 0xf472b6, emissive: 0xec4899, emissiveIntensity: 0.35 })
          );
          wheel.position.set(0, 3.6, -7.5);
          propsGroup.add(wheel);
          addTreeOrPillar(-6, -5, 2.0, 0.55, 0x312e81, 0x38bdf8);
          addTreeOrPillar(6, -5, 2.0, 0.55, 0x312e81, 0xfbbf24);
        }

        // Hidden surprise collectible in this scene
        const alreadyCollected = gameState.collectibles.includes(sceneId);
        surpriseMesh = new THREE.Mesh(
          new THREE.OctahedronGeometry(0.36, 0),
          new THREE.MeshStandardMaterial({
            color: alreadyCollected ? 0x94a3b8 : 0xfde047,
            emissive: alreadyCollected ? 0x334155 : 0xf59e0b,
            emissiveIntensity: alreadyCollected ? 0.15 : 0.65,
            roughness: 0.25
          })
        );
        surpriseMesh.position.set(3.4, 0.85, -2.6);
        surpriseMesh.castShadow = true;
        surpriseMesh.userData = { isSurprise: true, sceneId };
        propsGroup.add(surpriseMesh);

        // Ambient floating particles (hearts / stars / light motes)
        const pGeo = new THREE.OctahedronGeometry(0.11, 0);
        const pMat = new THREE.MeshBasicMaterial({ color: sObj.particleColor });
        for (let i = 0; i < 42; i++) {
          const pm = new THREE.Mesh(pGeo, pMat);
          pm.position.set(
            (Math.random() - 0.5) * 18,
            0.6 + Math.random() * 6.5,
            (Math.random() - 0.5) * 18
          );
          particlesGroup.add(pm);
          particlesData.push({
            mesh: pm,
            baseY: pm.position.y,
            speed: 0.8 + Math.random() * 1.4,
            phase: Math.random() * Math.PI * 2
          });
        }
      }

      // Burst effect for romantic interactions & discoveries
      let bursts = [];
      function spawnBurst(x, y, z, colorHex = 0xf472b6) {
        const geo = new THREE.OctahedronGeometry(0.12, 0);
        const mat = new THREE.MeshBasicMaterial({ color: colorHex });
        for (let i = 0; i < 14; i++) {
          const m = new THREE.Mesh(geo, mat);
          m.position.set(x, y, z);
          const angle = (i / 14) * Math.PI * 2;
          const spd = 1.2 + Math.random() * 1.8;
          burstGroup.add(m);
          bursts.push({
            mesh: m,
            vx: Math.cos(angle) * spd,
            vy: 1.5 + Math.random() * 2.2,
            vz: Math.sin(angle) * spd,
            life: 0.9
          });
        }
      }

      // =========================================================
      // CAMERA & MOVEMENT CONTROLS (KEYBOARD, MOUSE & TOUCH)
      // =========================================================
      const camState = {
        yaw: 0.35,
        pitch: 0.58,
        distance: 10.5,
        dragging: false,
        lastX: 0,
        lastY: 0,
        moved: false
      };

      const keysDown = new Set();
      const padDir = { x: 0, z: 0 };
      let actionTimer = 0;

      window.addEventListener('keydown', (e) => {
        keysDown.add(e.key.toLowerCase());
      });
      window.addEventListener('keyup', (e) => {
        keysDown.delete(e.key.toLowerCase());
      });

      const raycaster = new THREE.Raycaster();
      const pointerNDC = new THREE.Vector2();

      canvas.addEventListener('pointerdown', (e) => {
        AudioEngine.ensureCtx();
        camState.dragging = true;
        camState.lastX = e.clientX;
        camState.lastY = e.clientY;
        camState.moved = false;
      });

      window.addEventListener('pointermove', (e) => {
        if (!camState.dragging) return;
        const dx = e.clientX - camState.lastX;
        const dy = e.clientY - camState.lastY;
        if (Math.hypot(dx, dy) > 4) camState.moved = true;
        camState.yaw -= dx * 0.007;
        camState.pitch = Math.max(0.22, Math.min(1.25, camState.pitch + dy * 0.005));
        camState.lastX = e.clientX;
        camState.lastY = e.clientY;
      });

      window.addEventListener('pointerup', (e) => {
        if (!camState.dragging) return;
        camState.dragging = false;
        if (!camState.moved && gameState.hasStarted) {
          const rect = canvas.getBoundingClientRect();
          pointerNDC.x = ((e.clientX - rect.left) / rect.width) * 2 - 1;
          pointerNDC.y = -((e.clientY - rect.top) / rect.height) * 2 + 1;
          raycaster.setFromCamera(pointerNDC, camera);
          const hits = raycaster.intersectObjects(propsGroup.children, true);
          for (const h of hits) {
            if (h.object.userData && h.object.userData.isSurprise) {
              const sObj = SCENES.find(s => s.id === h.object.userData.sceneId);
              if (sObj) collectSceneSurprise(sObj);
              return;
            }
          }
          // Gentle romantic heart burst where tapped
          const pt = new THREE.Vector3();
          raycaster.ray.at(8, pt);
          spawnBurst(
            Math.max(-6, Math.min(6, pt.x)),
            Math.max(0.8, Math.min(3, pt.y)),
            Math.max(-6, Math.min(6, pt.z)),
            0xf472b6
          );
          AudioEngine.playInteraction();
        }
      });

      canvas.addEventListener('wheel', (e) => {
        e.preventDefault();
        camState.distance = Math.max(5.5, Math.min(18, camState.distance + e.deltaY * 0.008));
      }, { passive: false });

      function bindHoldButton(btnId, dx, dz) {
        const el = document.getElementById(btnId);
        const setVal = (active) => {
          padDir.x = active ? dx : 0;
          padDir.z = active ? dz : 0;
          if (active) {
            gameState.coupleAction = 'walk';
            gameState.coupleStatusText = '🚶‍♀️🚶‍♂️ Kauany & Kauan caminhando juntos';
          }
        };
        el.addEventListener('pointerdown', (e) => { e.stopPropagation(); AudioEngine.playClick(); setVal(true); });
        ['pointerup', 'pointerleave', 'pointercancel'].forEach(ev => {
          el.addEventListener(ev, () => setVal(false));
        });
      }

      bindHoldButton('pad-up', 0, -1);
      bindHoldButton('pad-down', 0, 1);
      bindHoldButton('pad-left', -1, 0);
      bindHoldButton('pad-right', 1, 0);

      document.getElementById('pad-center').addEventListener('click', (e) => {
        e.stopPropagation();
        triggerCoupleInteraction('hug');
      });

      document.getElementById('cam-rot-l').addEventListener('click', () => { AudioEngine.playClick(); camState.yaw -= 0.32; });
      document.getElementById('cam-rot-r').addEventListener('click', () => { AudioEngine.playClick(); camState.yaw += 0.32; });
      document.getElementById('cam-zoom-in').addEventListener('click', () => { AudioEngine.playClick(); camState.distance = Math.max(5.5, camState.distance - 1.4); });
      document.getElementById('cam-zoom-out').addEventListener('click', () => { AudioEngine.playClick(); camState.distance = Math.min(18, camState.distance + 1.4); });

      // =========================================================
      // INTERAÇÕES DO CASAL
      // =========================================================
      function triggerCoupleInteraction(action) {
        AudioEngine.playInteraction();
        gameState.coupleAction = action;
        actionTimer = 2.6;
        unlockAchievement('first_touch');

        const px = gameState.playerPos.x;
        const pz = gameState.playerPos.z;

        if (action === 'walk') {
          gameState.coupleStatusText = '🚶‍♀️🚶‍♂️ Andando juntos pelo cenário';
          addScore(15);
          showToast('Kauany e Kauan caminham lado a lado.', '🚶‍♀️');
        } else if (action === 'hold_hands') {
          gameState.coupleStatusText = '🤝 De mãos dadas com muito carinho';
          addLove(1);
          addScore(25);
          unlockAchievement('hand_in_hand');
          spawnBurst(px, 1.2, pz, 0xf472b6);
          showToast('Mãos dadas! Sintonia romântica +1', '🤝');
        } else if (action === 'hug') {
          gameState.coupleStatusText = '🤗 Abraço carinhoso entre Kauany e Kauan';
          addLove(2);
          addScore(35);
          unlockAchievement('warm_hug');
          spawnBurst(px, 1.4, pz, 0xfb7185);
          showToast('Um abraço bem apertado e cheio de amor!', '🤗');
        } else if (action === 'gift') {
          gameState.coupleStatusText = '🎁 Trocando presentes simbólicos';
          addLove(2);
          addScore(45);
          unlockAchievement('gift_giver');
          spawnBurst(px, 1.3, pz, 0xfde047);
          showToast('Kauany e Kauan trocaram um presente do coração!', '🎁');
        } else if (action === 'talk') {
          const lines = [
            'Kauany: “Adoro como você me entende, Kauan.”',
            'Kauan: “Você ilumina qualquer cenário, Kauany.”',
            'Kauany & Kauan: “Nosso universo é o melhor lugar.”'
          ];
          const chosenLine = lines[Math.floor(Math.random() * lines.length)];
          gameState.coupleStatusText = `💬 ${chosenLine}`;
          addLove(1);
          addScore(20);
          showToast(chosenLine, '💬');
        } else if (action === 'photo') {
          const flash = document.getElementById('photo-flash');
          flash.classList.remove('hidden', 'photo-flash');
          void flash.offsetWidth;
          flash.classList.add('photo-flash');
          const sObj = SCENES.find(s => s.id === gameState.sceneId) || SCENES[0];
          const label = `${sObj.icon} ${sObj.name} (${gameState.coupleAction})`;
          gameState.photos.push(label);
          gameState.coupleStatusText = `📸 Foto tirada em ${sObj.name}!`;
          addScore(40);
          unlockAchievement('photo_memory');
          showToast(`Foto guardada no álbum: ${sObj.name}!`, '📸');
        } else if (action === 'dance') {
          gameState.coupleStatusText = '💃🕺 Dançando juntos com suavidade';
          addLove(2);
          addScore(40);
          spawnBurst(px, 1.3, pz, 0xc084fc);
          showToast('Uma dança romântica cheia de harmonia!', '💃');
        } else if (action === 'stargaze') {
          gameState.coupleStatusText = '✨ Sentados observando o céu juntos';
          addLove(2);
          addScore(35);
          spawnBurst(px, 1.5, pz, 0x93c5fd);
          showToast('Observando o céu lado a lado em paz.', '✨');
        } else if (action === 'mission') {
          const sObj = SCENES.find(s => s.id === gameState.sceneId) || SCENES[0];
          if (!gameState.completedQuests.includes(sObj.id)) {
            gameState.completedQuests.push(sObj.id);
            addLove(2);
            addScore(80);
            AudioEngine.playSpecial();
            spawnBurst(px, 1.5, pz, 0xfde047);
            showToast(`Missão romântica em ${sObj.name} concluída! (+80 pts)`, '🌟');
          } else {
            addScore(25);
            showToast(`Você já completou a missão de ${sObj.name}! (+25 pts)`, '🌟');
          }
          gameState.coupleStatusText = `🌟 Momento especial concluído em ${sObj.name}`;
        }

        persistState();
        updateHUD();
      }

      document.querySelectorAll('.act-btn').forEach(btn => {
        btn.addEventListener('click', () => {
          triggerCoupleInteraction(btn.dataset.act);
        });
      });

      // =========================================================
      // HISTÓRIA, ESCOLHAS, CENÁRIOS, PERSONALIZAÇÃO & ÁLBUM
      // =========================================================
      function switchScreen(targetId) {
        ['screen-menu', 'screen-intro', 'game-hud'].forEach(id => {
          const el = document.getElementById(id);
          if (id === targetId) {
            el.classList.remove('screen-hidden');
            el.classList.add('screen-visible');
          } else {
            el.classList.remove('screen-visible');
            el.classList.add('screen-hidden');
          }
        });
      }

      function enterGame(goToStory = false) {
        gameState.hasStarted = true;
        if (!gameState.visitedScenes.includes(gameState.sceneId)) {
          gameState.visitedScenes.push(gameState.sceneId);
        }
        if (gameState.visitedScenes.length >= SCENES.length) {
          unlockAchievement('world_traveler');
        }
        buildEnvironment(gameState.sceneId);
        rebuildCharacters();
        updateHUD();
        persistState();
        switchScreen('game-hud');
        AudioEngine.startMusicLoop();
        if (goToStory) {
          openStoryModal();
        }
      }

      function updateHUD() {
        const chap = CHAPTERS.find(c => c.id === gameState.chapterId) || CHAPTERS[0];
        const sObj = SCENES.find(s => s.id === gameState.sceneId) || SCENES[0];
        document.getElementById('hud-chapter').textContent = `Cap. ${chap.id} • ${sObj.name}`;
        document.getElementById('hud-scene-name').textContent = `Cenário: ${sObj.name}`;
        document.getElementById('hud-love').textContent = String(gameState.love);
        document.getElementById('hud-score').textContent = `${gameState.score} pts`;
        document.getElementById('hud-collectibles').textContent = `${gameState.collectibles.length}/${SCENES.length}`;
        document.getElementById('hud-couple-status').textContent = gameState.coupleStatusText;

        const foundHere = gameState.collectibles.includes(sObj.id);
        document.getElementById('hud-quest-text').textContent = foundHere
          ? `Surpresa "${sObj.surprise}" coletada! Explore, interaja ou avance na história.`
          : `Missão: Interaja com o casal e toque na surpresa brilhante (${sObj.surprise}) neste cenário.`;

        document.getElementById('music-status-lbl').textContent = gameState.audio.musicOn ? 'Ligada' : 'Desligada';
        document.getElementById('sfx-status-lbl').textContent = gameState.audio.sfxOn ? 'Ligados' : 'Desligados';
      }

      function refreshMenuButtons() {
        const contBtn = document.getElementById('btn-continue-save');
        const rstBtn = document.getElementById('btn-menu-restart');
        if (gameState.hasStarted) {
          const sObj = SCENES.find(s => s.id === gameState.sceneId) || SCENES[0];
          document.getElementById('continue-label').textContent = `Continuar (${sObj.name} • ${gameState.score} pts)`;
          contBtn.classList.remove('hidden');
          rstBtn.classList.remove('hidden');
        } else {
          contBtn.classList.add('hidden');
          rstBtn.classList.add('hidden');
        }
      }

      // Story Modal
      function openStoryModal() {
        AudioEngine.playClick();
        const modal = document.getElementById('modal-story');
        const choicesEl = document.getElementById('story-choices');
        const specialEl = document.getElementById('story-special-scene');
        const endActionsEl = document.getElementById('story-ending-actions');
        choicesEl.innerHTML = '';
        endActionsEl.classList.add('hidden');

        if (gameState.endingId && ENDINGS[gameState.endingId]) {
          const endObj = ENDINGS[gameState.endingId];
          document.getElementById('story-badge').textContent = '✦ Final da História';
          document.getElementById('story-title').textContent = endObj.title;
          document.getElementById('story-text').textContent = endObj.text;
          specialEl.classList.remove('hidden');
          specialEl.textContent = `Pontuação final: ${gameState.score} pts • Sintonia: 💗 ${gameState.love} • Itens: ${gameState.collectibles.length}/${SCENES.length}`;
          endActionsEl.classList.remove('hidden');
          modal.classList.remove('hidden');
          return;
        }

        const chap = CHAPTERS.find(c => c.id === gameState.chapterId) || CHAPTERS[0];
        document.getElementById('story-badge').textContent = `Capítulo ${chap.id} de ${CHAPTERS.length}`;
        document.getElementById('story-title').textContent = chap.title;
        document.getElementById('story-text').textContent = chap.text;
        specialEl.classList.remove('hidden');
        specialEl.textContent = chap.special;

        chap.choices.forEach(ch => {
          const btn = document.createElement('button');
          btn.className = 'btn-soft w-full text-left p-3.5 rounded-2xl text-xs sm:text-sm font-medium text-pink-100 flex flex-col gap-1 cursor-pointer';
          btn.innerHTML = `
            <span class="font-bold text-white">✦ ${ch.label}</span>
            <span class="text-[11px] text-purple-200/75">Sintonia +${ch.loveDelta} • Pontos +${ch.scoreDelta}</span>
          `;
          btn.addEventListener('click', () => {
            AudioEngine.playSpecial();
            addLove(ch.loveDelta);
            addScore(ch.scoreDelta);
            if (!gameState.pathTags.includes(ch.pathTag)) {
              gameState.pathTags.push(ch.pathTag);
            }

            if (ch.nextChapter && ENDINGS[ch.nextChapter]) {
              gameState.endingId = ch.nextChapter;
              unlockAchievement('ending_reached');
              persistState();
              updateHUD();
              openStoryModal();
            } else {
              gameState.chapterId = ch.nextChapter || Math.min(CHAPTERS.length, chap.id + 1);
              const nextChapObj = CHAPTERS.find(c => c.id === gameState.chapterId);
              if (nextChapObj && nextChapObj.sceneId) {
                gameState.sceneId = nextChapObj.sceneId;
                if (!gameState.visitedScenes.includes(gameState.sceneId)) {
                  gameState.visitedScenes.push(gameState.sceneId);
                }
                if (gameState.visitedScenes.length >= SCENES.length) {
                  unlockAchievement('world_traveler');
                }
                buildEnvironment(gameState.sceneId);
              }
              persistState();
              updateHUD();
              modal.classList.add('hidden');
              if (ch.reply) showToast(ch.reply, '💗');
            }
          });
          choicesEl.appendChild(btn);
        });

        modal.classList.remove('hidden');
      }

      // Customization Modal
      let activeCustomRole = 'kauany';
      function renderCustomizationModal() {
        const kBtn = document.getElementById('tab-char-kauany');
        const knBtn = document.getElementById('tab-char-kauan');
        if (activeCustomRole === 'kauany') {
          kBtn.className = 'btn-romance py-2.5 rounded-2xl text-sm font-bold text-white cursor-pointer';
          knBtn.className = 'btn-soft py-2.5 rounded-2xl text-sm font-bold text-sky-100 cursor-pointer';
        } else {
          knBtn.className = 'btn-romance py-2.5 rounded-2xl text-sm font-bold text-white cursor-pointer';
          kBtn.className = 'btn-soft py-2.5 rounded-2xl text-sm font-bold text-pink-100 cursor-pointer';
        }

        const cfg = activeCustomRole === 'kauany' ? gameState.kauany : gameState.kauan;
        const outfitsList = activeCustomRole === 'kauany' ? KAUANY_OUTFITS : KAUAN_OUTFITS;
        const container = document.getElementById('custom-controls');

        const makeGroup = (label, options, currentVal, onSelect) => {
          const wrapDiv = document.createElement('div');
          const lbl = document.createElement('div');
          lbl.className = 'font-bold text-pink-200 mb-1.5';
          lbl.textContent = label;
          wrapDiv.appendChild(lbl);

          const rowDiv = document.createElement('div');
          rowDiv.className = 'flex flex-wrap gap-1.5';

          options.forEach(opt => {
            const val = typeof opt === 'string' ? opt : opt.id;
            const text = typeof opt === 'string' ? opt : opt.name;
            const active = val === currentVal;
            const b = document.createElement('button');
            b.type = 'button';
            b.className = active
              ? 'btn-romance px-3 py-1.5 rounded-xl text-xs font-bold text-white cursor-pointer'
              : 'btn-soft px-3 py-1.5 rounded-xl text-xs font-medium text-purple-100 cursor-pointer';
            b.textContent = text;
            b.addEventListener('click', () => {
              AudioEngine.playClick();
              onSelect(val);
              rebuildCharacters();
              persistState();
              renderCustomizationModal();
            });
            rowDiv.appendChild(b);
          });

          wrapDiv.appendChild(rowDiv);
          return wrapDiv;
        };

        container.innerHTML = '';
        container.appendChild(makeGroup('Roupa', outfitsList, cfg.outfit, v => { cfg.outfit = v; }));
        container.appendChild(makeGroup('Cor da Roupa', OUTFIT_COLORS, cfg.colorId, v => { cfg.colorId = v; }));
        container.appendChild(makeGroup('Penteado', HAIRSTYLES, cfg.hair, v => { cfg.hair = v; }));
        container.appendChild(makeGroup('Acessório', ACCESSORIES, cfg.accessory, v => { cfg.accessory = v; }));
        container.appendChild(makeGroup('Sapatos', SHOES, cfg.shoes, v => { cfg.shoes = v; }));
        container.appendChild(makeGroup('Aparência', APPEARANCES, cfg.appearance, v => { cfg.appearance = v; }));
      }

      // Scenes Modal
      function renderScenesModal() {
        const grid = document.getElementById('scenes-grid');
        grid.innerHTML = '';
        SCENES.forEach(s => {
          const isCurrent = s.id === gameState.sceneId;
          const isVisited = gameState.visitedScenes.includes(s.id);
          const card = document.createElement('button');
          card.type = 'button';
          card.className = isCurrent
            ? 'btn-romance p-3.5 rounded-2xl text-left flex items-start gap-3 cursor-pointer'
            : 'btn-soft p-3.5 rounded-2xl text-left flex items-start gap-3 cursor-pointer';
          card.innerHTML = `
            <span class="text-2xl">${s.icon}</span>
            <div class="min-w-0">
              <div class="font-bold text-sm text-white truncate">${s.name}</div>
              <div class="text-[11px] text-purple-100/80">${isCurrent ? 'Cenário atual' : (isVisited ? 'Visitado' : 'Novo cenário')}</div>
            </div>
          `;
          card.addEventListener('click', () => {
            AudioEngine.playSpecial();
            gameState.sceneId = s.id;
            if (!gameState.visitedScenes.includes(s.id)) {
              gameState.visitedScenes.push(s.id);
              addScore(50);
            }
            if (gameState.visitedScenes.length >= SCENES.length) {
              unlockAchievement('world_traveler');
            }
            buildEnvironment(s.id);
            persistState();
            updateHUD();
            document.getElementById('modal-scenes').classList.add('hidden');
            showToast(`Bem-vindos a ${s.name}!`, s.icon);
          });
          grid.appendChild(card);
        });
      }

      // Album / Achievements Modal
      function renderAlbumModal() {
        const colBox = document.getElementById('collectibles-list');
        colBox.innerHTML = '';
        SCENES.forEach(s => {
          const found = gameState.collectibles.includes(s.id);
          const item = document.createElement('div');
          item.className = found
            ? 'rounded-2xl p-2.5 bg-pink-500/15 border border-pink-300/35 text-pink-100'
            : 'rounded-2xl p-2.5 bg-white/5 border border-white/10 text-purple-200/50';
          item.innerHTML = `
            <div class="font-bold truncate">${found ? '🎁 ' + s.surprise : '🔒 ' + s.name}</div>
            <div class="text-[10px] mt-0.5 leading-snug">${found ? s.surpriseDesc : 'Explore este cenário para descobrir.'}</div>
          `;
          colBox.appendChild(item);
        });

        const achBox = document.getElementById('achievements-list');
        achBox.innerHTML = '';
        ACHIEVEMENTS.forEach(a => {
          const unlocked = gameState.achievements.includes(a.id);
          const item = document.createElement('div');
          item.className = unlocked
            ? 'rounded-2xl p-2.5 bg-indigo-500/20 border border-sky-300/35 text-white'
            : 'rounded-2xl p-2.5 bg-white/5 border border-white/10 text-purple-200/50';
          item.innerHTML = `
            <div class="font-bold">${unlocked ? '🏅 ' : '○ '}${a.title}</div>
            <div class="text-[11px] opacity-85 mt-0.5">${a.desc}</div>
          `;
          achBox.appendChild(item);
        });

        document.getElementById('photo-count').textContent = String(gameState.photos.length);
        const photosBox = document.getElementById('photos-list');
        photosBox.innerHTML = '';
        if (gameState.photos.length === 0) {
          photosBox.innerHTML = '<span class="text-purple-200/60">Nenhuma foto tirada ainda. Use “📸 Tirar Foto” durante o jogo!</span>';
        } else {
          gameState.photos.forEach((p, idx) => {
            const tag = document.createElement('span');
            tag.className = 'px-3 py-1.5 rounded-xl bg-pink-500/15 border border-pink-300/30 text-pink-100 font-medium';
            tag.textContent = `#${idx + 1} ${p}`;
            photosBox.appendChild(tag);
          });
        }
      }

      // =========================================================
      // WIRED BUTTONS & EVENTS
      // =========================================================
      document.getElementById('btn-start-new').addEventListener('click', () => {
        AudioEngine.playClick();
        switchScreen('screen-intro');
      });

      document.getElementById('btn-continue-save').addEventListener('click', () => {
        AudioEngine.playClick();
        enterGame(false);
      });

      document.getElementById('btn-menu-restart').addEventListener('click', () => {
        AudioEngine.playClick();
        const prevAudio = { ...gameState.audio };
        gameState = defaultState();
        gameState.audio = prevAudio;
        persistState();
        switchScreen('screen-intro');
      });

      document.getElementById('btn-intro-back').addEventListener('click', () => {
        AudioEngine.playClick();
        switchScreen('screen-menu');
      });

      document.getElementById('btn-intro-customize').addEventListener('click', () => {
        AudioEngine.playClick();
        renderCustomizationModal();
        document.getElementById('modal-custom').classList.remove('hidden');
      });

      document.getElementById('btn-intro-begin').addEventListener('click', () => {
        AudioEngine.playSpecial();
        enterGame(true);
      });

      document.getElementById('btn-menu-custom').addEventListener('click', () => {
        AudioEngine.playClick();
        renderCustomizationModal();
        document.getElementById('modal-custom').classList.remove('hidden');
      });

      document.getElementById('btn-menu-chapters').addEventListener('click', () => {
        AudioEngine.playClick();
        if (!gameState.hasStarted) {
          gameState.hasStarted = true;
          buildEnvironment(gameState.sceneId);
          rebuildCharacters();
          updateHUD();
          persistState();
          switchScreen('game-hud');
          AudioEngine.startMusicLoop();
        }
        openStoryModal();
      });

      document.getElementById('btn-menu-album').addEventListener('click', () => {
        AudioEngine.playClick();
        renderAlbumModal();
        document.getElementById('modal-album').classList.remove('hidden');
      });

      document.getElementById('btn-menu-audio').addEventListener('click', () => {
        AudioEngine.playClick();
        updateHUD();
        document.getElementById('modal-audio').classList.remove('hidden');
      });

      // HUD buttons
      document.getElementById('hud-btn-story').addEventListener('click', openStoryModal);
      document.getElementById('hud-btn-custom').addEventListener('click', () => {
        AudioEngine.playClick();
        renderCustomizationModal();
        document.getElementById('modal-custom').classList.remove('hidden');
      });
      document.getElementById('hud-btn-scenes').addEventListener('click', () => {
        AudioEngine.playClick();
        renderScenesModal();
        document.getElementById('modal-scenes').classList.remove('hidden');
      });
      document.getElementById('hud-btn-album').addEventListener('click', () => {
        AudioEngine.playClick();
        renderAlbumModal();
        document.getElementById('modal-album').classList.remove('hidden');
      });
      document.getElementById('hud-btn-sound').addEventListener('click', () => {
        AudioEngine.playClick();
        updateHUD();
        document.getElementById('modal-audio').classList.remove('hidden');
      });
      document.getElementById('hud-btn-menu').addEventListener('click', () => {
        AudioEngine.playClick();
        refreshMenuButtons();
        switchScreen('screen-menu');
      });

      // Modal close & toggles
      document.getElementById('close-story').addEventListener('click', () => {
        AudioEngine.playClick();
        document.getElementById('modal-story').classList.add('hidden');
      });
      document.getElementById('close-custom').addEventListener('click', () => {
        AudioEngine.playClick();
        persistState();
        document.getElementById('modal-custom').classList.add('hidden');
      });
      document.getElementById('close-scenes').addEventListener('click', () => {
        AudioEngine.playClick();
        document.getElementById('modal-scenes').classList.add('hidden');
      });
      document.getElementById('close-album').addEventListener('click', () => {
        AudioEngine.playClick();
        document.getElementById('modal-album').classList.add('hidden');
      });
      document.getElementById('close-audio').addEventListener('click', () => {
        AudioEngine.playClick();
        document.getElementById('modal-audio').classList.add('hidden');
      });

      document.getElementById('tab-char-kauany').addEventListener('click', () => {
        AudioEngine.playClick();
        activeCustomRole = 'kauany';
        renderCustomizationModal();
      });
      document.getElementById('tab-char-kauan').addEventListener('click', () => {
        AudioEngine.playClick();
        activeCustomRole = 'kauan';
        renderCustomizationModal();
      });

      document.getElementById('toggle-music-btn').addEventListener('click', () => {
        gameState.audio.musicOn = !gameState.audio.musicOn;
        if (gameState.audio.musicOn) AudioEngine.startMusicLoop();
        AudioEngine.playClick();
        persistState();
        updateHUD();
      });

      document.getElementById('toggle-sfx-btn').addEventListener('click', () => {
        gameState.audio.sfxOn = !gameState.audio.sfxOn;
        persistState();
        updateHUD();
        if (gameState.audio.sfxOn) AudioEngine.playInteraction();
      });

      document.getElementById('btn-ending-restart').addEventListener('click', () => {
        AudioEngine.playSpecial();
        const prevAudio = { ...gameState.audio };
        const prevCustomK = { ...gameState.kauany };
        const prevCustomKn = { ...gameState.kauan };
        gameState = defaultState();
        gameState.audio = prevAudio;
        gameState.kauany = prevCustomK;
        gameState.kauan = prevCustomKn;
        document.getElementById('modal-story').classList.add('hidden');
        persistState();
        enterGame(true);
      });

      document.getElementById('btn-ending-free').addEventListener('click', () => {
        AudioEngine.playClick();
        gameState.endingId = null;
        persistState();
        document.getElementById('modal-story').classList.add('hidden');
        renderScenesModal();
        document.getElementById('modal-scenes').classList.remove('hidden');
      });

      // Populate subtle hearts & stars in UI background
      (function seedAmbientDecor() {
        const box = document.getElementById('ambient-decor');
        const glyphs = ['💗', '✦', '🌸', '✨', '💜'];
        for (let i = 0; i < 16; i++) {
          const span = document.createElement('span');
          span.className = 'sparkle-item text-sm sm:text-base';
          span.textContent = glyphs[i % glyphs.length];
          span.style.left = `${(i * 19 + 7) % 96}%`;
          span.style.top = `${(i * 23 + 11) % 90}%`;
          span.style.animationDelay = `${(i * 0.65) % 6}s`;
          box.appendChild(span);
        }
      })();

      // =========================================================
      // ANIMATION LOOP
      // =========================================================
      window.addEventListener('resize', () => {
        camera.aspect = window.innerWidth / window.innerHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(window.innerWidth, window.innerHeight);
      });

      buildEnvironment(gameState.sceneId);
      rebuildCharacters();
      refreshMenuButtons();
      updateHUD();

      let prevTime = performance.now();
      function animate(now) {
        requestAnimationFrame(animate);
        const dt = Math.min(0.05, (now - prevTime) / 1000);
        prevTime = now;
        const t = now * 0.001;

        if (actionTimer > 0) {
          actionTimer = Math.max(0, actionTimer - dt);
          if (actionTimer === 0 && gameState.coupleAction !== 'walk') {
            gameState.coupleAction = 'walk';
            gameState.coupleStatusText = '💞 Kauany & Kauan caminham juntos';
          }
        }

        // Keyboard movement
        let mx = padDir.x;
        let mz = padDir.z;
        if (keysDown.has('w') || keysDown.has('arrowup')) mz -= 1;
        if (keysDown.has('s') || keysDown.has('arrowdown')) mz += 1;
        if (keysDown.has('a') || keysDown.has('arrowleft')) mx -= 1;
        if (keysDown.has('d') || keysDown.has('arrowright')) mx += 1;

        const isMoving = Math.abs(mx) > 0.01 || Math.abs(mz) > 0.01;
        if (isMoving && gameState.hasStarted) {
          const len = Math.hypot(mx, mz) || 1;
          const speed = 3.4 * dt;
          gameState.playerPos.x = Math.max(-7.5, Math.min(7.5, gameState.playerPos.x + (mx / len) * speed));
          gameState.playerPos.z = Math.max(-7.5, Math.min(7.5, gameState.playerPos.z + (mz / len) * speed));
        }

        // Couple positioning & smooth animations
        const cx = gameState.playerPos.x;
        const cz = gameState.playerPos.z;
        const act = gameState.coupleAction;

        let sep = act === 'hug' ? 0.34 : (act === 'hold_hands' ? 0.52 : 0.88);
        let bounce = 0;
        let spin = 0;
        let sitOffsetY = 0;

        if (act === 'dance') {
          sep = 0.68;
          bounce = Math.abs(Math.sin(t * 6.5)) * 0.14;
          spin = Math.sin(t * 2.5) * 0.55;
        } else if (act === 'stargaze') {
          sep = 0.72;
          sitOffsetY = -0.22;
        } else if (act === 'hug') {
          bounce = Math.abs(Math.sin(t * 3.5)) * 0.06;
        }

        const walkPhase = isMoving ? t * 9.0 : t * 2.2;
        const swing = isMoving ? Math.sin(walkPhase) * 0.45 : Math.sin(walkPhase) * 0.06;

        // Kauany (left) & Kauan (right)
        kauanyMesh.position.set(cx - sep, sitOffsetY + bounce, cz);
        kauanMesh.position.set(cx + sep, sitOffsetY + bounce, cz);

        const baseYaw = isMoving ? Math.atan2(mx, mz) : 0;
        kauanyMesh.rotation.y = baseYaw + spin + (act === 'hug' ? 0.25 : 0);
        kauanMesh.rotation.y = baseYaw + spin - (act === 'hug' ? 0.25 : 0);

        [kauanyMesh, kauanMesh].forEach((m, idx) => {
          const d = m.userData;
          const dirSign = idx === 0 ? 1 : -1;
          d.leftLeg.rotation.x = swing * dirSign;
          d.rightLeg.rotation.x = -swing * dirSign;
          d.leftArmPivot.rotation.x = -swing * 0.6 * dirSign + (act === 'hold_hands' ? -0.35 : 0);
          d.rightArmPivot.rotation.x = swing * 0.6 * dirSign + (act === 'hold_hands' ? -0.35 : 0);
          d.headGroup.rotation.z = Math.sin(t * 2.4 + idx) * 0.04;
        });

        // Animate collectible surprise
        if (surpriseMesh) {
          surpriseMesh.rotation.y += dt * 1.6;
          surpriseMesh.position.y = 0.85 + Math.sin(t * 3.2) * 0.14;
        }

        // Animate ambient particles
        for (let i = 0; i < particlesData.length; i++) {
          const p = particlesData[i];
          p.mesh.position.y = p.baseY + Math.sin(t * p.speed + p.phase) * 0.45;
          p.mesh.rotation.y += dt * 0.9;
        }

        // Animate burst particles
        for (let i = bursts.length - 1; i >= 0; i--) {
          const b = bursts[i];
          b.life -= dt;
          if (b.life <= 0) {
            burstGroup.remove(b.mesh);
            bursts.splice(i, 1);
          } else {
            b.vy -= 4.2 * dt;
            b.mesh.position.x += b.vx * dt;
            b.mesh.position.y += b.vy * dt;
            b.mesh.position.z += b.vz * dt;
            b.mesh.scale.setScalar(Math.max(0.05, b.life));
          }
        }

        // Smooth camera tracking
        const horizDist = Math.cos(camState.pitch) * camState.distance;
        const vertY = Math.max(2.0, Math.sin(camState.pitch) * camState.distance);
        const targetCamX = cx + Math.sin(camState.yaw) * horizDist;
        const targetCamZ = cz + Math.cos(camState.yaw) * horizDist;

        camera.position.lerp(new THREE.Vector3(targetCamX, vertY, targetCamZ), 0.12);
        camera.lookAt(cx, 1.05, cz);

        renderer.render(scene, camera);
      }

      requestAnimationFrame(animate);
    })();
  </script>
</body>
</html>
