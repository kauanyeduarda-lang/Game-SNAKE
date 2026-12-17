import math
import os
import random
import time
from dataclasses import dataclass, field

from PIL import Image
import pygame
import streamlit as st
import streamlit.components.v1 as components

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

st.set_page_config(page_title="Xadrez do Gato — 4 Temas", page_icon="♟️", layout="centered")

BOARD_SIZE = 480
CELL = BOARD_SIZE // 8
STATE_KEY = "xadrez_gato_v1"

SKINS_GATO = [
    {"id": "laranja", "nome": "Gato Laranja", "corpo": (245, 145, 45), "sombra": (195, 95, 20), "orelha": (255, 178, 95)},
    {"id": "calico", "nome": "Gata Preta e Laranja", "corpo": (248, 248, 250), "sombra": (32, 32, 38), "orelha": (240, 130, 38)},
    {"id": "branco", "nome": "Gatinho Branco", "corpo": (250, 252, 255), "sombra": (198, 208, 222), "orelha": (255, 182, 198)},
]

ACESSORIOS_GATO = [
    "nenhum",
    "laco_vermelho",
    "laco_estampado",
    "roupinha_fofa",
    "roupinha_listrada",
    "bone_azul",
    "rostinho_fofo",
]

TEMAS_TABULEIRO = {
    "Universo": {
        "bg": (14, 18, 44),
        "clara": (195, 208, 255),
        "escura": (58, 66, 128),
        "destaque": (120, 220, 255),
    },
    "Doceria": {
        "bg": (255, 222, 236),
        "clara": (255, 246, 250),
        "escura": (235, 135, 175),
        "destaque": (255, 195, 65),
    },
    "Fazenda": {
        "bg": (122, 196, 112),
        "clara": (244, 232, 196),
        "escura": (118, 168, 78),
        "destaque": (255, 215, 70),
    },
    "Rick and Morty": {
        "bg": (18, 46, 42),
        "clara": (182, 245, 175),
        "escura": (38, 108, 78),
        "destaque": (125, 255, 78),
    },
}

ESTILOS_PECAS = ["Clássico", "Gatinhos & Amigos", "Pastel", "Portal"]

VALOR_PECA = {"P": 1, "N": 3, "B": 3, "R": 5, "Q": 9, "K": 100}
SIMBOLO_PECA = {
    ("w", "K"): "♔", ("w", "Q"): "♕", ("w", "R"): "♖", ("w", "B"): "♗", ("w", "N"): "♘", ("w", "P"): "♙",
    ("b", "K"): "♚", ("b", "Q"): "♛", ("b", "R"): "♜", ("b", "B"): "♝", ("b", "N"): "♞", ("b", "P"): "♟",
}


def tabuleiro_inicial() -> list[list[tuple[str, str] | None]]:
    back = ["R", "N", "B", "Q", "K", "B", "N", "R"]
    board: list[list[tuple[str, str] | None]] = [[None for _ in range(8)] for _ in range(8)]
    for c, p in enumerate(back):
        board[0][c] = ("b", p)
        board[1][c] = ("b", "P")
        board[6][c] = ("w", "P")
        board[7][c] = ("w", p)
    return board


@dataclass
class JogoXadrezState:
    modo: str = "Bot Gato"  # Bot Gato | Outra pessoa | Sozinha
    tema: str = "Universo"
    estilo_pecas: str = "Clássico"
    skin_idx: int = 0
    acessorio_idx: int = 0
    musica_ativa: bool = True
    iniciado: bool = True
    turno: str = "w"  # w = brancas, b = pretas / bot gato
    board: list[list[tuple[str, str] | None]] = field(default_factory=tabuleiro_inicial)
    selecionada: tuple[int, int] | None = None
    ultimo_lance: str = "Partida iniciada — vez das Brancas."
    vencedor: str | None = None
    fim_de_jogo: bool = False
    pts_w: int = 0
    pts_b: int = 0
    msg_timer: float = field(default_factory=time.time)


def obter_estado() -> JogoXadrezState:
    if STATE_KEY not in st.session_state:
        st.session_state[STATE_KEY] = JogoXadrezState()
    return st.session_state[STATE_KEY]


def reiniciar_partida(manter_config: bool = True) -> None:
    atual = obter_estado()
    st.session_state[STATE_KEY] = JogoXadrezState(
        modo=atual.modo if manter_config else "Bot Gato",
        tema=atual.tema if manter_config else "Universo",
        estilo_pecas=atual.estilo_pecas if manter_config else "Clássico",
        skin_idx=atual.skin_idx if manter_config else 0,
        acessorio_idx=atual.acessorio_idx if manter_config else 0,
        musica_ativa=atual.musica_ativa if manter_config else True,
        iniciado=True,
        turno="w",
        board=tabuleiro_inicial(),
        selecionada=None,
        ultimo_lance="Nova partida iniciada — vez das Brancas.",
        vencedor=None,
        fim_de_jogo=False,
        pts_w=0,
        pts_b=0,
    )


def dentro_tabuleiro(r: int, c: int) -> bool:
    return 0 <= r < 8 and 0 <= c < 8


def caminho_livre(board: list[list[tuple[str, str] | None]], r1: int, c1: int, r2: int, c2: int) -> bool:
    dr = (r2 - r1)
    dc = (c2 - c1)
    step_r = 0 if dr == 0 else (1 if dr > 0 else -1)
    step_c = 0 if dc == 0 else (1 if dc > 0 else -1)
    cr, cc = r1 + step_r, c1 + step_c
    while (cr, cc) != (r2, c2):
        if board[cr][cc] is not None:
            return False
        cr += step_r
        cc += step_c
    return True


def movimento_valido(board: list[list[tuple[str, str] | None]], r1: int, c1: int, r2: int, c2: int) -> bool:
    if not dentro_tabuleiro(r1, c1) or not dentro_tabuleiro(r2, c2):
        return False
    if (r1, c1) == (r2, c2):
        return False
    peca = board[r1][c1]
    if peca is None:
        return False
    cor, tipo = peca
    alvo = board[r2][c2]
    if alvo is not None and alvo[0] == cor:
        return False

    dr = r2 - r1
    dc = c2 - c1
    adr = abs(dr)
    adc = abs(dc)

    if tipo == "P":
        direcao = -1 if cor == "w" else 1
        start_row = 6 if cor == "w" else 1
        # Avanço simples
        if dc == 0 and dr == direcao and alvo is None:
            return True
        # Avanço duplo inicial
        if dc == 0 and r1 == start_row and dr == 2 * direcao and alvo is None:
            meio_r = r1 + direcao
            if board[meio_r][c1] is None:
                return True
        # Captura diagonal
        if adc == 1 and dr == direcao and alvo is not None and alvo[0] != cor:
            return True
        return False

    if tipo == "R":
        if dr == 0 or dc == 0:
            return caminho_livre(board, r1, c1, r2, c2)
        return False

    if tipo == "B":
        if adr == adc:
            return caminho_livre(board, r1, c1, r2, c2)
        return False

    if tipo == "N":
        return (adr == 2 and adc == 1) or (adr == 1 and adc == 2)

    if tipo == "Q":
        if dr == 0 or dc == 0 or adr == adc:
            return caminho_livre(board, r1, c1, r2, c2)
        return False

    if tipo == "K":
        return adr <= 1 and adc <= 1

    return False


def listar_lances_validos(board: list[list[tuple[str, str] | None]], cor: str) -> list[tuple[int, int, int, int]]:
    lances = []
    for r1 in range(8):
        for c1 in range(8):
            p = board[r1][c1]
            if p and p[0] == cor:
                for r2 in range(8):
                    for c2 in range(8):
                        if movimento_valido(board, r1, c1, r2, c2):
                            lances.append((r1, c1, r2, c2))
    return lances


def aplicar_lance(estado: JogoXadrezState, r1: int, c1: int, r2: int, c2: int) -> None:
    peca = estado.board[r1][c1]
    if peca is None:
        return
    cor, tipo = peca
    capturada = estado.board[r2][c2]

    if capturada is not None:
        cap_cor, cap_tipo = capturada
        pts = VALOR_PECA.get(cap_tipo, 1)
        if cor == "w":
            estado.pts_w += pts
        else:
            estado.pts_b += pts

    # Promoção automática de peão
    novo_tipo = tipo
    if tipo == "P" and ((cor == "w" and r2 == 0) or (cor == "b" and r2 == 7)):
        novo_tipo = "Q"

    estado.board[r2][c2] = (cor, novo_tipo)
    estado.board[r1][c1] = None
    estado.selecionada = None

    cols_letras = "abcdefgh"
    origem_txt = f"{cols_letras[c1]}{8 - r1}"
    destino_txt = f"{cols_letras[c2]}{8 - r2}"
    quem = "Brancas" if cor == "w" else ("Bot Gato" if estado.modo == "Bot Gato" else "Pretas")
    estado.ultimo_lance = f"{quem}: {novo_tipo} {origem_txt} → {destino_txt}"

    # Vitória se rei capturado ou adversário sem lances
    if capturada is not None and capturada[1] == "K":
        estado.fim_de_jogo = True
        estado.vencedor = quem
        return

    prox_turno = "b" if cor == "w" else "w"
    if not listar_lances_validos(estado.board, prox_turno):
        estado.fim_de_jogo = True
        estado.vencedor = quem
        estado.ultimo_lance += f" — Xeque-mate / sem lances! Vitória de {quem}."
        return

    estado.turno = prox_turno


def executar_lance_bot_gato(estado: JogoXadrezState) -> None:
    if estado.fim_de_jogo or estado.modo != "Bot Gato" or estado.turno != "b":
        return
    lances = listar_lances_validos(estado.board, "b")
    if not lances:
        estado.fim_de_jogo = True
        estado.vencedor = "Brancas"
        return

    # Prioriza capturas de maior valor
    melhores = []
    maior_pts = -1
    for r1, c1, r2, c2 in lances:
        alvo = estado.board[r2][c2]
        val = VALOR_PECA.get(alvo[1], 0) if alvo else 0
        if val > maior_pts:
            maior_pts = val
            melhores = [(r1, c1, r2, c2)]
        elif val == maior_pts:
            melhores.append((r1, c1, r2, c2))

    r1, c1, r2, c2 = random.choice(melhores)
    aplicar_lance(estado, r1, c1, r2, c2)


def ponte_audio_e_teclado(musica_ativa: bool) -> None:
    components.html(
        f"""
        <script>
        (function() {{
            const parentWin = window.parent;
            const ativa = {str(musica_ativa).lower()};

            if (!parentWin.__xadrezGatoAudio) {{
                const AudioCtx = parentWin.AudioContext || parentWin.webkitAudioContext;
                if (AudioCtx) {{
                    const ctx = new AudioCtx();
                    const notas = [
                        523, 659, 784, 659, 880, 784, 659, 587,
                        523, 587, 659, 784, 659, 587, 523, 392
                    ];
                    let idx = 0;
                    const timer = setInterval(() => {{
                        if (!parentWin.__xadrezGatoAudio || !parentWin.__xadrezGatoAudio.ativa) return;
                        if (ctx.state === 'suspended') {{
                            ctx.resume().catch(() => {{}});
                        }}
                        const freq = notas[idx % notas.length];
                        idx++;
                        const osc = ctx.createOscillator();
                        const gain = ctx.createGain();
                        osc.type = 'triangle';
                        osc.frequency.setValueAtTime(freq, ctx.currentTime);
                        gain.gain.setValueAtTime(0.035, ctx.currentTime);
                        gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.16);
                        osc.connect(gain);
                        gain.connect(ctx.destination);
                        osc.start();
                        osc.stop(ctx.currentTime + 0.17);
                    }}, 210);
                    parentWin.__xadrezGatoAudio = {{ ctx, timer, ativa }};
                }}
            }} else {{
                parentWin.__xadrezGatoAudio.ativa = ativa;
            }}

            if (!parentWin.__xadrezGatoKeyBound) {{
                parentWin.__xadrezGatoKeyBound = true;
                parentWin.document.addEventListener('keydown', (e) => {{
                    const key = e.key.toLowerCase();
                    if (['a', 'b', 'arrowup', 'arrowdown', 'arrowleft', 'arrowright'].includes(key)) {{
                        const url = new URL(parentWin.location.href);
                        url.searchParams.set('tecla', key + '_' + Date.now());
                        parentWin.history.replaceState({{}}, '', url.toString());
                    }}
                }});
            }}
        }})();
        </script>
        """,
        height=0,
    )


def processar_teclas(estado: JogoXadrezState) -> None:
    raw = st.query_params.get("tecla")
    if not raw:
        return
    parte = str(raw).split("_")[0].lower()
    if parte == "a":
        estado.skin_idx = (estado.skin_idx + 1) % len(SKINS_GATO)
    elif parte == "b":
        estado.acessorio_idx = (estado.acessorio_idx + 1) % len(ACESSORIOS_GATO)
    elif parte in ("arrowup", "arrowdown", "arrowleft", "arrowright"):
        estado.skin_idx = (estado.skin_idx + 1) % len(SKINS_GATO)
    st.query_params.clear()


def desenhar_bot_gato_apresentador(surf: pygame.Surface, estado: JogoXadrezState, x: int, y: int) -> None:
    skin = SKINS_GATO[estado.skin_idx % len(SKINS_GATO)]
    acc = ACESSORIOS_GATO[estado.acessorio_idx % len(ACESSORIOS_GATO)]
    corpo = skin["corpo"]
    sombra = skin["sombra"]
    orelha = skin["orelha"]

    # Corpo do gato
    pygame.draw.ellipse(surf, corpo, (x - 18, y - 12, 36, 26))
    if skin["id"] == "calico":
        pygame.draw.ellipse(surf, sombra, (x - 14, y - 10, 14, 12))
        pygame.draw.ellipse(surf, orelha, (x + 2, y - 4, 12, 11))

    if acc == "roupinha_fofa":
        pygame.draw.rect(surf, (235, 65, 110), (x - 14, y - 6, 28, 16), border_radius=6)
    elif acc == "roupinha_listrada":
        pygame.draw.rect(surf, (60, 130, 240), (x - 14, y - 6, 28, 16), border_radius=6)
        pygame.draw.line(surf, (255, 230, 80), (x - 12, y), (x + 12, y), 2)

    # Cabeça e orelhas
    pygame.draw.circle(surf, corpo, (x, y - 16), 14)
    pygame.draw.polygon(surf, orelha, [(x - 11, y - 24), (x - 14, y - 36), (x - 3, y - 28)])
    pygame.draw.polygon(surf, orelha, [(x + 11, y - 24), (x + 14, y - 36), (x + 3, y - 28)])

    # Olhos
    pygame.draw.circle(surf, (20, 20, 25), (x - 5, y - 17), 2)
    pygame.draw.circle(surf, (20, 20, 25), (x + 5, y - 17), 2)

    if acc == "rostinho_fofo":
        pygame.draw.circle(surf, (255, 110, 145), (x - 8, y - 12), 3)
        pygame.draw.circle(surf, (255, 110, 145), (x + 8, y - 12), 3)
    elif acc == "laco_vermelho":
        pygame.draw.polygon(surf, (235, 45, 70), [(x, y - 29), (x - 7, y - 34), (x - 7, y - 24)])
        pygame.draw.polygon(surf, (235, 45, 70), [(x, y - 29), (x + 7, y - 34), (x + 7, y - 24)])
        pygame.draw.circle(surf, (255, 215, 80), (x, y - 29), 3)
    elif acc == "laco_estampado":
        pygame.draw.polygon(surf, (150, 75, 240), [(x, y - 29), (x - 7, y - 34), (x - 7, y - 24)])
        pygame.draw.polygon(surf, (150, 75, 240), [(x, y - 29), (x + 7, y - 34), (x + 7, y - 24)])
        pygame.draw.circle(surf, (80, 245, 205), (x, y - 29), 3)
    elif acc == "bone_azul":
        pygame.draw.rect(surf, (45, 115, 235), (x - 10, y - 32, 20, 7), border_radius=3)
        pygame.draw.line(surf, (45, 115, 235), (x + 5, y - 27), (x + 16, y - 27), 3)


def desenhar_cenario_fundo(surf: pygame.Surface, tema: str, t: float) -> None:
    info = TEMAS_TABULEIRO.get(tema, TEMAS_TABULEIRO["Universo"])
    surf.fill(info["bg"])
    if tema == "Universo":
        rng = random.Random(11)
        for _ in range(36):
            sx = rng.randint(0, BOARD_SIZE - 1)
            sy = rng.randint(0, BOARD_SIZE - 1)
            pygame.draw.circle(surf, (200, 220, 255), (sx, sy), 1)
    elif tema == "Doceria":
        for i in range(6):
            cx = (i * 90 + int(t * 15)) % BOARD_SIZE
            pygame.draw.circle(surf, (255, 175, 205), (cx, 35 + (i % 3) * 140), 12)
    elif tema == "Fazenda":
        pygame.draw.rect(surf, (82, 162, 64), (0, BOARD_SIZE - 26, BOARD_SIZE, 26))
    elif tema == "Rick and Morty":
        pygame.draw.circle(surf, (80, 240, 90), (BOARD_SIZE - 45, 45), 24, 3)


def renderizar_tabuleiro(estado: JogoXadrezState) -> Image.Image:
    pygame.init()
    total_h = BOARD_SIZE + 54
    surf = pygame.Surface((BOARD_SIZE, total_h))
    desenhar_cenario_fundo(surf, estado.tema, time.time())

    tema_info = TEMAS_TABULEIRO.get(estado.tema, TEMAS_TABULEIRO["Universo"])
    fonte_peca = pygame.font.SysFont("dejavusans", 36)
    fonte_hud = pygame.font.SysFont(None, 22)

    # Barra superior com Bot Gato e Placar
    pygame.draw.rect(surf, (18, 22, 34), (0, 0, BOARD_SIZE, 54))
    desenhar_bot_gato_apresentador(surf, estado, 28, 38)
    txt_placar = fonte_hud.render(
        f"Placar — Brancas: {estado.pts_w} | Pretas/Bot: {estado.pts_b} | Turno: {'Brancas' if estado.turno == 'w' else 'Pretas'}",
        True,
        (255, 255, 255),
    )
    surf.blit(txt_placar, (56, 18))

    offset_y = 54
    for r in range(8):
        for c in range(8):
            x = c * CELL
            y = offset_y + r * CELL
            cor_casa = tema_info["clara"] if (r + c) % 2 == 0 else tema_info["escura"]
            pygame.draw.rect(surf, cor_casa, (x, y, CELL, CELL))

            if estado.selecionada == (r, c):
                pygame.draw.rect(surf, tema_info["destaque"], (x + 2, y + 2, CELL - 4, CELL - 4), width=4)
            elif estado.selecionada is not None:
                sr, sc = estado.selecionada
                if movimento_valido(estado.board, sr, sc, r, c):
                    pygame.draw.circle(surf, tema_info["destaque"], (x + CELL // 2, y + CELL // 2), 8)

            peca = estado.board[r][c]
            if peca is not None:
                cor_p, tipo_p = peca
                simbolo = SIMBOLO_PECA.get((cor_p, tipo_p), "?")
                cor_glyph = (255, 252, 240) if cor_p == "w" else (28, 28, 36)
                if estado.estilo_pecas == "Pastel":
                    cor_glyph = (255, 245, 250) if cor_p == "w" else (110, 65, 135)
                elif estado.estilo_pecas == "Portal":
                    cor_glyph = (180, 255, 160) if cor_p == "w" else (45, 140, 110)

                sombra_g = fonte_peca.render(simbolo, True, (0, 0, 0))
                glyph = fonte_peca.render(simbolo, True, cor_glyph)
                gx = x + (CELL - glyph.get_width()) // 2
                gy = y + (CELL - glyph.get_height()) // 2
                surf.blit(sombra_g, (gx + 2, gy + 2))
                surf.blit(glyph, (gx, gy))

    if estado.fim_de_jogo:
        overlay = pygame.Surface((BOARD_SIZE, total_h), pygame.SRCALPHA)
        overlay.fill((20, 8, 12, 185))
        surf.blit(overlay, (0, 0))
        f_g = pygame.font.SysFont(None, 42)
        f_p = pygame.font.SysFont(None, 26)
        m1 = f_g.render("FIM DE JOGO", True, (255, 100, 115))
        m2 = f_p.render(f"Vencedor: {estado.vencedor or 'Partida encerrada'}", True, (255, 235, 130))
        surf.blit(m1, (BOARD_SIZE // 2 - m1.get_width() // 2, total_h // 2 - 36))
        surf.blit(m2, (BOARD_SIZE // 2 - m2.get_width() // 2, total_h // 2 + 6))

    raw = pygame.image.tostring(surf, "RGB")
    return Image.frombytes("RGB", (BOARD_SIZE, total_h), raw)


# --- INTERFACE STREAMLIT ---
estado = obter_estado()
processar_teclas(estado)
ponte_audio_e_teclado(estado.musica_ativa)

st.title("♟️ Xadrez do Gato — 4 Temas")

# Escolha de modo, tema e estilo de peças (inicia imediatamente)
c_modo, c_tema, c_estilo = st.columns(3)
with c_modo:
    novo_modo = st.selectbox(
        "Modo de jogo",
        ["Bot Gato", "Outra pessoa", "Sozinha"],
        index=["Bot Gato", "Outra pessoa", "Sozinha"].index(estado.modo),
    )
    if novo_modo != estado.modo:
        estado.modo = novo_modo
        if estado.modo == "Bot Gato" and estado.turno == "b" and not estado.fim_de_jogo:
            executar_lance_bot_gato(estado)
        st.rerun()

with c_tema:
    novo_tema = st.selectbox(
        "Tema (Fundo e Tabuleiro)",
        list(TEMAS_TABULEIRO.keys()),
        index=list(TEMAS_TABULEIRO.keys()).index(estado.tema),
    )
    if novo_tema != estado.tema:
        estado.tema = novo_tema
        st.rerun()

with c_estilo:
    novo_estilo = st.selectbox(
        "Estilo das peças",
        ESTILOS_PECAS,
        index=ESTILOS_PECAS.index(estado.estilo_pecas),
    )
    if novo_estilo != estado.estilo_pecas:
        estado.estilo_pecas = novo_estilo
        st.rerun()

# Controles do Bot Gato (A: cor/skin, B: acessórios/estampas, Som ON/OFF)
c_a, c_b, c_som = st.columns(3)
with c_a:
    if st.button("🎨 [A] Skin do Gato", use_container_width=True):
        estado.skin_idx = (estado.skin_idx + 1) % len(SKINS_GATO)
        st.rerun()
with c_b:
    if st.button("🎀 [B] Acessório/Estampa", use_container_width=True):
        estado.acessorio_idx = (estado.acessorio_idx + 1) % len(ACESSORIOS_GATO)
        st.rerun()
with c_som:
    rotulo_som = "🔊 Música: ON" if estado.musica_ativa else "🔇 Música: OFF"
    if st.button(rotulo_som, use_container_width=True):
        estado.musica_ativa = not estado.musica_ativa
        st.rerun()

skin_nome = SKINS_GATO[estado.skin_idx % len(SKINS_GATO)]["nome"]
acc_nome = ACESSORIOS_GATO[estado.acessorio_idx % len(ACESSORIOS_GATO)]
st.caption(
    f"Bot Gato: **{skin_nome}** | Acessório: **{acc_nome}** | "
    f"Placar: **Brancas {estado.pts_w}** x **{estado.pts_b} Pretas** | {estado.ultimo_lance}"
)

# Tabuleiro renderizado via pygame-ce
img_board = renderizar_tabuleiro(estado)
st.image(img_board, use_container_width=True)

# Controles touch/mobile para selecionar linha e coluna e tocar para mover
if not estado.fim_de_jogo:
    st.markdown("**Toque para selecionar e mover na ordem do xadrez:**")
    col_l, col_c, col_acao = st.columns([1, 1, 1.4])
    letras_col = ["a", "b", "c", "d", "e", "f", "g", "h"]
    nums_lin = ["8", "7", "6", "5", "4", "3", "2", "1"]

    sel_r, sel_c = estado.selecionada if estado.selecionada else (6, 4)
    with col_l:
        esc_lin = st.selectbox("Linha", nums_lin, index=sel_r, key="sel_lin_touch")
    with col_c:
        esc_col = st.selectbox("Coluna", letras_col, index=sel_c, key="sel_col_touch")

    r_alvo = nums_lin.index(esc_lin)
    c_alvo = letras_col.index(esc_col)

    with col_acao:
        st.write("")
        st.write("")
        if st.button("👆 Apertar / Confirmar Casa", use_container_width=True, type="primary"):
            pode_jogar = (
                estado.modo in ("Outra pessoa", "Sozinha")
                or (estado.modo == "Bot Gato" and estado.turno == "w")
            )
            if pode_jogar:
                peca_casa = estado.board[r_alvo][c_alvo]
                if estado.selecionada is None:
                    if peca_casa is not None and peca_casa[0] == estado.turno:
                        estado.selecionada = (r_alvo, c_alvo)
                        estado.ultimo_lance = f"Selecionada {esc_col}{esc_lin} ({peca_casa[1]})."
                    else:
                        estado.ultimo_lance = f"Escolha uma peça da vez ({'Brancas' if estado.turno == 'w' else 'Pretas'})."
                else:
                    r1, c1 = estado.selecionada
                    if (r1, c1) == (r_alvo, c_alvo):
                        estado.selecionada = None
                    elif peca_casa is not None and peca_casa[0] == estado.turno:
                        estado.selecionada = (r_alvo, c_alvo)
                    elif movimento_valido(estado.board, r1, c1, r_alvo, c_alvo):
                        aplicar_lance(estado, r1, c1, r_alvo, c_alvo)
                        if estado.modo == "Bot Gato" and estado.turno == "b" and not estado.fim_de_jogo:
                            executar_lance_bot_gato(estado)
                    else:
                        estado.ultimo_lance = "Movimento inválido para essa peça!"
            st.rerun()

# Tela de Fim de Jogo + Botão de Reiniciar
if estado.fim_de_jogo:
    st.error(
        f"**Fim de jogo!** Vencedor: **{estado.vencedor}** — "
        f"Placar final: Brancas **{estado.pts_w}** x **{estado.pts_b}** Pretas"
    )
    if st.button("🔄 Reiniciar Jogo", use_container_width=True, type="primary"):
        reiniciar_partida(manter_config=True)
        st.rerun()
