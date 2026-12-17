import math
import random
import time
from dataclasses import dataclass, field
import numpy as np
from PIL import Image, ImageDraw
import pygame
import streamlit as st

# Configuração obrigatória para rodar pygame-ce em ambiente servidor (sem display X11)
import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

st.set_page_config(page_title="Fly Cat - 4 Fases", page_icon="🐱", layout="centered")

WIDTH, HEIGHT = 480, 640
FPS = 30

SKINS = [
    {"id": "laranja", "nome": "Gato Laranja", "corpo": (245, 140, 45), "sombra": (205, 105, 25), "orelha": (255, 175, 95)},
    {"id": "calico", "nome": "Gata Preta e Laranja", "corpo": (245, 245, 248), "sombra": (35, 35, 42), "orelha": (240, 130, 40)},
    {"id": "branco", "nome": "Gatinho Branco", "corpo": (248, 250, 252), "sombra": (205, 212, 222), "orelha": (255, 182, 193)},
]

ACESSORIOS = [
    "nenhum",
    "laco_vermelho",
    "laco_estampado",
    "roupinha_listrada",
    "bone_azul",
    "rostinho_fofo",
]

FASES = [
    {"numero": 1, "nome": "Universo", "pts_min": 0, "bg": (12, 16, 38), "accent": (110, 160, 255)},
    {"numero": 2, "nome": "Japão", "pts_min": 8, "bg": (34, 24, 42), "accent": (245, 110, 140)},
    {"numero": 3, "nome": "Fazenda", "pts_min": 16, "bg": (46, 88, 48), "accent": (235, 195, 75)},
    {"numero": 4, "nome": "Rick and Morty", "pts_min": 25, "bg": (18, 48, 44), "accent": (120, 255, 80)},
]

PALETA_OBSTACULOS = [
    (255, 75, 110),
    (65, 210, 255),
    (255, 200, 55),
    (165, 95, 255),
    (75, 235, 145),
    (255, 125, 55),
]


@dataclass
class Obstaculo:
    x: float
    y: float
    size: int
    cor: tuple[int, int, int]
    vy: float = 0.0
    estilo: str = "quadrado"
    passou: bool = False


@dataclass
class JogoState:
    status: str = "aguardando"  # aguardando | jogando | game_over
    cat_x: float = 150.0
    cat_y: float = 300.0
    cat_vy: float = 0.0
    target_y: float = 300.0
    target_x: float = 150.0
    dog_x: float = 42.0
    dog_y: float = 300.0
    skin_idx: int = 0
    acessorio_idx: int = 0
    score: int = 0
    base_speed: float = 3.2
    obstaculos: list[Obstaculo] = field(default_factory=list)
    spawn_timer: float = 0.0
    wing_phase: float = 0.0
    last_tick: float = field(default_factory=time.time)
    motivo_morte: str = ""


def obter_jogo() -> JogoState:
    if "jogo" not in st.session_state:
        st.session_state.jogo = JogoState()
    return st.session_state.jogo


def reiniciar_jogo(manter_custom: bool = True) -> None:
    atual = obter_jogo()
    skin_idx = atual.skin_idx if manter_custom else 0
    acc_idx = atual.acessorio_idx if manter_custom else 0
    st.session_state.jogo = JogoState(
        status="jogando",
        cat_x=165.0,
        cat_y=HEIGHT * 0.45,
        target_y=HEIGHT * 0.45,
        target_x=165.0,
        dog_x=45.0,
        dog_y=HEIGHT * 0.45,
        skin_idx=skin_idx,
        acessorio_idx=acc_idx,
        score=0,
        base_speed=3.2,
    )


def fase_atual(score: int) -> dict:
    atual = FASES[0]
    for f in FASES:
        if score >= f["pts_min"]:
            atual = f
    return atual


def criar_obstaculo(fase_num: int, velocidade: float) -> Obstaculo:
    size = random.randint(36, 56)
    y = random.randint(60, HEIGHT - 80 - size)
    cor = random.choice(PALETA_OBSTACULOS)
    vy = 0.0
    estilo = "quadrado"

    if fase_num == 1:
        estilo = random.choice(["quadrado", "estrela_box"])
        vy = random.uniform(-0.8, 0.8)
    elif fase_num == 2:
        estilo = random.choice(["quadrado", "templo_box"])
        vy = random.uniform(-1.0, 1.0)
    elif fase_num == 3:
        estilo = random.choice(["quadrado", "fardo_box"])
        vy = random.uniform(-0.6, 0.6)
    elif fase_num == 4:
        estilo = random.choice(["quadrado", "portal_box"])
        vy = random.uniform(-1.6, 1.6)

    return Obstaculo(
        x=WIDTH + 20,
        y=float(y),
        size=size,
        cor=cor,
        vy=vy + (0.25 * (velocidade - 3.2)),
        estilo=estilo,
    )


def passo_simulacao(jogo: JogoState, dt: float) -> None:
    dt = min(dt, 0.05)
    if jogo.status != "jogando":
        jogo.wing_phase += dt * 6.0
        return

    fase = fase_atual(jogo.score)
    velocidade_atual = jogo.base_speed + jogo.score * 0.14

    # Movimento suave em direção ao ponteiro / alvo (sentido vertical e horizontal contido)
    dy = jogo.target_y - jogo.cat_y
    dx = jogo.target_x - jogo.cat_x
    jogo.cat_vy = dy * 9.0
    jogo.cat_y += jogo.cat_vy * dt
    jogo.cat_x += dx * 6.0 * dt

    # Limites da tela
    jogo.cat_y = max(34.0, min(HEIGHT - 34.0, jogo.cat_y))
    jogo.cat_x = max(115.0, min(WIDTH - 55.0, jogo.cat_x))
    jogo.wing_phase += dt * 18.0

    # Pitbull branco com marrom persegue o gatinho
    perseguicao_y = (jogo.cat_y - jogo.dog_y) * 3.1
    jogo.dog_y += perseguicao_y * dt
    jogo.dog_y = max(40.0, min(HEIGHT - 40.0, jogo.dog_y))
    oscilacao_x = math.sin(time.time() * 4.0) * 14.0
    jogo.dog_x = 46.0 + oscilacao_x

    # Spawn de obstáculos coloridos
    jogo.spawn_timer -= dt
    intervalo = max(0.75, 1.55 - jogo.score * 0.025)
    if jogo.spawn_timer <= 0:
        jogo.obstaculos.append(criar_obstaculo(fase["numero"], velocidade_atual))
        jogo.spawn_timer = intervalo

    cat_rect = pygame.Rect(int(jogo.cat_x - 16), int(jogo.cat_y - 14), 32, 28)
    dog_rect = pygame.Rect(int(jogo.dog_x - 22), int(jogo.dog_y - 16), 44, 32)

    if cat_rect.colliderect(dog_rect):
        jogo.status = "game_over"
        jogo.motivo_morte = "O pitbull alcançou o gatinho!"
        return

    restantes: list[Obstaculo] = []
    for obs in jogo.obstaculos:
        obs.x -= velocidade_atual * 60.0 * dt
        obs.y += obs.vy * 45.0 * dt
        if obs.y < 30 or obs.y + obs.size > HEIGHT - 30:
            obs.vy *= -1
            obs.y = max(30.0, min(HEIGHT - 30.0 - obs.size, obs.y))

        obs_rect = pygame.Rect(int(obs.x), int(obs.y), obs.size, obs.size)
        if cat_rect.colliderect(obs_rect):
            jogo.status = "game_over"
            jogo.motivo_morte = "Colidiu com um obstáculo colorido!"
            return

        if not obs.passou and (obs.x + obs.size) < jogo.cat_x:
            obs.passou = True
            jogo.score += 1

        if obs.x + obs.size > -40:
            restantes.append(obs)

    jogo.obstaculos = restantes


def desenhar_cenario(surf: pygame.Surface, fase: dict, t: float) -> None:
    surf.fill(fase["bg"])
    num = fase["numero"]

    if num == 1:  # Universo
        rng = random.Random(42)
        for _ in range(45):
            sx = rng.randint(0, WIDTH - 1)
            sy = rng.randint(0, HEIGHT - 1)
            brilho = 140 + int(115 * math.sin(t * 2.5 + sx))
            pygame.draw.circle(surf, (brilho, brilho, 255), (sx, sy), rng.choice([1, 2]))
        pygame.draw.circle(surf, (85, 55, 145), (390, 120), 42)
        pygame.draw.ellipse(surf, (165, 120, 220), (335, 112, 110, 18), 2)

    elif num == 2:  # Japão
        pygame.draw.circle(surf, (235, 70, 95), (380, 115), 48)
        for i in range(5):
            px = int((i * 120 - t * 20) % (WIDTH + 120)) - 60
            pygame.draw.rect(surf, (22, 16, 30), (px, HEIGHT - 110, 75, 110))
            pygame.draw.rect(surf, (180, 45, 65), (px - 10, HEIGHT - 118, 95, 10))

    elif num == 3:  # Fazenda
        pygame.draw.rect(surf, (125, 195, 235), (0, 0, WIDTH, HEIGHT - 95))
        pygame.draw.rect(surf, (72, 138, 52), (0, HEIGHT - 95, WIDTH, 95))
        pygame.draw.rect(surf, (185, 55, 45), (355, HEIGHT - 155, 65, 60))
        pygame.draw.polygon(
            surf,
            (110, 30, 25),
            [(348, HEIGHT - 155), (387, HEIGHT - 190), (427, HEIGHT - 155)],
        )

    elif num == 4:  # Rick and Morty
        pygame.draw.circle(surf, (60, 225, 70), (385, 125), 46, 4)
        pygame.draw.circle(surf, (150, 255, 120), (385, 125), 32, 3)
        for i in range(6):
            gx = (i * 95 + int(t * 30)) % WIDTH
            pygame.draw.line(surf, (95, 245, 85), (gx, HEIGHT - 45), (gx + 12, HEIGHT), 3)


def desenhar_obstaculos(surf: pygame.Surface, jogo: JogoState, fase_num: int) -> None:
    for obs in jogo.obstaculos:
        r = pygame.Rect(int(obs.x), int(obs.y), obs.size, obs.size)
        pygame.draw.rect(surf, obs.cor, r, border_radius=6)
        borda = (255, 255, 255) if fase_num != 4 else (130, 255, 70)
        pygame.draw.rect(surf, borda, r, width=2, border_radius=6)

        # Detalhe interno por fase
        cx, cy = r.center
        if fase_num == 1:
            pygame.draw.circle(surf, (255, 255, 255), (cx, cy), 5)
        elif fase_num == 2:
            pygame.draw.line(surf, (255, 240, 245), (r.left + 6, cy), (r.right - 6, cy), 2)
        elif fase_num == 3:
            pygame.draw.line(surf, (120, 75, 25), (cx, r.top + 6), (cx, r.bottom - 6), 3)
        elif fase_num == 4:
            pygame.draw.circle(surf, (20, 40, 20), (cx, cy), max(4, obs.size // 4), 2)


def desenhar_pitbull(surf: pygame.Surface, jogo: JogoState) -> None:
    x, y = int(jogo.dog_x), int(jogo.dog_y)
    branco = (245, 245, 248)
    marrom = (138, 82, 42)
    # Corpo musculoso branco
    pygame.draw.ellipse(surf, branco, (x - 24, y - 13, 38, 25))
    # Mancha marrom no dorso e orelha
    pygame.draw.ellipse(surf, marrom, (x - 14, y - 12, 18, 13))
    pygame.draw.ellipse(surf, branco, (x + 4, y - 17, 22, 20))
    pygame.draw.polygon(surf, marrom, [(x + 8, y - 15), (x + 4, y - 25), (x + 15, y - 17)])
    pygame.draw.polygon(surf, branco, [(x + 17, y - 15), (x + 22, y - 24), (x + 24, y - 14)])
    # Olho bravo e focinho
    pygame.draw.circle(surf, (210, 35, 35), (x + 17, y - 8), 3)
    pygame.draw.circle(surf, (25, 25, 25), (x + 26, y - 6), 3)


def desenhar_gato(surf: pygame.Surface, jogo: JogoState) -> None:
    x, y = int(jogo.cat_x), int(jogo.cat_y)
    skin = SKINS[jogo.skin_idx % len(SKINS)]
    acc = ACESSORIOS[jogo.acessorio_idx % len(ACESSORIOS)]
    corpo = skin["corpo"]
    sombra = skin["sombra"]
    orelha = skin["orelha"]

    # Asinhas batendo
    asa_y = int(math.sin(jogo.wing_phase) * 9)
    pygame.draw.polygon(surf, (255, 255, 255), [(x - 4, y - 2), (x - 20, y - 18 + asa_y), (x - 10, y + 4)])
    pygame.draw.polygon(surf, (255, 255, 255), [(x + 2, y - 2), (x - 12, y - 14 - asa_y), (x - 4, y + 5)])

    # Corpo do gato
    pygame.draw.ellipse(surf, corpo, (x - 16, y - 12, 32, 24))
    if skin["id"] == "calico":
        pygame.draw.ellipse(surf, sombra, (x - 12, y - 10, 13, 12))
        pygame.draw.ellipse(surf, orelha, (x + 1, y - 6, 12, 11))

    # Roupinha opcional (tecla B)
    if acc == "roupinha_listrada":
        pygame.draw.rect(surf, (55, 130, 245), (x - 12, y - 8, 24, 16), border_radius=5)
        pygame.draw.line(surf, (255, 235, 90), (x - 11, y - 2), (x + 11, y - 2), 2)
        pygame.draw.line(surf, (255, 235, 90), (x - 11, y + 4), (x + 11, y + 4), 2)

    # Cabeça e orelhas
    pygame.draw.circle(surf, corpo, (x + 8, y - 4), 12)
    pygame.draw.polygon(surf, orelha, [(x + 1, y - 12), (x - 1, y - 23), (x + 8, y - 15)])
    pygame.draw.polygon(surf, orelha, [(x + 11, y - 14), (x + 17, y - 23), (x + 19, y - 12)])

    # Olhos
    pygame.draw.circle(surf, (20, 20, 25), (x + 12, y - 5), 2)
    if acc == "rostinho_fofo":
        pygame.draw.circle(surf, (255, 120, 150), (x + 6, y - 1), 3)
        pygame.draw.circle(surf, (255, 120, 150), (x + 16, y - 1), 3)

    # Laço ou boné (tecla B)
    if acc == "laco_vermelho":
        pygame.draw.polygon(surf, (235, 45, 70), [(x + 8, y - 15), (x + 2, y - 20), (x + 2, y - 11)])
        pygame.draw.polygon(surf, (235, 45, 70), [(x + 8, y - 15), (x + 14, y - 20), (x + 14, y - 11)])
        pygame.draw.circle(surf, (255, 215, 80), (x + 8, y - 15), 3)
    elif acc == "laco_estampado":
        pygame.draw.polygon(surf, (150, 80, 240), [(x + 8, y - 15), (x + 2, y - 20), (x + 2, y - 11)])
        pygame.draw.polygon(surf, (150, 80, 240), [(x + 8, y - 15), (x + 14, y - 20), (x + 14, y - 11)])
        pygame.draw.circle(surf, (80, 240, 200), (x + 8, y - 15), 3)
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

    # HUD: Placar e Fase
    pygame.draw.rect(surf, (15, 18, 28), (0, 0, WIDTH, 36))
    txt_pts = fonte_g.render(f"Pontos: {jogo.score}", True, (255, 255, 255))
    txt_fase = fonte_p.render(f"Fase {fase['numero']}: {fase['nome']}", True, fase["accent"])
    surf.blit(txt_pts, (12, 6))
    surf.blit(txt_fase, (WIDTH - txt_fase.get_width() - 12, 10))

    if jogo.status == "aguardando":
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 130))
        surf.blit(overlay, (0, 0))
        m1 = fonte_g.render("TOQUE PARA INICIAR", True, (255, 255, 255))
        m2 = fonte_p.render("Use o ponteiro/controle para guiar o gatinho", True, (220, 230, 245))
        surf.blit(m1, (WIDTH // 2 - m1.get_width() // 2, HEIGHT // 2 - 25))
        surf.blit(m2, (WIDTH // 2 - m2.get_width() // 2, HEIGHT // 2 + 12))

    elif jogo.status == "game_over":
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((25, 8, 12, 175))
        surf.blit(overlay, (0, 0))
        m1 = fonte_g.render("FIM DE JOGO", True, (255, 95, 110))
        m2 = fonte_p.render(jogo.motivo_morte, True, (255, 255, 255))
        m3 = fonte_p.render(f"Placar final: {jogo.score} pts", True, (255, 225, 110))
        surf.blit(m1, (WIDTH // 2 - m1.get_width() // 2, HEIGHT // 2 - 45))
        surf.blit(m2, (WIDTH // 2 - m2.get_width() // 2, HEIGHT // 2 - 10))
        surf.blit(m3, (WIDTH // 2 - m3.get_width() // 2, HEIGHT // 2 + 18))

    raw = pygame.image.tostring(surf, "RGB")
    return Image.frombytes("RGB", (WIDTH, HEIGHT), raw)


# --- INTERFACE STREAMLIT ---
jogo = obter_jogo()
agora = time.time()
passo_simulacao(jogo, agora - jogo.last_tick)
jogo.last_tick = agora

st.title("🐱 Fly Cat — 4 Fases")

# Iniciar ao tocar/clicar na tela
if jogo.status == "aguardando":
    if st.button("👆 Toque / Clique aqui para iniciar o jogo", use_container_width=True, type="primary"):
        reiniciar_jogo()
        st.rerun()

# Renderização do frame atual
frame_img = renderizar_frame(jogo)
st.image(frame_img, use_container_width=True)

# Controles de direção (ponteiro / toque / setas) e customização (A / B)
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("⬆️ Cima (↑)", use_container_width=True):
        jogo.target_y = max(40.0, jogo.target_y - 65.0)
        if jogo.status == "aguardando":
            reiniciar_jogo()
        st.rerun()
with col2:
    if st.button("⬇️ Baixo (↓)", use_container_width=True):
        jogo.target_y = min(HEIGHT - 40.0, jogo.target_y + 65.0)
        if jogo.status == "aguardando":
            reiniciar_jogo()
        st.rerun()
with col3:
    if st.button("➡️ Avançar (→)", use_container_width=True):
        jogo.target_x = min(WIDTH - 60.0, jogo.target_x + 45.0)
        st.rerun()

# Ajuste fino do ponteiro (simula posição Y/X do ponteiro na tela)
ponteiro_y = st.slider(
    "🎯 Posição vertical do ponteiro / toque (controla o sentido do gatinho)",
    min_value=35,
    max_value=HEIGHT - 35,
    value=int(jogo.target_y),
)
if abs(ponteiro_y - jogo.target_y) > 2:
    jogo.target_y = float(ponteiro_y)
    if jogo.status == "aguardando":
        reiniciar_jogo()

c_skin, c_acc = st.columns(2)
with c_skin:
    if st.button("🎨 Tecla A — Trocar cor/skin do gato", use_container_width=True):
        jogo.skin_idx = (jogo.skin_idx + 1) % len(SKINS)
        st.rerun()
with c_acc:
    if st.button("🎀 Tecla B — Trocar acessório/estampa", use_container_width=True):
        jogo.acessorio_idx = (jogo.acessorio_idx + 1) % len(ACESSORIOS)
        st.rerun()

skin_atual = SKINS[jogo.skin_idx % len(SKINS)]["nome"]
acc_atual = ACESSORIOS[jogo.acessorio_idx % len(ACESSORIOS)]
st.caption(f"Skin atual: **{skin_atual}** | Acessório (`B`): **{acc_atual}**")

# Tela de Fim de Jogo + botão de reiniciar
if jogo.status == "game_over":
    st.error(f"**Fim de jogo!** {jogo.motivo_morte} — Placar final: **{jogo.score}**")
    if st.button("🔄 Reiniciar Jogo", use_container_width=True, type="primary"):
        reiniciar_jogo()
        st.rerun()

# Loop automático enquanto estiver jogando
if jogo.status == "jogando":
    time.sleep(1.0 / FPS)
    st.rerun()
