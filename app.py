import base64
import io
import os
import random
import time
from dataclasses import dataclass, field

from PIL import Image
import pygame
import streamlit as st
import streamlit.components.v1 as components

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

st.set_page_config(page_title="Xadrez do Gato — Sahur, Amora e Romeu", page_icon="♟️", layout="centered")

BOARD_SIZE = 480
CELL = BOARD_SIZE // 8
HUD_H = 56
STATE_KEY = "xadrez_gato_v3"

SKINS_GATO = [
    {
        "id": "sahur",
        "nome": "Sahur (Gato Laranja)",
        "corpo": (245, 145, 45),
        "sombra": (195, 95, 20),
        "orelha": (255, 178, 95),
    },
    {
        "id": "amora",
        "nome": "Amora (Gata Preta e Laranja)",
        "corpo": (248, 248, 250),
        "sombra": (32, 32, 38),
        "orelha": (240, 130, 38),
    },
    {
        "id": "romeu",
        "nome": "Romeu (Gatinho Branco)",
        "corpo": (250, 252, 255),
        "sombra": (198, 208, 222),
        "orelha": (255, 182, 198),
    },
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

TEMAS_GERAIS = {
    "1 - Universo": {
        "bg": (14, 18, 44),
        "clara": (195, 208, 255),
        "escura": (58, 66, 128),
        "destaque": (120, 220, 255),
    },
    "2 - Doceria": {
        "bg": (255, 222, 236),
        "clara": (255, 246, 250),
        "escura": (235, 135, 175),
        "destaque": (255, 195, 65),
    },
    "3 - Fazenda": {
        "bg": (122, 196, 112),
        "clara": (244, 232, 196),
        "escura": (118, 168, 78),
        "destaque": (255, 215, 70),
    },
    "4 - Rick and Morty": {
        "bg": (18, 46, 42),
        "clara": (182, 245, 175),
        "escura": (38, 108, 78),
        "destaque": (125, 255, 78),
    },
}

PALETAS_TABULEIRO = {
    "Padrão do Tema": None,
    "Clássico Madeira": ((238, 214, 175), (150, 98, 56), (255, 225, 80)),
    "Esmeralda": ((236, 245, 238), (62, 148, 96), (255, 235, 90)),
    "Galáxia": ((205, 212, 255), (64, 52, 130), (110, 245, 255)),
}

ESTILOS_PECAS = ["Clássico Xadrez", "Alto Contraste", "Pastel Real"]

VALOR_PECA = {"P": 1, "N": 3, "B": 3, "R": 5, "Q": 9, "K": 100}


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
    modo: str = "Bot Gato"
    tema_fundo: str = "1 - Universo"
    tema_tabuleiro: str = "Padrão do Tema"
    estilo_pecas: str = "Clássico Xadrez"
    skin_idx: int = 0
    acessorio_idx: int = 0
    musica_ativa: bool = True
    turno: str = "w"
    board: list[list[tuple[str, str] | None]] = field(default_factory=tabuleiro_inicial)
    selecionada: tuple[int, int] | None = None
    ultimo_lance: str = "Toque em uma peça e depois na casa de destino."
    vencedor: str | None = None
    fim_de_jogo: bool = False
    pts_w: int = 0
    pts_b: int = 0


def obter_estado() -> JogoXadrezState:
    if STATE_KEY not in st.session_state:
        st.session_state[STATE_KEY] = JogoXadrezState()
    return st.session_state[STATE_KEY]


def reiniciar_partida(manter_config: bool = True) -> None:
    atual = obter_estado()
    st.session_state[STATE_KEY] = JogoXadrezState(
        modo=atual.modo if manter_config else "Bot Gato",
        tema_fundo=atual.tema_fundo if manter_config else "1 - Universo",
        tema_tabuleiro=atual.tema_tabuleiro if manter_config else "Padrão do Tema",
        estilo_pecas=atual.estilo_pecas if manter_config else "Clássico Xadrez",
        skin_idx=atual.skin_idx if manter_config else 0,
        acessorio_idx=atual.acessorio_idx if manter_config else 0,
        musica_ativa=atual.musica_ativa if manter_config else True,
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
    dr = r2 - r1
    dc = c2 - c1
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
        if dc == 0 and dr == direcao and alvo is None:
            return True
        if dc == 0 and r1 == start_row and dr == 2 * direcao and alvo is None:
            if board[r1 + direcao][c1] is None:
                return True
        if adc == 1 and dr == direcao and alvo is not None and alvo[0] != cor:
            return True
        return False

    if tipo == "R":
        return (dr == 0 or dc == 0) and caminho_livre(board, r1, c1, r2, c2)

    if tipo == "B":
        return adr == adc and caminho_livre(board, r1, c1, r2, c2)

    if tipo == "N":
        return (adr == 2 and adc == 1) or (adr == 1 and adc == 2)

    if tipo == "Q":
        return (dr == 0 or dc == 0 or adr == adc) and caminho_livre(board, r1, c1, r2, c2)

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
        _, cap_tipo = capturada
        pts = VALOR_PECA.get(cap_tipo, 1)
        if cor == "w":
            estado.pts_w += pts
        else:
            estado.pts_b += pts

    novo_tipo = tipo
    if tipo == "P" and ((cor == "w" and r2 == 0) or (cor == "b" and r2 == 7)):
        novo_tipo = "Q"

    estado.board[r2][c2] = (cor, novo_tipo)
    estado.board[r1][c1] = None
    estado.selecionada = None

    cols_letras = "abcdefgh"
    origem_txt = f"{cols_letras[c1]}{8 - r1}"
    destino_txt = f"{cols_letras[c2]}{8 - r2}"
    skin_nome = SKINS_GATO[estado.skin_idx % len(SKINS_GATO)]["nome"].split(" ")[0]
    quem = "Brancas" if cor == "w" else (f"Bot {skin_nome}" if estado.modo == "Bot Gato" else "Pretas")
    estado.ultimo_lance = f"{quem}: {novo_tipo} {origem_txt} → {destino_txt}"

    if capturada is not None and capturada[1] == "K":
        estado.fim_de_jogo = True
        estado.vencedor = quem
        return

    prox_turno = "b" if cor == "w" else "w"
    if not listar_lances_validos(estado.board, prox_turno):
        estado.fim_de_jogo = True
        estado.vencedor = quem
        estado.ultimo_lance += f" — Xeque-mate! Vitória de {quem}."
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


def ao_tocar_casa(estado: JogoXadrezState, r_alvo: int, c_alvo: int) -> None:
    if estado.fim_de_jogo or not dentro_tabuleiro(r_alvo, c_alvo):
        return
    pode_jogar = (
        estado.modo in ("Outra pessoa", "Sozinha")
        or (estado.modo == "Bot Gato" and estado.turno == "w")
    )
    if not pode_jogar:
        return

    letras_col = "abcdefgh"
    nums_lin = "87654321"
    coord_txt = f"{letras_col[c_alvo]}{nums_lin[r_alvo]}"
    peca_casa = estado.board[r_alvo][c_alvo]

    if estado.selecionada is None:
        if peca_casa is not None and peca_casa[0] == estado.turno:
            estado.selecionada = (r_alvo, c_alvo)
            estado.ultimo_lance = f"Peça selecionada em {coord_txt}. Toque na casa de destino."
        else:
            estado.ultimo_lance = f"Toque em uma peça das {'Brancas' if estado.turno == 'w' else 'Pretas'}."
    else:
        r1, c1 = estado.selecionada
        if (r1, c1) == (r_alvo, c_alvo):
            estado.selecionada = None
            estado.ultimo_lance = f"Seleção em {coord_txt} cancelada."
        elif peca_casa is not None and peca_casa[0] == estado.turno:
            estado.selecionada = (r_alvo, c_alvo)
            estado.ultimo_lance = f"Nova peça selecionada em {coord_txt}."
        elif movimento_valido(estado.board, r1, c1, r_alvo, c_alvo):
            aplicar_lance(estado, r1, c1, r_alvo, c_alvo)
            if estado.modo == "Bot Gato" and estado.turno == "b" and not estado.fim_de_jogo:
                executar_lance_bot_gato(estado)
        else:
            estado.ultimo_lance = f"Movimento inválido para {coord_txt}!"


def ponte_audio_e_teclado(musica_ativa: bool) -> None:
    components.html(
        f"""
        <script>
        (function() {{
            const parentWin = window.parent;
            const ativa = {str(musica_ativa).lower()};

            if (!parentWin.__xadrezGatoAudioV3) {{
                const AudioCtx = parentWin.AudioContext || parentWin.webkitAudioContext;
                if (AudioCtx) {{
                    const ctx = new AudioCtx();
                    const notas = [
                        523, 659, 784, 659, 880, 784, 659, 587,
                        523, 587, 659, 784, 659, 587, 523, 392
                    ];
                    let idx = 0;
                    const timer = setInterval(() => {{
                        if (!parentWin.__xadrezGatoAudioV3 || !parentWin.__xadrezGatoAudioV3.ativa) return;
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
                    parentWin.__xadrezGatoAudioV3 = {{ ctx, timer, ativa }};
                }}
            }} else {{
                parentWin.__xadrezGatoAudioV3.ativa = ativa;
            }}

            if (!parentWin.__xadrezGatoKeyBoundV3) {{
                parentWin.__xadrezGatoKeyBoundV3 = true;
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


def processar_eventos_query(estado: JogoXadrezState) -> None:
    mudou = False
    raw_tecla = st.query_params.get("tecla")
    if raw_tecla:
        parte = str(raw_tecla).split("_")[0].lower()
        if parte == "a":
            estado.skin_idx = (estado.skin_idx + 1) % len(SKINS_GATO)
            mudou = True
        elif parte == "b":
            estado.acessorio_idx = (estado.acessorio_idx + 1) % len(ACESSORIOS_GATO)
            mudou = True
        elif parte in ("arrowup", "arrowdown", "arrowleft", "arrowright"):
            estado.skin_idx = (estado.skin_idx + 1) % len(SKINS_GATO)
            mudou = True

    raw_casa = st.query_params.get("casa")
    if raw_casa:
        partes = str(raw_casa).split("_")
        if len(partes) >= 2 and partes[0].isdigit() and partes[1].isdigit():
            ao_tocar_casa(estado, int(partes[0]), int(partes[1]))
            mudou = True

    if mudou:
        st.query_params.clear()


def desenhar_bot_gato(surf: pygame.Surface, estado: JogoXadrezState, x: int, y: int) -> None:
    skin = SKINS_GATO[estado.skin_idx % len(SKINS_GATO)]
    acc = ACESSORIOS_GATO[estado.acessorio_idx % len(ACESSORIOS_GATO)]
    corpo = skin["corpo"]
    sombra = skin["sombra"]
    orelha = skin["orelha"]

    pygame.draw.ellipse(surf, corpo, (x - 18, y - 12, 36, 26))
    if skin["id"] == "amora":
        pygame.draw.ellipse(surf, sombra, (x - 14, y - 10, 14, 12))
        pygame.draw.ellipse(surf, orelha, (x + 2, y - 4, 12, 11))

    if acc == "roupinha_fofa":
        pygame.draw.rect(surf, (235, 65, 110), (x - 14, y - 6, 28, 16), border_radius=6)
    elif acc == "roupinha_listrada":
        pygame.draw.rect(surf, (60, 130, 240), (x - 14, y - 6, 28, 16), border_radius=6)
        pygame.draw.line(surf, (255, 230, 80), (x - 12, y), (x + 12, y), 2)

    pygame.draw.circle(surf, corpo, (x, y - 16), 14)
    pygame.draw.polygon(surf, orelha, [(x - 11, y - 24), (x - 14, y - 36), (x - 3, y - 28)])
    pygame.draw.polygon(surf, orelha, [(x + 11, y - 24), (x + 14, y - 36), (x + 3, y - 28)])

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


def desenhar_peca_xadrez(
    surf: pygame.Surface,
    cx: int,
    cy: int,
    cor_p: str,
    tipo_p: str,
    estilo_pecas: str,
) -> None:
    if estilo_pecas == "Alto Contraste":
        fill = (255, 255, 255) if cor_p == "w" else (20, 20, 26)
        borda = (10, 10, 14) if cor_p == "w" else (255, 255, 255)
    elif estilo_pecas == "Pastel Real":
        fill = (255, 242, 248) if cor_p == "w" else (118, 68, 142)
        borda = (95, 50, 115) if cor_p == "w" else (255, 235, 245)
    else:
        fill = (252, 250, 242) if cor_p == "w" else (36, 36, 44)
        borda = (24, 24, 30) if cor_p == "w" else (245, 242, 232)

    # Base da peça
    pygame.draw.rect(surf, fill, (cx - 16, cy + 12, 32, 7), border_radius=3)
    pygame.draw.rect(surf, borda, (cx - 16, cy + 12, 32, 7), width=2, border_radius=3)

    if tipo_p == "P":  # Peão
        pygame.draw.polygon(surf, fill, [(cx - 10, cy + 12), (cx - 5, cy - 1), (cx + 5, cy - 1), (cx + 10, cy + 12)])
        pygame.draw.polygon(surf, borda, [(cx - 10, cy + 12), (cx - 5, cy - 1), (cx + 5, cy - 1), (cx + 10, cy + 12)], 2)
        pygame.draw.circle(surf, fill, (cx, cy - 7), 7)
        pygame.draw.circle(surf, borda, (cx, cy - 7), 7, 2)

    elif tipo_p == "R":  # Torre
        pygame.draw.rect(surf, fill, (cx - 12, cy - 8, 24, 20), border_radius=2)
        pygame.draw.rect(surf, borda, (cx - 12, cy - 8, 24, 20), width=2, border_radius=2)
        for mx in (cx - 13, cx - 3, cx + 7):
            pygame.draw.rect(surf, fill, (mx, cy - 15, 6, 7))
            pygame.draw.rect(surf, borda, (mx, cy - 15, 6, 7), width=2)

    elif tipo_p == "N":  # Cavalo
        pts = [
            (cx - 11, cy + 12),
            (cx - 10, cy - 4),
            (cx - 2, cy - 16),
            (cx + 9, cy - 12),
            (cx + 12, cy - 4),
            (cx + 5, cy + 1),
            (cx + 9, cy + 12),
        ]
        pygame.draw.polygon(surf, fill, pts)
        pygame.draw.polygon(surf, borda, pts, 2)
        pygame.draw.circle(surf, borda, (cx + 3, cy - 10), 2)

    elif tipo_p == "B":  # Bispo
        pygame.draw.polygon(surf, fill, [(cx - 11, cy + 12), (cx - 7, cy - 10), (cx, cy - 18), (cx + 7, cy - 10), (cx + 11, cy + 12)])
        pygame.draw.polygon(surf, borda, [(cx - 11, cy + 12), (cx - 7, cy - 10), (cx, cy - 18), (cx + 7, cy - 10), (cx + 11, cy + 12)], 2)
        pygame.draw.circle(surf, fill, (cx, cy - 20), 3)
        pygame.draw.circle(surf, borda, (cx, cy - 20), 3, 2)

    elif tipo_p == "Q":  # Rainha
        pts = [
            (cx - 13, cy + 12),
            (cx - 15, cy - 12),
            (cx - 7, cy - 4),
            (cx, cy - 18),
            (cx + 7, cy - 4),
            (cx + 15, cy - 12),
            (cx + 13, cy + 12),
        ]
        pygame.draw.polygon(surf, fill, pts)
        pygame.draw.polygon(surf, borda, pts, 2)
        pygame.draw.circle(surf, borda, (cx, cy - 20), 3)

    elif tipo_p == "K":  # Rei
        pygame.draw.polygon(surf, fill, [(cx - 12, cy + 12), (cx - 9, cy - 11), (cx + 9, cy - 11), (cx + 12, cy + 12)])
        pygame.draw.polygon(surf, borda, [(cx - 12, cy + 12), (cx - 9, cy - 11), (cx + 9, cy - 11), (cx + 12, cy + 12)], 2)
        pygame.draw.line(surf, borda, (cx, cy - 22), (cx, cy - 11), 3)
        pygame.draw.line(surf, borda, (cx - 5, cy - 17), (cx + 5, cy - 17), 3)


def desenhar_cenario_fundo(surf: pygame.Surface, tema_fundo: str, t: float) -> None:
    info = TEMAS_GERAIS.get(tema_fundo, TEMAS_GERAIS["1 - Universo"])
    surf.fill(info["bg"])
    if "Universo" in tema_fundo:
        rng = random.Random(11)
        for _ in range(40):
            sx = rng.randint(0, BOARD_SIZE - 1)
            sy = rng.randint(0, BOARD_SIZE + HUD_H - 1)
            pygame.draw.circle(surf, (200, 220, 255), (sx, sy), 1)
    elif "Doceria" in tema_fundo:
        for i in range(6):
            cx = (i * 90 + int(t * 15)) % BOARD_SIZE
            pygame.draw.circle(surf, (255, 175, 205), (cx, 75 + (i % 3) * 140), 12)
    elif "Fazenda" in tema_fundo:
        pygame.draw.rect(surf, (82, 162, 64), (0, BOARD_SIZE + HUD_H - 22, BOARD_SIZE, 22))
    elif "Rick and Morty" in tema_fundo:
        pygame.draw.circle(surf, (80, 240, 90), (BOARD_SIZE - 42, 85), 22, 3)


def obter_cores_tabuleiro(estado: JogoXadrezState) -> tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]:
    override = PALETAS_TABULEIRO.get(estado.tema_tabuleiro)
    if override is not None:
        return override
    tema = TEMAS_GERAIS.get(estado.tema_fundo, TEMAS_GERAIS["1 - Universo"])
    return tema["clara"], tema["escura"], tema["destaque"]


def renderizar_imagem_jogo(estado: JogoXadrezState) -> Image.Image:
    pygame.init()
    total_h = BOARD_SIZE + HUD_H
    surf = pygame.Surface((BOARD_SIZE, total_h))
    desenhar_cenario_fundo(surf, estado.tema_fundo, time.time())

    clara, escura, destaque = obter_cores_tabuleiro(estado)
    fonte_hud = pygame.font.SysFont(None, 22)

    pygame.draw.rect(surf, (18, 22, 34), (0, 0, BOARD_SIZE, HUD_H))
    desenhar_bot_gato(surf, estado, 28, 42)
    skin_curto = SKINS_GATO[estado.skin_idx % len(SKINS_GATO)]["nome"].split(" ")[0]
    txt_placar = fonte_hud.render(
        f"Bot: {skin_curto} | Pts W: {estado.pts_w} | Pts B: {estado.pts_b} | Turno: {'Brancas' if estado.turno == 'w' else 'Pretas'}",
        True,
        (255, 255, 255),
    )
    surf.blit(txt_placar, (56, 19))

    for r in range(8):
        for c in range(8):
            x = c * CELL
            y = HUD_H + r * CELL
            cor_casa = clara if (r + c) % 2 == 0 else escura
            pygame.draw.rect(surf, cor_casa, (x, y, CELL, CELL))

            if estado.selecionada == (r, c):
                pygame.draw.rect(surf, destaque, (x + 2, y + 2, CELL - 4, CELL - 4), width=4)
            elif estado.selecionada is not None:
                sr, sc = estado.selecionada
                if movimento_valido(estado.board, sr, sc, r, c):
                    pygame.draw.circle(surf, destaque, (x + CELL // 2, y + CELL // 2), 8)

            peca = estado.board[r][c]
            if peca is not None:
                cor_p, tipo_p = peca
                desenhar_peca_xadrez(surf, x + CELL // 2, y + CELL // 2, cor_p, tipo_p, estado.estilo_pecas)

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


def renderizar_tabuleiro_tocavel(img: Image.Image) -> None:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    components.html(
        f"""
        <div style="display:flex;justify-content:center;width:100%;">
          <img id="boardImg" src="data:image/png;base64,{b64}"
               style="width:100%;max-width:{BOARD_SIZE}px;aspect-ratio:{BOARD_SIZE}/{BOARD_SIZE + HUD_H};cursor:pointer;border-radius:10px;touch-action:manipulation;" />
        </div>
        <script>
        (function() {{
            const img = document.getElementById('boardImg');
            if (!img) return;
            img.addEventListener('click', (e) => {{
                const rect = img.getBoundingClientRect();
                const scaleX = {BOARD_SIZE} / rect.width;
                const scaleY = {BOARD_SIZE + HUD_H} / rect.height;
                const x = (e.clientX - rect.left) * scaleX;
                const y = (e.clientY - rect.top) * scaleY;
                if (y < {HUD_H}) return;
                const col = Math.floor(x / {CELL});
                const row = Math.floor((y - {HUD_H}) / {CELL});
                if (row >= 0 && row < 8 && col >= 0 && col < 8) {{
                    const url = new URL(window.parent.location.href);
                    url.searchParams.set('casa', row + '_' + col + '_' + Date.now());
                    window.parent.history.replaceState({{}}, '', url.toString());
                }}
            }});
        }})();
        </script>
        """,
        height=560,
    )


# --- INTERFACE STREAMLIT ---
estado = obter_estado()
processar_eventos_query(estado)
ponte_audio_e_teclado(estado.musica_ativa)

st.title("♟️ Xadrez do Gato")

c1, c2 = st.columns(2)
with c1:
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

with c2:
    novo_tema_fundo = st.selectbox(
        "Tema de fundo",
        list(TEMAS_GERAIS.keys()),
        index=list(TEMAS_GERAIS.keys()).index(estado.tema_fundo),
    )
    if novo_tema_fundo != estado.tema_fundo:
        estado.tema_fundo = novo_tema_fundo
        st.rerun()

c3, c4 = st.columns(2)
with c3:
    novo_tema_tab = st.selectbox(
        "Tema do tabuleiro",
        list(PALETAS_TABULEIRO.keys()),
        index=list(PALETAS_TABULEIRO.keys()).index(estado.tema_tabuleiro),
    )
    if novo_tema_tab != estado.tema_tabuleiro:
        estado.tema_tabuleiro = novo_tema_tab
        st.rerun()

with c4:
    novo_estilo = st.selectbox(
        "Estilo das peças",
        ESTILOS_PECAS,
        index=ESTILOS_PECAS.index(estado.estilo_pecas),
    )
    if novo_estilo != estado.estilo_pecas:
        estado.estilo_pecas = novo_estilo
        st.rerun()

ca, cb, csom = st.columns(3)
with ca:
    if st.button("🎨 [A] Skin Gato", use_container_width=True):
        estado.skin_idx = (estado.skin_idx + 1) % len(SKINS_GATO)
        st.rerun()
with cb:
    if st.button("🎀 [B] Acessório", use_container_width=True):
        estado.acessorio_idx = (estado.acessorio_idx + 1) % len(ACESSORIOS_GATO)
        st.rerun()
with csom:
    rotulo_som = "🔊 Música: ON" if estado.musica_ativa else "🔇 Música: OFF"
    if st.button(rotulo_som, use_container_width=True):
        estado.musica_ativa = not estado.musica_ativa
        st.rerun()

skin_nome = SKINS_GATO[estado.skin_idx % len(SKINS_GATO)]["nome"]
acc_nome = ACESSORIOS_GATO[estado.acessorio_idx % len(ACESSORIOS_GATO)]
st.caption(
    f"Skin: **{skin_nome}** | Acessório: **{acc_nome}** | "
    f"Placar: **Brancas {estado.pts_w}** x **{estado.pts_b} Pretas** | {estado.ultimo_lance}"
)

img_jogo = renderizar_imagem_jogo(estado)
renderizar_tabuleiro_tocavel(img_jogo)

if estado.fim_de_jogo:
    st.error(
        f"**Fim de jogo!** Vencedor: **{estado.vencedor}** — "
        f"Placar final: Brancas **{estado.pts_w}** x **{estado.pts_b}** Pretas"
    )
    if st.button("🔄 Reiniciar Jogo", use_container_width=True, type="primary"):
        reiniciar_partida(manter_config=True)
        st.rerun()
