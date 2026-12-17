import math
import os
import random
import time
from dataclasses import dataclass, field

import numpy as np
from PIL import Image
import pygame
import streamlit as st
import streamlit.components.v1 as components

# Necessário para rodar pygame-ce em servidores headless (Hitbub / Hugging Face / Linux sem display)
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

st.set_page_config(page_title="Fly Cat Deluxe — 4 Fases", page_icon="🐱", layout="centered")

WIDTH, HEIGHT = 480, 600
FPS = 30

SKINS = [
    {
        "id": "laranja",
        "nome": "Gato Laranja",
        "corpo": (245, 145, 45),
        "sombra": (198, 98, 22),
        "barriga": (255, 224, 178),
        "orelha": (255, 175, 95),
    },
    {
        "id": "calico",
        "nome": "Gata Preta e Laranja",
        "corpo": (248, 248, 250),
        "sombra": (32, 32, 38),
        "barriga": (255, 248, 240),
        "orelha": (240, 130, 38),
    },
    {
        "id": "branco",
        "nome": "Gatinho Branco",
        "corpo": (250, 252, 255),
        "sombra": (200, 210, 222),
        "barriga": (255, 255, 255),
        "orelha": (255, 182, 198),
    },
]

ACESSORIOS = [
    "nenhum",
    "laco_vermelho",
    "laco_poa",
    "roupinha_mario",
    "roupinha_listrada",
    "bone_vermelho",
    "bone_azul",
    "rostinho_fofo",
]

FASES = [
    {"numero": 1, "nome": "Universo", "pts_min": 0, "bg": (14, 18, 44), "accent": (110, 190, 255)},
    {"numero": 2, "nome": "Japão", "pts_min": 8, "bg": (248, 212, 220), "accent": (220, 48, 82)},
    {"numero": 3, "nome": "Fazenda", "pts_min": 16, "bg": (98, 188, 245), "accent": (255, 215, 64)},
    {"numero": 4, "nome": "Rick and Morty", "pts_min": 25, "bg": (20, 56, 48), "accent": (125, 255, 78)},
]

PALETA_BLOCOS = [
    (255, 82, 82),
    (52, 172, 255),
    (255, 206, 56),
    (175, 92, 255),
    (62, 224, 138),
    (255, 134, 48),
]


@dataclass
class Obstaculo:
    x: float
    y: float
    size: int
    cor: tuple[int, int, int]
    vy: float = 0.0
    passou: bool = False


@dataclass
class Particula:
    x: float
    y: float
    vx: float
    vy: float
    vida: float
    cor: tuple[int, int, int]


@dataclass
class JogoState:
    status: str = "aguardando"  # aguardando | jogando | game_over
    cat_x: float = 170.0
    cat_y: float = HEIGHT * 0.45
    target_x: float = 170.0
    target_y: float = HEIGHT * 0.45
    dog_x: float = 48.0
    dog_y: float = HEIGHT * 0.45
    skin_idx: int = 0
    acessorio_idx: int = 0
    score: int = 0
    base_speed: float = 2.8  # Velocidade pequena no início
    obstaculos: list[Obstaculo] = field(default_factory=list)
    particulas: list[Particula] = field(default_factory=list)
    spawn_timer: float = 0.0
    wing_phase: float = 0.0
    last_tick: float = field(default_factory=time.time)
    motivo_morte: str = ""
    musica_ativa: bool = True


def obter_jogo() -> JogoState:
    if "jogo" not in st.session_state:
        st.session_state.jogo = JogoState()
    return st.session_state.jogo


def reiniciar_jogo() -> None:
    atual = obter_jogo()
    st.session_state.jogo = JogoState(
        status="jogando",
        cat_x=175.0,
        cat_y=HEIGHT * 0.45,
        target_x=175.0,
        target_y=HEIGHT * 0.45,
        dog_x=48.0,
        dog_y=HEIGHT * 0.45,
        skin_idx=atual.skin_idx,
        acessorio_idx=atual.acessorio_idx,
        musica_ativa=atual.musica_ativa,
        score=0,
        base_speed=2.8,
    )


def fase_atual(score: int) -> dict:
    atual = FASES[0]
    for f in FASES:
        if score >= f["pts_min"]:
            atual = f
    return atual


def tocar_musica_chiptune(ativa: bool) -> None:
    if not ativa:
        return
    # Música divertida em estilo arcade/Super Mario via Web Audio API (sem arquivo externo)
    components.html(
        """
        <script>
        (function() {
            const ctxKey = '__flyCatAudioCtx';
            if (window.parent[ctxKey]) return;
            const AudioCtx = window.parent.AudioContext || window.parent.webkitAudioContext;
            if (!AudioCtx) return;
            const ctx = new AudioCtx();
            window.parent[ctxKey] = ctx;

            const melody = [
                659, 659, 0, 659, 0, 523, 659, 0, 784, 0, 0, 0, 392, 0, 0, 0,
                523, 0, 0, 392, 0, 0, 330, 0, 0, 440, 0, 494, 0, 466, 440, 0
            ];
            let step = 0;

            setInterval(() => {
                if (ctx.state === 'suspended') {
                    ctx.resume().catch(() => {});
                }
                const freq = melody[step % melody.length];
                step++;
                if (freq <= 0) return;

                const osc = ctx.createOscillator();
                const gain = ctx.createGain();
                osc.type = 'square';
                osc.frequency.setValueAtTime(freq, ctx.currentTime);
                gain.gain.setValueAtTime(0.03, ctx.currentTime);
                gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.14);
                osc.connect(gain);
                gain.connect(ctx.destination);
                osc.start();
                osc.stop(ctx.currentTime + 0.15);
            }, 165);
        })();
        </script>
        """,
        height=0,
    )


def criar_obstaculo(fase_num: int, velocidade: float) -> Obstaculo:
    size = random.randint(40, 56)
    y = random.randint(58, HEIGHT - 82 - size)
    cor = random.choice(PALETA_BLOCOS)
    vy = 0.0
    if fase_num == 1:
        vy = random.uniform(-0.5, 0.5)
    elif fase_num == 2:
        vy = random.uniform(-0.8, 0.8)
    elif fase_num == 3:
        vy = random.uniform(-0.4, 0.4)
    elif fase_num == 4:
        vy = random.uniform(-1.3, 1.3)

    return Obstaculo(
        x=WIDTH + 24,
        y=float(y),
        size=size,
        cor=cor,
        vy=vy * (1.0 + (velocidade - 2.8) * 0.12),
    )


def emitir_particulas(jogo: JogoState, x: float, y: float, cor: tuple[int, int, int], qtd: int = 6) -> None:
    for _ in range(qtd):
        jogo.particulas.append(
            Particula(
                x=x,
                y=y,
                vx=random.uniform(-60, 60),
                vy=random.uniform(-60, 60),
                vida=random.uniform(0.25, 0.55),
                cor=cor,
            )
        )


def passo_simulacao(jogo: JogoState, dt: float) -> None:
    dt = min(dt, 0.05)
    jogo.wing_phase += dt * (18.0 if jogo.status == "jogando" else 6.0)

    # Atualiza partículas
    vivas: list[Particula] = []
    for p in jogo.particulas:
        p.x += p.vx * dt
        p.y += p.vy * dt
        p.vida -= dt
        if p.vida > 0:
            vivas.append(p)
    jogo.particulas = vivas

    if jogo.status != "jogando":
        return

    fase = fase_atual(jogo.score)
    velocidade_atual = jogo.base_speed + jogo.score * 0.16

    # Movimento suave em direção ao alvo (definido pelas setas na tela ou toque)
    jogo.cat_y += (jogo.target_y - jogo.cat_y) * 9.5 * dt
    jogo.cat_x += (jogo.target_x - jogo.cat_x) * 8.0 * dt
    jogo.cat_y = max(46.0, min(HEIGHT - 44.0, jogo.cat_y))
    jogo.cat_x = max(120.0, min(WIDTH - 55.0, jogo.cat_x))

    # Pitbull branco com marrom persegue o gatinho
    jogo.dog_y += (jogo.cat_y - jogo.dog_y) * 3.0 * dt
    jogo.dog_y = max(50.0, min(HEIGHT - 48.0, jogo.dog_y))
    jogo.dog_x = 48.0 + math.sin(time.time() * 4.5) * 12.0

    # Spawn de obstáculos
    jogo.spawn_timer -= dt
    intervalo = max(0.85, 1.75 - jogo.score * 0.025)
    if jogo.spawn_timer <= 0:
        jogo.obstaculos.append(criar_obstaculo(fase["numero"], velocidade_atual))
        jogo.spawn_timer = intervalo

    cat_rect = pygame.Rect(int(jogo.cat_x - 16), int(jogo.cat_y - 14), 32, 28)
    dog_rect = pygame.Rect(int(jogo.dog_x - 24), int(jogo.dog_y - 16), 48, 32)

    if cat_rect.colliderect(dog_rect):
        jogo.status = "game_over"
        jogo.motivo_morte = "O pitbull alcançou o gatinho!"
        emitir_particulas(jogo, jogo.cat_x, jogo.cat_y, (255, 80, 80), 16)
        return

    restantes: list[Obstaculo] = []
    for obs in jogo.obstaculos:
        obs.x -= velocidade_atual * 60.0 * dt
        obs.y += obs.vy * 42.0 * dt
        if obs.y < 42 or obs.y + obs.size > HEIGHT - 32:
            obs.vy *= -1
            obs.y = max(42.0, min(HEIGHT - 32.0 - obs.size, obs.y))

        obs_rect = pygame.Rect(int(obs.x), int(obs.y), obs.size, obs.size)
        if cat_rect.colliderect(obs_rect):
            jogo.status = "game_over"
            jogo.motivo_morte = "Colidiu com um obstáculo colorido!"
            emitir_particulas(jogo, jogo.cat_x, jogo.cat_y, obs.cor, 16)
            return

        if not obs.passou and (obs.x + obs.size) < jogo.cat_x:
            obs.passou = True
            jogo.score += 1
            emitir_particulas(jogo, jogo.cat_x + 12, jogo.cat_y, (255, 230, 80), 8)

        if obs.x + obs.size > -50:
            restantes.append(obs)

    jogo.obstaculos = restantes


def desenhar_cenario(surf: pygame.Surface, fase: dict, t: float) -> None:
    surf.fill(fase["bg"])
    num = fase["numero"]

    if num == 1:  # Universo
        rng = random.Random(7)
        for _ in range(55):
            sx = rng.randint(0, WIDTH - 1)
            sy = rng.randint(36, HEIGHT - 1)
            brilho = 140 + int(115 * math.sin(t * 2.8 + sx))
            pygame.draw.circle(surf, (brilho, brilho, 255), (sx, sy), rng.choice([1, 2]))
        pygame.draw.circle(surf, (92, 62, 165), (380, 130), 42)
        pygame.draw.ellipse(surf, (175, 130, 235), (322, 120, 116, 20), 3)

    elif num == 2:  # Japão
        pygame.draw.circle(surf, (238, 62, 92), (370, 135), 48)
        for i in range(5):
            px = int((i * 125 - t * 26) % (WIDTH + 130)) - 65
            pygame.draw.rect(surf, (42, 26, 48), (px, HEIGHT - 115, 78, 115))
            pygame.draw.rect(surf, (205, 48, 72), (px - 10, HEIGHT - 125, 98, 12))
            pygame.draw.rect(surf, (255, 215, 120), (px + 28, HEIGHT - 85, 20, 26))

    elif num == 3:  # Fazenda estilo Super Mario
        # Nuvens fofas em paralaxe
        for i in range(4):
            nx = int((i * 150 - t * 22) % (WIDTH + 140)) - 70
            ny = 85 + (i % 2) * 38
            pygame.draw.circle(surf, (255, 255, 255), (nx, ny), 20)
            pygame.draw.circle(surf, (255, 255, 255), (nx + 18, ny - 6), 24)
            pygame.draw.circle(surf, (255, 255, 255), (nx + 38, ny), 18)
        # Gramado e celeiro
        pygame.draw.rect(surf, (76, 178, 62), (0, HEIGHT - 85, WIDTH, 85))
        pygame.draw.rect(surf, (58, 145, 46), (0, HEIGHT - 85, WIDTH, 10))
        pygame.draw.rect(surf, (195, 52, 42), (350, HEIGHT - 145, 70, 60))
        pygame.draw.polygon(
            surf, (120, 28, 22), [(342, HEIGHT - 145), (385, HEIGHT - 182), (428, HEIGHT - 145)]
        )

    elif num == 4:  # Rick and Morty
        pygame.draw.circle(surf, (60, 232, 70), (378, 130), 48, 5)
        pygame.draw.circle(surf, (165, 255, 120), (378, 130), 34, 3)
        pygame.draw.circle(surf, (220, 255, 190), (378, 130), 18, 2)
        for i in range(7):
            gx = (i * 80 + int(t * 35)) % WIDTH
            pygame.draw.line(surf, (105, 255, 85), (gx, HEIGHT - 42), (gx + 14, HEIGHT), 3)


def desenhar_obstaculos(surf: pygame.Surface, jogo: JogoState, fase_num: int) -> None:
    for obs in jogo.obstaculos:
        r = pygame.Rect(int(obs.x), int(obs.y), obs.size, obs.size)
        # Relevo estilo bloco Super Mario (sombra + topo brilhante)
        sombra = tuple(max(0, c - 55) for c in obs.cor)
        brilho = tuple(min(255, c + 55) for c in obs.cor)
        pygame.draw.rect(surf, sombra, (r.x + 4, r.y + 4, r.w, r.h), border_radius=8)
        pygame.draw.rect(surf, obs.cor, r, border_radius=8)
        pygame.draw.rect(surf, brilho, (r.x + 3, r.y + 3, r.w - 6, 8), border_radius=4)
        borda = (255, 255, 255) if fase_num != 4 else (130, 255, 75)
        pygame.draw.rect(surf, borda, r, width=2, border_radius=8)

        # Ícone interno estilo bloco
        cx, cy = r.center
        pygame.draw.circle(surf, (255, 255, 255), (r.left + 7, r.top + 7), 2)
        pygame.draw.circle(surf, (255, 255, 255), (r.right - 7, r.top + 7), 2)
        if fase_num == 1:
            pygame.draw.circle(surf, (255, 255, 255), (cx, cy), 5)
        elif fase_num == 2:
            pygame.draw.line(surf, (255, 240, 245), (r.left + 8, cy), (r.right - 8, cy), 3)
        elif fase_num == 3:
            pygame.draw.line(surf, (255, 235, 130), (cx, r.top + 8), (cx, r.bottom - 8), 3)
        elif fase_num == 4:
            pygame.draw.circle(surf, (20, 45, 20), (cx, cy), max(4, obs.size // 4), 2)


def desenhar_pitbull(surf: pygame.Surface, jogo: JogoState) -> None:
    x, y = int(jogo.dog_x), int(jogo.dog_y)
    branco = (246, 246, 250)
    marrom = (142, 82, 42)
    pygame.draw.ellipse(surf, branco, (x - 26, y - 14, 42, 26))
    pygame.draw.ellipse(surf, marrom, (x - 16, y - 12, 18, 13))
    pygame.draw.ellipse(surf, branco, (x + 4, y - 18, 24, 22))
    pygame.draw.polygon(surf, marrom, [(x + 8, y - 15), (x + 3, y - 26), (x + 15, y - 18)])
    pygame.draw.polygon(surf, branco, [(x + 18, y - 15), (x + 24, y - 25), (x + 26, y - 14)])
    pygame.draw.circle(surf, (220, 35, 35), (x + 18, y - 8), 3)
    pygame.draw.circle(surf, (25, 25, 25), (x + 27, y - 6), 3)


def desenhar_gato(surf: pygame.Surface, jogo: JogoState) -> None:
    x, y = int(jogo.cat_x), int(jogo.cat_y)
    skin = SKINS[jogo.skin_idx % len(SKINS)]
    acc = ACESSORIOS[jogo.acessorio_idx % len(ACESSORIOS)]
    corpo = skin["corpo"]
    sombra = skin["sombra"]
    orelha = skin["orelha"]

    # Asinhas batendo
    asa_y = int(math.sin(jogo.wing_phase) * 9)
    pygame.draw.polygon(surf, (255, 255, 255), [(x - 4, y - 2), (x - 22, y - 20 + asa_y), (x - 10, y + 4)])
    pygame.draw.polygon(surf, (255, 255, 255), [(x + 2, y - 2), (x - 14, y - 16 - asa_y), (x - 4, y + 5)])

    # Corpo
    pygame.draw.ellipse(surf, corpo, (x - 17, y - 13, 34, 26))
    if skin["id"] == "calico":
        pygame.draw.ellipse(surf, sombra, (x - 13, y - 11, 14, 12))
        pygame.draw.ellipse(surf, orelha, (x + 1, y - 6, 13, 12))

    # Roupinhas (Tecla B)
    if acc == "roupinha_mario":
        pygame.draw.rect(surf, (225, 42, 42), (x - 13, y - 8, 26, 16), border_radius=5)
        pygame.draw.rect(surf, (38, 98, 225), (x - 11, y - 1, 22, 11), border_radius=3)
        pygame.draw.circle(surf, (255, 225, 65), (x - 5, y + 1), 2)
        pygame.draw.circle(surf, (255, 225, 65), (x + 5, y + 1), 2)
    elif acc == "roupinha_listrada":
        pygame.draw.rect(surf, (52, 132, 245), (x - 13, y - 8, 26, 16), border_radius=5)
        pygame.draw.line(surf, (255, 235, 90), (x - 12, y - 2), (x + 12, y - 2), 2)
        pygame.draw.line(surf, (255, 235, 90), (x - 12, y + 4), (x + 12, y + 4), 2)

    # Cabeça e orelhas
    pygame.draw.circle(surf, corpo, (x + 8, y - 4), 12)
    pygame.draw.polygon(surf, orelha, [(x + 1, y - 12), (x - 1, y - 23), (x + 8, y - 15)])
    pygame.draw.polygon(surf, orelha, [(x + 11, y - 14), (x + 17, y - 23), (x + 19, y - 12)])
    pygame.draw.circle(surf, (20, 20, 25), (x + 12, y - 5), 2)

    if acc == "rostinho_fofo":
        pygame.draw.circle(surf, (255, 115, 148), (x + 6, y - 1), 3)
        pygame.draw.circle(surf, (255, 115, 148), (x + 16, y - 1), 3)

    if acc == "laco_vermelho":
        pygame.draw.polygon(surf, (235, 45, 70), [(x + 8, y - 15), (x + 2, y - 20), (x + 2, y - 11)])
        pygame.draw.polygon(surf, (235, 45, 70), [(x + 8, y - 15), (x + 14, y - 20), (x + 14, y - 11)])
        pygame.draw.circle(surf, (255, 215, 80), (x + 8, y - 15), 3)
    elif acc == "laco_poa":
        pygame.draw.polygon(surf, (150, 75, 240), [(x + 8, y - 15), (x + 2, y - 20), (x + 2, y - 11)])
        pygame.draw.polygon(surf, (150, 75, 240), [(x + 8, y - 15), (x + 14, y - 20), (x + 14, y - 11)])
        pygame.draw.circle(surf, (80, 245, 205), (x + 8, y - 15), 3)
    elif acc == "bone_vermelho":
        pygame.draw.rect(surf, (225, 38, 42), (x + 1, y - 17, 15, 7), border_radius=3)
        pygame.draw.line(surf, (225, 38, 42), (x + 12, y - 13), (x + 23, y - 13), 3)
    elif acc == "bone_azul":
        pygame.draw.rect(surf, (45, 115, 235), (x + 1, y - 17, 15, 7), border_radius=3)
        pygame.draw.line(surf, (45, 115, 235), (x + 12, y - 13), (x + 23, y - 13), 3)


def renderizar_frame(jogo: JogoState) -> Image.Image:
    pygame.init()
    surf = pygame.Surface((WIDTH, HEIGHT))
    fonte_g = pygame.font.SysFont(None, 32)
    fonte_p = pygame.font.SysFont(None, 22)

    fase = fase_atual(jogo.score)
    desenhar_cenario(surf, fase, time.time())
    desenhar_obstaculos(surf, jogo, fase["numero"])
    desenhar_pitbull(surf, jogo)
    desenhar_gato(surf, jogo)

    for p in jogo.particulas:
        pygame.draw.circle(surf, p.cor, (int(p.x), int(p.y)), max(2, int(p.vida * 8)))

    # HUD Superior
    pygame.draw.rect(surf, (15, 18, 28), (0, 0, WIDTH, 38))
    txt_pts = fonte_g.render(f"Pontos: {jogo.score}", True, (255, 255, 255))
    txt_fase = fonte_p.render(f"Fase {fase['numero']}: {fase['nome']}", True, fase["accent"])
    surf.blit(txt_pts, (12, 7))
    surf.blit(txt_fase, (WIDTH - txt_fase.get_width() - 12, 11))

    if jogo.status == "aguardando":
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 128))
        surf.blit(overlay, (0, 0))
        m1 = fonte_g.render("TOQUE PARA INICIAR", True, (255, 255, 255))
        m2 = fonte_p.render("Use as setas na tela para voar!", True, (230, 238, 255))
        surf.blit(m1, (WIDTH // 2 - m1.get_width() // 2, HEIGHT // 2 - 26))
        surf.blit(m2, (WIDTH // 2 - m2.get_width() // 2, HEIGHT // 2 + 12))

    elif jogo.status == "game_over":
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((28, 8, 12, 178))
        surf.blit(overlay, (0, 0))
        m1 = fonte_g.render("FIM DE JOGO", True, (255, 95, 110))
        m2 = fonte_p.render(jogo.motivo_morte, True, (255, 255, 255))
        m3 = fonte_p.render(f"Placar final: {jogo.score} pts", True, (255, 225, 110))
        surf.blit(m1, (WIDTH // 2 - m1.get_width() // 2, HEIGHT // 2 - 44))
        surf.blit(m2, (WIDTH // 2 - m2.get_width() // 2, HEIGHT // 2 - 8))
        surf.blit(m3, (WIDTH // 2 - m3.get_width() // 2, HEIGHT // 2 + 20))

    raw = pygame.image.tostring(surf, "RGB")
    return Image.frombytes("RGB", (WIDTH, HEIGHT), raw)


# --- INTERFACE STREAMLIT ---
jogo = obter_jogo()
agora = time.time()
passo_simulacao(jogo, agora - jogo.last_tick)
jogo.last_tick = agora

tocar_musica_chiptune(jogo.musica_ativa)

st.title("🐱 Fly Cat Deluxe — 4 Fases")

if jogo.status == "aguardando":
    if st.button("👆 TOQUE / CLIQUE NA TELA PARA INICIAR", use_container_width=True, type="primary"):
        reiniciar_jogo()
        st.rerun()

frame_img = renderizar_frame(jogo)
st.image(frame_img, use_container_width=True)

# Setas na tela para mobile / touch
_, col_up, _ = st.columns([1, 1, 1])
with col_up:
    if st.button("⬆️ CIMA", use_container_width=True):
        jogo.target_y = max(46.0, jogo.target_y - 60.0)
        if jogo.status == "aguardando":
            reiniciar_jogo()
        st.rerun()

col_left, col_down, col_right = st.columns([1, 1, 1])
with col_left:
    if st.button("⬅️ ESQ", use_container_width=True):
        jogo.target_x = max(120.0, jogo.target_x - 45.0)
        st.rerun()
with col_down:
    if st.button("⬇️ BAIXO", use_container_width=True):
        jogo.target_y = min(HEIGHT - 44.0, jogo.target_y + 60.0)
        if jogo.status == "aguardando":
            reiniciar_jogo()
        st.rerun()
with col_right:
    if st.button("➡️ DIR", use_container_width=True):
        jogo.target_x = min(WIDTH - 55.0, jogo.target_x + 45.0)
        st.rerun()

# Customização: Tecla A (skin), Tecla B (acessório) e Música
c_a, c_b, c_m = st.columns(3)
with c_a:
    if st.button("🎨 [A] Skin", use_container_width=True):
        jogo.skin_idx = (jogo.skin_idx + 1) % len(SKINS)
        st.rerun()
with c_b:
    if st.button("🎀 [B] Acessório", use_container_width=True):
        jogo.acessorio_idx = (jogo.acessorio_idx + 1) % len(ACESSORIOS)
        st.rerun()
with c_m:
    rotulo_m = "🔊 Som: ON" if jogo.musica_ativa else "🔇 Som: OFF"
    if st.button(rotulo_m, use_container_width=True):
        jogo.musica_ativa = not jogo.musica_ativa
        st.rerun()

skin_atual = SKINS[jogo.skin_idx % len(SKINS)]["nome"]
acc_atual = ACESSORIOS[jogo.acessorio_idx % len(ACESSORIOS)]
st.caption(f"Skin: **{skin_atual}** | Acessório: **{acc_atual}** | Fases: Universo → Japão → Fazenda → Rick and Morty")

# Fim de jogo + Reiniciar
if jogo.status == "game_over":
    st.error(f"**Fim de jogo!** {jogo.motivo_morte} — Placar final: **{jogo.score}**")
    if st.button("🔄 Reiniciar Jogo", use_container_width=True, type="primary"):
        reiniciar_jogo()
        st.rerun()

if jogo.status == "jogando":
    time.sleep(1.0 / FPS)
    st.rerun()
