import base64
import io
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

st.set_page_config(
    page_title="Xadrez 3D do Gato — Sahur, Amora e Romeu",
    page_icon="♟️",
    layout="centered",
)

CANVAS_W = 520
CANVAS_H = 560
HUD_H = 74
STATE_KEY = "xadrez_3d_gato_v1"

SKINS_GATO = [
    {
        "id": "sahur",
        "nome": "Sahur (Gato Laranja)",
        "corpo": (245, 145, 45),
        "sombra": (185, 88, 16),
        "orelha": (255, 182, 102),
    },
    {
        "id": "amora",
        "nome": "Amora (Gata Preta e Laranja)",
        "corpo": (248, 248, 250),
        "sombra": (28, 28, 36),
        "orelha": (240, 130, 38),
    },
    {
        "id": "romeu",
        "nome": "Romeu (Gatinho Branco)",
        "corpo": (252, 253, 255),
        "sombra": (195, 206, 222),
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
        "bg": (12, 16, 40),
        "clara": (192, 208, 255),
        "escura": (56, 66, 128),
        "destaque": (120, 225, 255),
    },
    "2 - Doceria": {
        "bg": (255, 220, 236),
        "clara": (255, 248, 252),
        "escura": (232, 130, 172),
        "destaque": (255, 195, 55),
    },
    "3 - Fazenda": {
        "bg": (118, 194, 108),
        "clara": (246, 234, 198),
        "escura": (112, 164, 72),
        "destaque": (255, 215, 65),
    },
    "4 - Rick and Morty": {
        "bg": (16, 44, 40),
        "clara": (182, 248, 176),
        "escura": (34, 104, 74),
        "destaque": (125, 255, 78),
    },
}

PALETAS_TABULEIRO = {
    "Padrão do Tema": None,
    "Madeira 3D Clássica": ((240, 214, 172), (146, 94, 52), (255, 224, 75)),
    "Esmeralda 3D": ((236, 246, 238), (58, 145, 92), (255, 235, 85)),
    "Galáxia 3D": ((206, 214, 255), (60, 48, 128), (110, 245, 255)),
}

ESTILOS_PECAS = ["Clássico 3D", "Marfim & Obsidiana", "Pastel Real 3D"]

VALOR_PECA = {"P": 1, "N": 3, "B": 3, "R": 5, "Q": 9, "K": 100}
NOME_PECA = {
    "P": "Peão",
    "R": "Torre",
    "N": "Cavalo",
    "B": "Bispo",
    "Q": "Rainha",
    "K": "Rei",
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
class JogoXadrez3DState:
    modo: str = "Bot Gato"  # Bot Gato | Outra pessoa | Sozinha
    tema_fundo: str = "1 - Universo"
    tema_tabuleiro: str = "Padrão do Tema"
    estilo_pecas: str = "Clássico 3D"
    skin_idx: int = 0
    acessorio_idx: int = 0
    musica_ativa: bool = True
    turno: str = "w"
    board: list[list[tuple[str, str] | None]] = field(default_factory=tabuleiro_inicial)
    selecionada: tuple[int, int] | None = None
    fala_gato: str = "Miau! Sou o Sahur. Toque em uma peça e depois na casa de destino!"
    ultimo_lance: str = "Partida iniciada — vez das Brancas."
    vencedor: str | None = None
    fim_de_jogo: bool = False
    pts_w: int = 0
    pts_b: int = 0


def obter_estado() -> JogoXadrez3DState:
    if STATE_KEY not in st.session_state:
        st.session_state[STATE_KEY] = JogoXadrez3DState()
    return st.session_state[STATE_KEY]


def nome_curto_gato(estado: JogoXadrez3DState) -> str:
    return SKINS_GATO[estado.skin_idx % len(SKINS_GATO)]["nome"].split(" ")[0]


def reiniciar_partida(manter_config: bool = True) -> None:
    atual = obter_estado()
    novo = JogoXadrez3DState(
        modo=atual.modo if manter_config else "Bot Gato",
        tema_fundo=atual.tema_fundo if manter_config else "1 - Universo",
        tema_tabuleiro=atual.tema_tabuleiro if manter_config else "Padrão do Tema",
        estilo_pecas=atual.estilo_pecas if manter_config else "Clássico 3D",
        skin_idx=atual.skin_idx if manter_config else 0,
        acessorio_idx=atual.acessorio_idx if manter_config else 0,
        musica_ativa=atual.musica_ativa if manter_config else True,
        turno="w",
        board=tabuleiro_inicial(),
        selecionada=None,
        vencedor=None,
        fim_de_jogo=False,
        pts_w=0,
        pts_b=0,
    )
    gato_nome = SKINS_GATO[novo.skin_idx % len(SKINS_GATO)]["nome"].split(" ")[0]
    novo.fala_gato = f"Miau! Sou {gato_nome}. Tabuleiro 3D pronto — vez das Brancas!"
    novo.ultimo_lance = "Nova partida iniciada — vez das Brancas."
    st.session_state[STATE_KEY] = novo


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


def explicar_movimento(
    board: list[list[tuple[str, str] | None]], r1: int, c1: int, r2: int, c2: int
) -> tuple[bool, str]:
    if not dentro_tabuleiro(r1, c1) or not dentro_tabuleiro(r2, c2):
        return False, "Essa posição fica fora do tabuleiro."
    if (r1, c1) == (r2, c2):
        return False, "Você clicou na mesma casa! Escolha outra casa para mover."

    peca = board[r1][c1]
    if peca is None:
        return False, "Não há nenhuma peça nessa casa de origem."

    cor, tipo = peca
    nome_p = NOME_PECA.get(tipo, tipo)
    alvo = board[r2][c2]
    if alvo is not None and alvo[0] == cor:
        return False, f"Erro: o {nome_p} não pode capturar uma peça da mesma cor!"

    dr = r2 - r1
    dc = c2 - c1
    adr = abs(dr)
    adc = abs(dc)

    if tipo == "P":
        direcao = -1 if cor == "w" else 1
        start_row = 6 if cor == "w" else 1
        if dc == 0 and dr == direcao and alvo is None:
            return True, ""
        if dc == 0 and r1 == start_row and dr == 2 * direcao and alvo is None:
            if board[r1 + direcao][c1] is None:
                return True, ""
            return False, "Erro: o Peão não pode pular outra peça no avanço duplo."
        if adc == 1 and dr == direcao and alvo is not None and alvo[0] != cor:
            return True, ""
        return False, "Erro: o Peão anda 1 casa à frente (ou 2 no início) e captura apenas 1 casa na diagonal."

    if tipo == "R":
        if dr == 0 or dc == 0:
            if caminho_livre(board, r1, c1, r2, c2):
                return True, ""
            return False, "Erro: há outra peça bloqueando o caminho da Torre!"
        return False, "Erro: a Torre se move apenas em linha reta (horizontal ou vertical)."

    if tipo == "B":
        if adr == adc:
            if caminho_livre(board, r1, c1, r2, c2):
                return True, ""
            return False, "Erro: há outra peça bloqueando a diagonal do Bispo!"
        return False, "Erro: o Bispo se move apenas nas diagonais."

    if tipo == "N":
        if (adr == 2 and adc == 1) or (adr == 1 and adc == 2):
            return True, ""
        return False, "Erro: o Cavalo move-se sempre em formato de 'L' (2 casas em um eixo e 1 no outro)."

    if tipo == "Q":
        if dr == 0 or dc == 0 or adr == adc:
            if caminho_livre(board, r1, c1, r2, c2):
                return True, ""
            return False, "Erro: há uma peça bloqueando o caminho da Rainha!"
        return False, "Erro: a Rainha move-se em linha reta ou diagonal."

    if tipo == "K":
        if adr <= 1 and adc <= 1:
            return True, ""
        return False, "Erro: o Rei move-se apenas 1 casa em qualquer direção."

    return False, "Erro: movimento inválido."


def movimento_valido(board: list[list[tuple[str, str] | None]], r1: int, c1: int, r2: int, c2: int) -> bool:
    ok, _ = explicar_movimento(board, r1, c1, r2, c2)
    return ok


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


def aplicar_lance(estado: JogoXadrez3DState, r1: int, c1: int, r2: int, c2: int) -> None:
    peca = estado.board[r1][c1]
    if peca is None:
        return
    cor, tipo = peca
    capturada = estado.board[r2][c2]
    gato_nome = nome_curto_gato(estado)

    if capturada is not None:
        _, cap_tipo = capturada
        pts = VALOR_PECA.get(cap_tipo, 1)
        if cor == "w":
            estado.pts_w += pts
        else:
            estado.pts_b += pts

    novo_tipo = tipo
    promoveu = False
    if tipo == "P" and ((cor == "w" and r2 == 0) or (cor == "b" and r2 == 7)):
        novo_tipo = "Q"
        promoveu = True

    estado.board[r2][c2] = (cor, novo_tipo)
    estado.board[r1][c1] = None
    estado.selecionada = None

    cols_letras = "abcdefgh"
    origem_txt = f"{cols_letras[c1]}{8 - r1}"
    destino_txt = f"{cols_letras[c2]}{8 - r2}"
    quem = "Brancas" if cor == "w" else (f"Bot {gato_nome}" if estado.modo == "Bot Gato" else "Pretas")
    estado.ultimo_lance = f"{quem}: {NOME_PECA[novo_tipo]} {origem_txt} → {destino_txt}"

    if capturada is not None and capturada[1] == "K":
        estado.fim_de_jogo = True
        estado.vencedor = quem
        estado.fala_gato = f"Xeque-mate! {quem} capturou o Rei e venceu a partida!"
        return

    prox_turno = "b" if cor == "w" else "w"
    if not listar_lances_validos(estado.board, prox_turno):
        estado.fim_de_jogo = True
        estado.vencedor = quem
        estado.ultimo_lance += f" — Vitória de {quem}!"
        estado.fala_gato = f"Fim de jogo! {quem} venceu sem deixar lances para o adversário!"
        return

    estado.turno = prox_turno
    if promoveu:
        estado.fala_gato = f"Boa! O Peão chegou ao fim e virou Rainha em {destino_txt}!"
    elif capturada is not None:
        estado.fala_gato = f"Boa jogada! {NOME_PECA[cap_tipo]} capturado em {destino_txt}."
    else:
        prox_txt = "Brancas" if prox_turno == "w" else ("mim (Bot)" if estado.modo == "Bot Gato" else "Pretas")
        estado.fala_gato = f"{NOME_PECA[novo_tipo]} movido para {destino_txt}. Agora é a vez das {prox_txt}."


def executar_lance_bot_gato(estado: JogoXadrez3DState) -> None:
    if estado.fim_de_jogo or estado.modo != "Bot Gato" or estado.turno != "b":
        return
    lances = listar_lances_validos(estado.board, "b")
    if not lances:
        estado.fim_de_jogo = True
        estado.vencedor = "Brancas"
        estado.fala_gato = "Miau! Não tenho mais lances válidos — parabéns, você venceu!"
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


def ao_tocar_casa(estado: JogoXadrez3DState, r_alvo: int, c_alvo: int) -> None:
    if estado.fim_de_jogo or not dentro_tabuleiro(r_alvo, c_alvo):
        return
    pode_jogar = (
        estado.modo in ("Outra pessoa", "Sozinha")
        or (estado.modo == "Bot Gato" and estado.turno == "w")
    )
    if not pode_jogar:
        estado.fala_gato = "Aguarde a minha jogada como Bot Gato!"
        return

    letras_col = "abcdefgh"
    nums_lin = "87654321"
    coord_txt = f"{letras_col[c_alvo]}{nums_lin[r_alvo]}"
    peca_casa = estado.board[r_alvo][c_alvo]
    turno_nome = "Brancas" if estado.turno == "w" else "Pretas"

    if estado.selecionada is None:
        if peca_casa is not None and peca_casa[0] == estado.turno:
            estado.selecionada = (r_alvo, c_alvo)
            estado.fala_gato = (
                f"{NOME_PECA[peca_casa[1]]} selecionado em {coord_txt}. "
                "Agora toque na casa onde deseja posicionar a peça!"
            )
        elif peca_casa is not None:
            estado.fala_gato = f"Erro: agora é a vez das {turno_nome}! Escolha uma peça das {turno_nome}."
        else:
            estado.fala_gato = f"A casa {coord_txt} está vazia. Toque primeiro em uma peça das {turno_nome}."
    else:
        r1, c1 = estado.selecionada
        if (r1, c1) == (r_alvo, c_alvo):
            estado.selecionada = None
            estado.fala_gato = f"Seleção de {coord_txt} desmarcada. Escolha outra peça."
        elif peca_casa is not None and peca_casa[0] == estado.turno:
            estado.selecionada = (r_alvo, c_alvo)
            estado.fala_gato = f"Trocamos para {NOME_PECA[peca_casa[1]]} em {coord_txt}. Toque no destino!"
        else:
            ok, motivo = explicar_movimento(estado.board, r1, c1, r_alvo, c_alvo)
            if ok:
                aplicar_lance(estado, r1, c1, r_alvo, c_alvo)
                if estado.modo == "Bot Gato" and estado.turno == "b" and not estado.fim_de_jogo:
                    executar_lance_bot_gato(estado)
            else:
                estado.fala_gato = motivo


def ponte_audio_e_teclado(musica_ativa: bool) -> None:
    components.html(
        f"""
        <script>
        (function() {{
            const parentWin = window.parent;
            const ativa = {str(musica_ativa).lower()};

            if (!parentWin.__xadrez3DGatoAudio) {{
                const AudioCtx = parentWin.AudioContext || parentWin.webkitAudioContext;
                if (AudioCtx) {{
                    const ctx = new AudioCtx();
                    const notas = [
                        523, 659, 784, 659, 880, 784, 659, 587,
                        523, 587, 659, 784, 659, 587, 523, 392
                    ];
                    let idx = 0;
                    const timer = setInterval(() => {{
                        if (!parentWin.__xadrez3DGatoAudio || !parentWin.__xadrez3DGatoAudio.ativa) return;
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
                    parentWin.__xadrez3DGatoAudio = {{ ctx, timer, ativa }};
                }}
            }} else {{
                parentWin.__xadrez3DGatoAudio.ativa = ativa;
            }}

            if (!parentWin.__xadrez3DGatoKeyBound) {{
                parentWin.__xadrez3DGatoKeyBound = true;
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


def processar_eventos_query(estado: JogoXadrez3DState) -> None:
    mudou = False
    raw_tecla = st.query_params.get("tecla")
    if raw_tecla:
        parte = str(raw_tecla).split("_")[0].lower()
        if parte == "a":
            estado.skin_idx = (estado.skin_idx + 1) % len(SKINS_GATO)
            estado.fala_gato = f"Miau! Agora estou com a skin {nome_curto_gato(estado)}!"
            mudou = True
        elif parte == "b":
            estado.acessorio_idx = (estado.acessorio_idx + 1) % len(ACESSORIOS_GATO)
            acc = ACESSORIOS_GATO[estado.acessorio_idx % len(ACESSORIOS_GATO)]
            estado.fala_gato = f"Olha meu novo visual com '{acc}'!"
            mudou = True
        elif parte in ("arrowup", "arrowdown", "arrowleft", "arrowright"):
            estado.skin_idx = (estado.skin_idx + 1) % len(SKINS_GATO)
            estado.fala_gato = f"Mudei para {nome_curto_gato(estado)} usando as setas!"
            mudou = True

    raw_casa = st.query_params.get("casa")
    if raw_casa:
        partes = str(raw_casa).split("_")
        if len(partes) >= 2 and partes[0].isdigit() and partes[1].isdigit():
            ao_tocar_casa(estado, int(partes[0]), int(partes[1]))
            mudou = True

    if mudou:
        st.query_params.clear()


# --- PROJEÇÃO E DESENHO 3D ---
BOARD_AREA_H = CANVAS_H - HUD_H
TILE_W = 54.0
TILE_H = 26.0
TILE_DEPTH = 10.0
ORIGIN_X = CANVAS_W // 2
ORIGIN_Y = HUD_H + 62


def proj_3d(r: float, c: float, z: float = 0.0) -> tuple[int, int]:
    # r e c em [0..8], z positivo sobe na tela (eixo vertical 3D)
    sx = ORIGIN_X + (c - r) * (TILE_W * 0.5)
    sy = ORIGIN_Y + (c + r) * (TILE_H * 0.5) - z
    return int(round(sx)), int(round(sy))


def desenhar_bot_gato_3d(surf: pygame.Surface, estado: JogoXadrez3DState, x: int, y: int) -> None:
    skin = SKINS_GATO[estado.skin_idx % len(SKINS_GATO)]
    acc = ACESSORIOS_GATO[estado.acessorio_idx % len(ACESSORIOS_GATO)]
    corpo = skin["corpo"]
    sombra = skin["sombra"]
    orelha = skin["orelha"]

    # Sombra 3D no chão do HUD
    pygame.draw.ellipse(surf, (8, 10, 18), (x - 20, y + 10, 40, 12))
    # Corpo com volume 3D
    pygame.draw.ellipse(surf, sombra, (x - 18, y - 9, 36, 25))
    pygame.draw.ellipse(surf, corpo, (x - 19, y - 12, 36, 24))
    if skin["id"] == "amora":
        pygame.draw.ellipse(surf, sombra, (x - 14, y - 10, 13, 11))
        pygame.draw.ellipse(surf, orelha, (x + 2, y - 4, 12, 10))

    if acc == "roupinha_fofa":
        pygame.draw.rect(surf, (235, 65, 110), (x - 14, y - 6, 28, 15), border_radius=6)
    elif acc == "roupinha_listrada":
        pygame.draw.rect(surf, (60, 130, 240), (x - 14, y - 6, 28, 15), border_radius=6)
        pygame.draw.line(surf, (255, 230, 80), (x - 12, y), (x + 12, y), 2)

    # Cabeça 3D com destaque de luz
    pygame.draw.circle(surf, sombra, (x + 1, y - 15), 14)
    pygame.draw.circle(surf, corpo, (x, y - 17), 14)
    pygame.draw.polygon(surf, orelha, [(x - 11, y - 25), (x - 14, y - 37), (x - 3, y - 29)])
    pygame.draw.polygon(surf, orelha, [(x + 11, y - 25), (x + 14, y - 37), (x + 3, y - 29)])

    pygame.draw.circle(surf, (20, 20, 25), (x - 5, y - 18), 2)
    pygame.draw.circle(surf, (20, 20, 25), (x + 5, y - 18), 2)

    if acc == "rostinho_fofo":
        pygame.draw.circle(surf, (255, 110, 145), (x - 8, y - 13), 3)
        pygame.draw.circle(surf, (255, 110, 145), (x + 8, y - 13), 3)
    elif acc == "laco_vermelho":
        pygame.draw.polygon(surf, (235, 45, 70), [(x, y - 30), (x - 7, y - 35), (x - 7, y - 25)])
        pygame.draw.polygon(surf, (235, 45, 70), [(x, y - 30), (x + 7, y - 35), (x + 7, y - 25)])
        pygame.draw.circle(surf, (255, 215, 80), (x, y - 30), 3)
    elif acc == "laco_estampado":
        pygame.draw.polygon(surf, (150, 75, 240), [(x, y - 30), (x - 7, y - 35), (x - 7, y - 25)])
        pygame.draw.polygon(surf, (150, 75, 240), [(x, y - 30), (x + 7, y - 35), (x + 7, y - 25)])
        pygame.draw.circle(surf, (80, 245, 205), (x, y - 30), 3)
    elif acc == "bone_azul":
        pygame.draw.rect(surf, (45, 115, 235), (x - 10, y - 33, 20, 7), border_radius=3)
        pygame.draw.line(surf, (45, 115, 235), (x + 5, y - 28), (x + 16, y - 28), 3)


def desenhar_peca_3d(
    surf: pygame.Surface,
    r: int,
    c: int,
    cor_p: str,
    tipo_p: str,
    estilo_pecas: str,
    elevada: bool = False,
) -> None:
    z_base = 8.0 if elevada else 2.0
    cx, cy = proj_3d(r + 0.5, c + 0.5, z_base)
    _, sy_chao = proj_3d(r + 0.5, c + 0.5, 0.0)

    if estilo_pecas == "Marfim & Obsidiana":
        fill = (255, 252, 245) if cor_p == "w" else (24, 24, 32)
        lado = (210, 205, 195) if cor_p == "w" else (12, 12, 18)
        borda = (20, 20, 26) if cor_p == "w" else (245, 242, 235)
    elif estilo_pecas == "Pastel Real 3D":
        fill = (255, 240, 248) if cor_p == "w" else (122, 68, 148)
        lado = (225, 195, 215) if cor_p == "w" else (82, 42, 104)
        borda = (85, 45, 105) if cor_p == "w" else (255, 235, 248)
    else:
        fill = (252, 248, 238) if cor_p == "w" else (38, 40, 52)
        lado = (210, 204, 190) if cor_p == "w" else (20, 22, 30)
        borda = (22, 22, 28) if cor_p == "w" else (245, 242, 232)

    # Sombra projetada no tabuleiro 3D
    pygame.draw.ellipse(surf, (10, 12, 18), (cx - 13, sy_chao - 4, 26, 11))

    # Base cilíndrica 3D
    pygame.draw.ellipse(surf, lado, (cx - 13, cy + 5, 26, 11))
    pygame.draw.ellipse(surf, fill, (cx - 13, cy + 2, 26, 11))
    pygame.draw.ellipse(surf, borda, (cx - 13, cy + 2, 26, 11), 2)

    if tipo_p == "P":  # Peão 3D
        pygame.draw.polygon(surf, fill, [(cx - 8, cy + 6), (cx - 4, cy - 5), (cx + 4, cy - 5), (cx + 8, cy + 6)])
        pygame.draw.polygon(surf, borda, [(cx - 8, cy + 6), (cx - 4, cy - 5), (cx + 4, cy - 5), (cx + 8, cy + 6)], 2)
        pygame.draw.circle(surf, fill, (cx, cy - 10), 6)
        pygame.draw.circle(surf, borda, (cx, cy - 10), 6, 2)

    elif tipo_p == "R":  # Torre 3D
        pygame.draw.rect(surf, lado, (cx - 8, cy - 12, 19, 18), border_radius=2)
        pygame.draw.rect(surf, fill, (cx - 10, cy - 13, 19, 18), border_radius=2)
        pygame.draw.rect(surf, borda, (cx - 10, cy - 13, 19, 18), 2, border_radius=2)
        for mx in (cx - 10, cx - 2, cx + 5):
            pygame.draw.rect(surf, fill, (mx, cy - 19, 4, 6))
            pygame.draw.rect(surf, borda, (mx, cy - 19, 4, 6), 1)

    elif tipo_p == "N":  # Cavalo 3D
        pts = [
            (cx - 9, cy + 6),
            (cx - 8, cy - 8),
            (cx - 1, cy - 19),
            (cx + 9, cy - 15),
            (cx + 11, cy - 8),
            (cx + 4, cy - 4),
            (cx + 8, cy + 6),
        ]
        pygame.draw.polygon(surf, lado, [(px + 2, py + 1) for px, py in pts])
        pygame.draw.polygon(surf, fill, pts)
        pygame.draw.polygon(surf, borda, pts, 2)
        pygame.draw.circle(surf, borda, (cx + 3, cy - 13), 2)

    elif tipo_p == "B":  # Bispo 3D
        pts = [(cx - 9, cy + 6), (cx - 6, cy - 13), (cx, cy - 21), (cx + 6, cy - 13), (cx + 9, cy + 6)]
        pygame.draw.polygon(surf, fill, pts)
        pygame.draw.polygon(surf, borda, pts, 2)
        pygame.draw.circle(surf, fill, (cx, cy - 23), 3)
        pygame.draw.circle(surf, borda, (cx, cy - 23), 3, 2)

    elif tipo_p == "Q":  # Rainha 3D
        pts = [
            (cx - 10, cy + 6),
            (cx - 12, cy - 15),
            (cx - 5, cy - 8),
            (cx, cy - 22),
            (cx + 5, cy - 8),
            (cx + 12, cy - 15),
            (cx + 10, cy + 6),
        ]
        pygame.draw.polygon(surf, fill, pts)
        pygame.draw.polygon(surf, borda, pts, 2)
        pygame.draw.circle(surf, (255, 215, 70), (cx, cy - 24), 3)

    elif tipo_p == "K":  # Rei 3D
        pts = [(cx - 10, cy + 6), (cx - 8, cy - 14), (cx + 8, cy - 14), (cx + 10, cy + 6)]
        pygame.draw.polygon(surf, fill, pts)
        pygame.draw.polygon(surf, borda, pts, 2)
        pygame.draw.line(surf, (255, 215, 70), (cx, cy - 25), (cx, cy - 14), 3)
        pygame.draw.line(surf, (255, 215, 70), (cx - 5, cy - 20), (cx + 5, cy - 20), 3)


def desenhar_cenario_3d(surf: pygame.Surface, tema_fundo: str, t: float) -> None:
    info = TEMAS_GERAIS.get(tema_fundo, TEMAS_GERAIS["1 - Universo"])
    surf.fill(info["bg"])
    if "Universo" in tema_fundo:
        rng = random.Random(19)
        for _ in range(55):
            sx = rng.randint(0, CANVAS_W - 1)
            sy = rng.randint(HUD_H, CANVAS_H - 1)
            brilho = 150 + int(105 * math.sin(t * 2.5 + sx))
            pygame.draw.circle(surf, (brilho, brilho, 255), (sx, sy), rng.choice([1, 2]))
        pygame.draw.circle(surf, (88, 56, 158), (CANVAS_W - 72, HUD_H + 58), 32)
    elif "Doceria" in tema_fundo:
        for i in range(7):
            cx = (i * 85 + int(t * 16)) % CANVAS_W
            pygame.draw.circle(surf, (255, 168, 202), (cx, HUD_H + 35 + (i % 3) * 145), 14)
    elif "Fazenda" in tema_fundo:
        pygame.draw.rect(surf, (78, 165, 62), (0, CANVAS_H - 54, CANVAS_W, 54))
    elif "Rick and Morty" in tema_fundo:
        pygame.draw.circle(surf, (70, 235, 82), (CANVAS_W - 70, HUD_H + 56), 30, 4)
        pygame.draw.circle(surf, (175, 255, 130), (CANVAS_W - 70, HUD_H + 56), 18, 2)


def obter_cores_tabuleiro(estado: JogoXadrez3DState) -> tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]:
    override = PALETAS_TABULEIRO.get(estado.tema_tabuleiro)
    if override is not None:
        return override
    tema = TEMAS_GERAIS.get(estado.tema_fundo, TEMAS_GERAIS["1 - Universo"])
    return tema["clara"], tema["escura"], tema["destaque"]


def renderizar_imagem_3d(estado: JogoXadrez3DState) -> Image.Image:
    pygame.init()
    surf = pygame.Surface((CANVAS_W, CANVAS_H))
    desenhar_cenario_3d(surf, estado.tema_fundo, time.time())

    clara, escura, destaque = obter_cores_tabuleiro(estado)
    fonte_hud = pygame.font.SysFont(None, 22)
    fonte_fala = pygame.font.SysFont(None, 21)

    # HUD Superior com Bot Gato 3D, Placar e Fala
    pygame.draw.rect(surf, (16, 20, 32), (0, 0, CANVAS_W, HUD_H))
    pygame.draw.line(surf, destaque, (0, HUD_H - 2), (CANVAS_W, HUD_H - 2), 2)
    desenhar_bot_gato_3d(surf, estado, 32, 46)

    turno_txt = "Brancas" if estado.turno == "w" else "Pretas"
    txt_placar = fonte_hud.render(
        f"Placar — Brancas: {estado.pts_w} | Pretas: {estado.pts_b} | Turno: {turno_txt}",
        True,
        (255, 255, 255),
    )
    txt_fala = fonte_fala.render(estado.fala_gato[:68], True, destaque)
    surf.blit(txt_placar, (64, 14))
    surf.blit(txt_fala, (64, 42))

    # Base 3D do tabuleiro (bordas frontais/laterais)
    for r in range(8):
        for c in range(8):
            cor_topo = clara if (r + c) % 2 == 0 else escura
            cor_lado = tuple(max(0, ch - 55) for ch in cor_topo)

            p0 = proj_3d(r, c, 0.0)
            p1 = proj_3d(r, c + 1, 0.0)
            p2 = proj_3d(r + 1, c + 1, 0.0)
            p3 = proj_3d(r + 1, c, 0.0)

            # Face lateral 3D nas bordas visíveis (r == 7 ou c == 7)
            if r == 7:
                b2 = (p2[0], p2[1] + int(TILE_DEPTH))
                b3 = (p3[0], p3[1] + int(TILE_DEPTH))
                pygame.draw.polygon(surf, cor_lado, [p3, p2, b2, b3])
            if c == 7:
                b1 = (p1[0], p1[1] + int(TILE_DEPTH))
                b2 = (p2[0], p2[1] + int(TILE_DEPTH))
                pygame.draw.polygon(surf, cor_lado, [p1, b1, b2, p2])

            pygame.draw.polygon(surf, cor_topo, [p0, p1, p2, p3])
            pygame.draw.polygon(surf, (30, 34, 48), [p0, p1, p2, p3], 1)

            if estado.selecionada == (r, c):
                pygame.draw.polygon(surf, destaque, [p0, p1, p2, p3], 3)
            elif estado.selecionada is not None:
                sr, sc = estado.selecionada
                if movimento_valido(estado.board, sr, sc, r, c):
                    mx, my = proj_3d(r + 0.5, c + 0.5, 1.0)
                    pygame.draw.circle(surf, destaque, (mx, my), 6)

    # Desenha peças de frente para trás (ordem isométrica r + c)
    for soma in range(15):
        for r in range(8):
            c = soma - r
            if 0 <= c < 8:
                peca = estado.board[r][c]
                if peca is not None:
                    cor_p, tipo_p = peca
                    desenhar_peca_3d(
                        surf,
                        r,
                        c,
                        cor_p,
                        tipo_p,
                        estado.estilo_pecas,
                        elevada=(estado.selecionada == (r, c)),
                    )

    if estado.fim_de_jogo:
        overlay = pygame.Surface((CANVAS_W, CANVAS_H), pygame.SRCALPHA)
        overlay.fill((22, 8, 12, 185))
        surf.blit(overlay, (0, 0))
        f_g = pygame.font.SysFont(None, 46)
        f_p = pygame.font.SysFont(None, 26)
        m1 = f_g.render("FIM DE JOGO", True, (255, 100, 115))
        m2 = f_p.render(f"Vencedor: {estado.vencedor or 'Partida encerrada'}", True, (255, 235, 130))
        surf.blit(m1, (CANVAS_W // 2 - m1.get_width() // 2, CANVAS_H // 2 - 36))
        surf.blit(m2, (CANVAS_W // 2 - m2.get_width() // 2, CANVAS_H // 2 + 8))

    raw = pygame.image.tostring(surf, "RGB")
    return Image.frombytes("RGB", (CANVAS_W, CANVAS_H), raw)


def renderizar_tabuleiro_3d_tocavel(img: Image.Image) -> None:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    components.html(
        f"""
        <div style="display:flex;justify-content:center;width:100%;">
          <img id="board3DImg" src="data:image/png;base64,{b64}"
               style="width:100%;max-width:{CANVAS_W}px;aspect-ratio:{CANVAS_W}/{CANVAS_H};cursor:pointer;border-radius:12px;touch-action:manipulation;" />
        </div>
        <script>
        (function() {{
            const img = document.getElementById('board3DImg');
            if (!img) return;
            const OX = {ORIGIN_X};
            const OY = {ORIGIN_Y};
            const TW = {TILE_W};
            const TH = {TILE_H};

            function telaParaRC(sx, sy) {{
                const dx = sx - OX;
                const dy = sy - OY;
                const u = dx / (TW * 0.5); // c - r
                const v = dy / (TH * 0.5); // c + r
                const c = (u + v) * 0.5;
                const r = (v - u) * 0.5;
                return [Math.floor(r), Math.floor(c)];
            }}

            img.addEventListener('click', (e) => {{
                const rect = img.getBoundingClientRect();
                const sx = (e.clientX - rect.left) * ({CANVAS_W} / rect.width);
                const sy = (e.clientY - rect.top) * ({CANVAS_H} / rect.height);
                const [row, col] = telaParaRC(sx, sy);
                if (row >= 0 && row < 8 && col >= 0 && col < 8) {{
                    const url = new URL(window.parent.location.href);
                    url.searchParams.set('casa', row + '_' + col + '_' + Date.now());
                    window.parent.location.href = url.toString();
                }}
            }});
        }})();
        </script>
        """,
        height=580,
    )


# --- INTERFACE STREAMLIT ---
estado = obter_estado()
processar_eventos_query(estado)
ponte_audio_e_teclado(estado.musica_ativa)

st.title("♟️ Xadrez 3D do Gato")

# Escolha de modo, tema de fundo, tema de tabuleiro e estilo de peças (início imediato)
c1, c2 = st.columns(2)
with c1:
    novo_modo = st.selectbox(
        "Modo de jogo",
        ["Bot Gato", "Outra pessoa", "Sozinha"],
        index=["Bot Gato", "Outra pessoa", "Sozinha"].index(estado.modo),
    )
    if novo_modo != estado.modo:
        estado.modo = novo_modo
        estado.fala_gato = f"Modo alterado para '{novo_modo}'! Vamos jogar!"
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
        estado.fala_gato = f"Cenário trocado para {novo_tema_fundo}!"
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

# Controles A (Sahur / Amora / Romeu), B (acessórios/estampas) e Música ON/OFF
ca, cb, csom = st.columns(3)
with ca:
    if st.button("🎨 [A] Skin Gato", use_container_width=True):
        estado.skin_idx = (estado.skin_idx + 1) % len(SKINS_GATO)
        estado.fala_gato = f"Miau! Agora sou {nome_curto_gato(estado)}!"
        st.rerun()
with cb:
    if st.button("🎀 [B] Acessório", use_container_width=True):
        estado.acessorio_idx = (estado.acessorio_idx + 1) % len(ACESSORIOS_GATO)
        acc_atual = ACESSORIOS_GATO[estado.acessorio_idx % len(ACESSORIOS_GATO)]
        estado.fala_gato = f"Novo acessório ativado: {acc_atual}!"
        st.rerun()
with csom:
    rotulo_som = "🔊 Música: ON" if estado.musica_ativa else "🔇 Música: OFF"
    if st.button(rotulo_som, use_container_width=True):
        estado.musica_ativa = not estado.musica_ativa
        st.rerun()

skin_nome = SKINS_GATO[estado.skin_idx % len(SKINS_GATO)]["nome"]
acc_nome = ACESSORIOS_GATO[estado.acessorio_idx % len(ACESSORIOS_GATO)]
st.info(f"🐱 **Bot Gato:** {estado.fala_gato}")
st.caption(
    f"Skin: **{skin_nome}** | Acessório: **{acc_nome}** | "
    f"Placar: **Brancas {estado.pts_w}** x **{estado.pts_b} Pretas** | {estado.ultimo_lance}"
)

# Tabuleiro 3D interativo por toque/clique na casa
img_3d = renderizar_imagem_3d(estado)
renderizar_tabuleiro_3d_tocavel(img_3d)

# Controle rápido de movimentação (garante mover peças em qualquer navegador/celular)
if not estado.fim_de_jogo:
    letras_col = "abcdefgh"
    nums_lin = "87654321"
    pecas_turno = []
    for r in range(8):
        for c in range(8):
            p = estado.board[r][c]
            if p is not None and p[0] == estado.turno:
                pecas_turno.append((f"{letras_col[c]}{nums_lin[r]} ({NOME_PECA[p[1]]})", (r, c)))

    if pecas_turno:
        m1, m2, m3 = st.columns([1.2, 1.2, 1])
        with m1:
            esc_orig = st.selectbox(
                "Peça da vez",
                options=[item[0] for item in pecas_turno],
                key="sel_peca_3d",
            )
            r1, c1 = pecas_turno[[item[0] for item in pecas_turno].index(esc_orig)][1]

        destinos_validos = []
        for r2 in range(8):
            for c2 in range(8):
                if movimento_valido(estado.board, r1, c1, r2, c2):
                    alvo = estado.board[r2][c2]
                    cap = f" [captura {NOME_PECA[alvo[1]]}]" if alvo else ""
                    destinos_validos.append((f"{letras_col[c2]}{nums_lin[r2]}{cap}", (r2, c2)))

        with m2:
            if destinos_validos:
                esc_dest = st.selectbox(
                    "Casa de destino",
                    options=[item[0] for item in destinos_validos],
                    key="sel_dest_3d",
                )
                r2, c2 = destinos_validos[[item[0] for item in destinos_validos].index(esc_dest)][1]
            else:
                st.selectbox("Casa de destino", options=["Sem lances"], disabled=True, key="sel_dest_3d_vazio")
                r2, c2 = None, None

        with m3:
            st.write("")
            st.write("")
            if st.button("♟️ Mover Peça", use_container_width=True, type="primary", disabled=(r2 is None)):
                aplicar_lance(estado, r1, c1, r2, c2)
                if estado.modo == "Bot Gato" and estado.turno == "b" and not estado.fim_de_jogo:
                    executar_lance_bot_gato(estado)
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
