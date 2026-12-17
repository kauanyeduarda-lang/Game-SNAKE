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
    page_title="Xadrez 3D Personalizado do Gato",
    page_icon="🐱",
    layout="centered",
)

CANVAS_W = 540
CANVAS_H = 620
TOP_HUD_H = 76
BOT_HUD_H = 72
STATE_KEY = "xadrez_pers_3d_v1"

CORES_GATO = {
    "Laranja": {"corpo": (245, 145, 45), "sombra": (188, 92, 18), "orelha": (255, 180, 98)},
    "Preto": {"corpo": (34, 34, 42), "sombra": (14, 14, 20), "orelha": (68, 58, 76)},
    "Branco": {"corpo": (250, 252, 255), "sombra": (195, 206, 222), "orelha": (255, 182, 198)},
    "Cinza": {"corpo": (142, 150, 165), "sombra": (96, 104, 118), "orelha": (215, 165, 175)},
    "Calico": {"corpo": (248, 248, 250), "sombra": (32, 32, 38), "orelha": (240, 130, 38)},
    "Siamês": {"corpo": (236, 218, 192), "sombra": (78, 56, 44), "orelha": (78, 56, 44)},
    "Caramelo": {"corpo": (214, 132, 68), "sombra": (158, 88, 38), "orelha": (232, 162, 104)},
}

ROUPAS_GATO = [
    "Nenhuma",
    "Camiseta Espacial",
    "Moletom Doce",
    "Jaleco de Laboratório",
    "Jaqueta Nuvem",
    "Capa Real",
]

ACESSORIOS_GATO = [
    "Nenhum",
    "Laço Vermelho",
    "Boné Azul",
    "Óculos Galácticos",
    "Coroa Dourada",
    "Fones Neon",
]

BOTS_GATO = {
    "Sahur": {"cor": (245, 145, 45), "sombra": (188, 92, 18), "orelha": (255, 180, 98), "desc": "Gato laranja"},
    "Amora": {"cor": (34, 34, 42), "sombra": (14, 14, 20), "orelha": (68, 58, 76), "desc": "Gato preto"},
    "Romeu": {"cor": (250, 252, 255), "sombra": (195, 206, 222), "orelha": (255, 182, 198), "desc": "Gato branco"},
}

TEMAS = {
    "Universo": {
        "bg": (12, 16, 42),
        "clara": (196, 212, 255),
        "escura": (56, 66, 132),
        "destaque": (120, 225, 255),
    },
    "Doceria": {
        "bg": (255, 218, 236),
        "clara": (255, 248, 252),
        "escura": (235, 128, 172),
        "destaque": (255, 192, 50),
    },
    "Rick and Morty": {
        "bg": (16, 44, 40),
        "clara": (182, 248, 176),
        "escura": (34, 104, 74),
        "destaque": (125, 255, 78),
    },
    "Nuvens": {
        "bg": (132, 198, 248),
        "clara": (248, 252, 255),
        "escura": (126, 176, 224),
        "destaque": (255, 224, 92),
    },
}

PALETAS_TABULEIRO = {
    "Padrão do Tema": None,
    "Madeira 3D": ((240, 214, 172), (146, 94, 52), (255, 224, 75)),
    "Esmeralda 3D": ((236, 246, 238), (58, 145, 92), (255, 235, 85)),
    "Pastel 3D": ((255, 242, 248), (156, 112, 188), (255, 220, 95)),
}

ESTILOS_PECAS = ["Clássico 3D", "Marfim & Obsidiana", "Pastel Real 3D"]

VALOR_PECA = {"P": 1, "N": 3, "B": 3, "R": 5, "Q": 9, "K": 100}
NOME_PECA = {"P": "Peão", "R": "Torre", "N": "Cavalo", "B": "Bispo", "Q": "Rainha", "K": "Rei"}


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
class EstadoApp:
    # Etapas: galatico -> personalizar -> nome -> modo_tema -> jogo
    etapa: str = "galatico"
    # Personalização do jogador
    cat_cor: str = "Laranja"
    cat_roupa: str = "Nenhuma"
    cat_acessorio: str = "Nenhum"
    nome_jogador: str = "Jogador"
    # Modo e tema
    modo_jogo: str = "Jogar com bot"  # Jogar com bot | Jogar sozinho
    bot_escolhido: str = "Sahur"  # Sahur | Amora | Romeu
    tema: str = "Universo"
    tema_tabuleiro: str = "Padrão do Tema"
    estilo_pecas: str = "Clássico 3D"
    musica_ativa: bool = True
    # Estado da partida
    turno: str = "w"  # w = jogador (sempre começa), b = bot ou segundo lado
    board: list[list[tuple[str, str] | None]] = field(default_factory=tabuleiro_inicial)
    selecionada: tuple[int, int] | None = None
    pts_w: int = 0
    pts_b: int = 0
    mensagem: str = "Sua vez! Mova a primeira peça."
    vencedor: str | None = None
    fim_de_jogo: bool = False


def obter_estado() -> EstadoApp:
    if STATE_KEY not in st.session_state:
        st.session_state[STATE_KEY] = EstadoApp()
    return st.session_state[STATE_KEY]


def iniciar_partida(estado: EstadoApp) -> None:
    estado.etapa = "jogo"
    estado.turno = "w"
    estado.board = tabuleiro_inicial()
    estado.selecionada = None
    estado.pts_w = 0
    estado.pts_b = 0
    estado.vencedor = None
    estado.fim_de_jogo = False
    estado.mensagem = f"{estado.nome_jogador} começa! Mova a primeira peça."


def reiniciar_tudo() -> None:
    st.session_state[STATE_KEY] = EstadoApp(etapa="galatico")


def dentro_tabuleiro(r: int, c: int) -> bool:
    return 0 <= r < 8 and 0 <= c < 8


def caminho_livre(board: list[list[tuple[str, str] | None]], r1: int, c1: int, r2: int, c2: int) -> bool:
    dr = r2 - r1
    dc = c2 - c1
    sr = 0 if dr == 0 else (1 if dr > 0 else -1)
    sc = 0 if dc == 0 else (1 if dc > 0 else -1)
    cr, cc = r1 + sr, c1 + sc
    while (cr, cc) != (r2, c2):
        if board[cr][cc] is not None:
            return False
        cr += sr
        cc += sc
    return True


def explicar_movimento(
    board: list[list[tuple[str, str] | None]], r1: int, c1: int, r2: int, c2: int
) -> tuple[bool, str]:
    if not dentro_tabuleiro(r1, c1) or not dentro_tabuleiro(r2, c2):
        return False, "Casa fora do tabuleiro."
    if (r1, c1) == (r2, c2):
        return False, "Escolha uma casa diferente da origem."
    peca = board[r1][c1]
    if peca is None:
        return False, "Não há peça nessa casa."
    cor, tipo = peca
    alvo = board[r2][c2]
    if alvo is not None and alvo[0] == cor:
        return False, f"O {NOME_PECA[tipo]} não pode capturar uma peça da mesma cor."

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
            return False, "O Peão não pode pular outra peça no avanço duplo."
        if adc == 1 and dr == direcao and alvo is not None and alvo[0] != cor:
            return True, ""
        return False, "O Peão anda 1 casa à frente (ou 2 no início) e captura na diagonal."

    if tipo == "R":
        if (dr == 0 or dc == 0) and caminho_livre(board, r1, c1, r2, c2):
            return True, ""
        return False, "A Torre move-se em linha reta sem peças bloqueando."

    if tipo == "B":
        if adr == adc and caminho_livre(board, r1, c1, r2, c2):
            return True, ""
        return False, "O Bispo move-se apenas nas diagonais livres."

    if tipo == "N":
        if (adr == 2 and adc == 1) or (adr == 1 and adc == 2):
            return True, ""
        return False, "O Cavalo move-se em formato de 'L'."

    if tipo == "Q":
        if (dr == 0 or dc == 0 or adr == adc) and caminho_livre(board, r1, c1, r2, c2):
            return True, ""
        return False, "A Rainha move-se em linha reta ou diagonal sem bloqueios."

    if tipo == "K":
        if adr <= 1 and adc <= 1:
            return True, ""
        return False, "O Rei move-se apenas 1 casa em qualquer direção."

    return False, "Movimento inválido."


def movimento_valido(board: list[list[tuple[str, str] | None]], r1: int, c1: int, r2: int, c2: int) -> bool:
    ok, _ = explicar_movimento(board, r1, c1, r2, c2)
    return ok


def listar_lances(board: list[list[tuple[str, str] | None]], cor: str) -> list[tuple[int, int, int, int]]:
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


def aplicar_lance(estado: EstadoApp, r1: int, c1: int, r2: int, c2: int) -> None:
    peca = estado.board[r1][c1]
    if peca is None:
        return
    cor, tipo = peca
    capturada = estado.board[r2][c2]

    if capturada is not None:
        pts = VALOR_PECA.get(capturada[1], 1)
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

    cols = "abcdefgh"
    nome_lado_b = estado.bot_escolhido if estado.modo_jogo == "Jogar com bot" else "Lado Preto"
    quem = estado.nome_jogador if cor == "w" else nome_lado_b
    estado.mensagem = f"{quem}: {NOME_PECA[novo_tipo]} {cols[c1]}{8-r1} → {cols[c2]}{8-r2}"

    if capturada is not None and capturada[1] == "K":
        estado.fim_de_jogo = True
        estado.vencedor = quem
        estado.mensagem = f"{quem} capturou o Rei e venceu!"
        return

    prox = "b" if cor == "w" else "w"
    if not listar_lances(estado.board, prox):
        estado.fim_de_jogo = True
        estado.vencedor = quem
        estado.mensagem = f"Vitória de {quem}!"
        return

    estado.turno = prox


def lance_bot(estado: EstadoApp) -> None:
    if estado.fim_de_jogo or estado.modo_jogo != "Jogar com bot" or estado.turno != "b":
        return
    lances = listar_lances(estado.board, "b")
    if not lances:
        estado.fim_de_jogo = True
        estado.vencedor = estado.nome_jogador
        return

    melhores = []
    maior = -1
    for r1, c1, r2, c2 in lances:
        alvo = estado.board[r2][c2]
        val = VALOR_PECA.get(alvo[1], 0) if alvo else 0
        if val > maior:
            maior = val
            melhores = [(r1, c1, r2, c2)]
        elif val == maior:
            melhores.append((r1, c1, r2, c2))

    r1, c1, r2, c2 = random.choice(melhores)
    aplicar_lance(estado, r1, c1, r2, c2)


def ao_tocar_casa(estado: EstadoApp, r_alvo: int, c_alvo: int) -> None:
    if estado.fim_de_jogo or not dentro_tabuleiro(r_alvo, c_alvo):
        return
    if estado.modo_jogo == "Jogar com bot" and estado.turno != "w":
        return

    cols = "abcdefgh"
    coord = f"{cols[c_alvo]}{8 - r_alvo}"
    peca = estado.board[r_alvo][c_alvo]

    if estado.selecionada is None:
        if peca is not None and peca[0] == estado.turno:
            estado.selecionada = (r_alvo, c_alvo)
            estado.mensagem = f"Selecionado {NOME_PECA[peca[1]]} em {coord}. Toque no destino."
        else:
            estado.mensagem = f"Toque em uma peça da vez ({'Jogador' if estado.turno == 'w' else 'Lado Preto'})."
    else:
        r1, c1 = estado.selecionada
        if (r1, c1) == (r_alvo, c_alvo):
            estado.selecionada = None
            estado.mensagem = f"Seleção de {coord} cancelada."
        elif peca is not None and peca[0] == estado.turno:
            estado.selecionada = (r_alvo, c_alvo)
            estado.mensagem = f"Trocou para {NOME_PECA[peca[1]]} em {coord}."
        else:
            ok, erro = explicar_movimento(estado.board, r1, c1, r_alvo, c_alvo)
            if ok:
                aplicar_lance(estado, r1, c1, r_alvo, c_alvo)
                if estado.modo_jogo == "Jogar com bot" and estado.turno == "b" and not estado.fim_de_jogo:
                    lance_bot(estado)
            else:
                estado.mensagem = f"Inválido: {erro}"


def ponte_audio_e_teclado(musica_ativa: bool, etapa: str) -> None:
    components.html(
        f"""
        <script>
        (function() {{
            const parentWin = window.parent;
            const ativa = {str(musica_ativa).lower()};

            if (!parentWin.__xadrezPersAudio) {{
                const AudioCtx = parentWin.AudioContext || parentWin.webkitAudioContext;
                if (AudioCtx) {{
                    const ctx = new AudioCtx();
                    const notas = [
                        523, 659, 784, 659, 880, 784, 659, 587,
                        523, 587, 659, 784, 659, 587, 523, 392
                    ];
                    let idx = 0;
                    const timer = setInterval(() => {{
                        if (!parentWin.__xadrezPersAudio || !parentWin.__xadrezPersAudio.ativa) return;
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
                    parentWin.__xadrezPersAudio = {{ ctx, timer, ativa }};
                }}
            }} else {{
                parentWin.__xadrezPersAudio.ativa = ativa;
            }}

            if (!parentWin.__xadrezPersKeyBound) {{
                parentWin.__xadrezPersKeyBound = true;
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


def processar_query(estado: EstadoApp) -> None:
    mudou = False
    raw_tecla = st.query_params.get("tecla")
    if raw_tecla:
        parte = str(raw_tecla).split("_")[0].lower()
        cores_keys = list(CORES_GATO.keys())
        if parte == "a":
            idx = (cores_keys.index(estado.cat_cor) + 1) % len(cores_keys)
            estado.cat_cor = cores_keys[idx]
            mudou = True
        elif parte == "b":
            idx = (ACESSORIOS_GATO.index(estado.cat_acessorio) + 1) % len(ACESSORIOS_GATO)
            estado.cat_acessorio = ACESSORIOS_GATO[idx]
            mudou = True
        elif parte in ("arrowup", "arrowdown", "arrowleft", "arrowright"):
            idx = (cores_keys.index(estado.cat_cor) + 1) % len(cores_keys)
            estado.cat_cor = cores_keys[idx]
            mudou = True

    raw_casa = st.query_params.get("casa")
    if raw_casa and estado.etapa == "jogo":
        partes = str(raw_casa).split("_")
        if len(partes) >= 2 and partes[0].isdigit() and partes[1].isdigit():
            ao_tocar_casa(estado, int(partes[0]), int(partes[1]))
            mudou = True

    if mudou:
        st.query_params.clear()


def desenhar_gato_personagem(
    surf: pygame.Surface,
    x: int,
    y: int,
    corpo: tuple[int, int, int],
    sombra: tuple[int, int, int],
    orelha: tuple[int, int, int],
    roupa: str = "Nenhuma",
    acessorio: str = "Nenhum",
    galatico: bool = False,
    t: float = 0.0,
) -> None:
    if galatico:
        aura_r = 28 + int(3 * math.sin(t * 4.0))
        pygame.draw.circle(surf, (130, 70, 245), (x, y - 10), aura_r, 2)
        pygame.draw.ellipse(surf, (95, 235, 255), (x - 32, y - 22, 64, 14), 2)

    pygame.draw.ellipse(surf, (8, 10, 18), (x - 18, y + 10, 36, 10))
    pygame.draw.ellipse(surf, sombra, (x - 16, y - 8, 32, 22))
    pygame.draw.ellipse(surf, corpo, (x - 17, y - 10, 32, 21))

    # Roupa
    if roupa == "Camiseta Espacial":
        pygame.draw.rect(surf, (52, 130, 245), (x - 13, y - 6, 26, 13), border_radius=5)
        pygame.draw.circle(surf, (255, 225, 70), (x, y), 3)
    elif roupa == "Moletom Doce":
        pygame.draw.rect(surf, (245, 115, 175), (x - 13, y - 6, 26, 13), border_radius=5)
    elif roupa == "Jaleco de Laboratório":
        pygame.draw.rect(surf, (238, 244, 250), (x - 14, y - 6, 28, 14), border_radius=4)
        pygame.draw.rect(surf, (90, 235, 110), (x - 5, y - 4, 10, 8), border_radius=2)
    elif roupa == "Jaqueta Nuvem":
        pygame.draw.rect(surf, (120, 195, 250), (x - 14, y - 6, 28, 13), border_radius=5)
    elif roupa == "Capa Real":
        pygame.draw.polygon(surf, (195, 38, 62), [(x - 16, y - 6), (x + 16, y - 6), (x + 20, y + 10), (x - 20, y + 10)])

    # Cabeça e orelhas
    pygame.draw.circle(surf, sombra, (x + 1, y - 14), 13)
    pygame.draw.circle(surf, corpo, (x, y - 16), 13)
    pygame.draw.polygon(surf, orelha, [(x - 10, y - 23), (x - 13, y - 34), (x - 3, y - 27)])
    pygame.draw.polygon(surf, orelha, [(x + 10, y - 23), (x + 13, y - 34), (x + 3, y - 27)])

    # Olhos
    olho_cor = (120, 255, 140) if galatico else (20, 20, 26)
    pygame.draw.circle(surf, olho_cor, (x - 4, y - 17), 2)
    pygame.draw.circle(surf, olho_cor, (x + 4, y - 17), 2)

    # Acessório
    if acessorio == "Laço Vermelho":
        pygame.draw.polygon(surf, (235, 45, 70), [(x, y - 28), (x - 7, y - 33), (x - 7, y - 23)])
        pygame.draw.polygon(surf, (235, 45, 70), [(x, y - 28), (x + 7, y - 33), (x + 7, y - 23)])
        pygame.draw.circle(surf, (255, 215, 80), (x, y - 28), 3)
    elif acessorio == "Boné Azul":
        pygame.draw.rect(surf, (45, 115, 235), (x - 10, y - 31, 20, 6), border_radius=3)
        pygame.draw.line(surf, (45, 115, 235), (x + 4, y - 27), (x + 15, y - 27), 3)
    elif acessorio == "Óculos Galácticos":
        pygame.draw.rect(surf, (255, 85, 210), (x - 10, y - 20, 8, 6), border_radius=2)
        pygame.draw.rect(surf, (85, 235, 255), (x + 2, y - 20, 8, 6), border_radius=2)
        pygame.draw.line(surf, (255, 255, 255), (x - 2, y - 17), (x + 2, y - 17), 2)
    elif acessorio == "Coroa Dourada":
        pygame.draw.polygon(surf, (255, 210, 55), [(x - 9, y - 27), (x - 9, y - 35), (x - 4, y - 30), (x, y - 36), (x + 4, y - 30), (x + 9, y - 35), (x + 9, y - 27)])
    elif acessorio == "Fones Neon":
        pygame.draw.circle(surf, (65, 245, 195), (x - 13, y - 16), 4)
        pygame.draw.circle(surf, (65, 245, 195), (x + 13, y - 16), 4)


def renderizar_preview_gato(
    corpo: tuple[int, int, int],
    sombra: tuple[int, int, int],
    orelha: tuple[int, int, int],
    roupa: str = "Nenhuma",
    acessorio: str = "Nenhum",
    galatico: bool = False,
) -> Image.Image:
    pygame.init()
    w, h = 220, 180
    surf = pygame.Surface((w, h))
    surf.fill((22, 24, 38) if galatico else (30, 34, 48))
    if galatico:
        rng = random.Random(5)
        for _ in range(25):
            pygame.draw.circle(surf, (200, 220, 255), (rng.randint(0, w - 1), rng.randint(0, h - 1)), 1)
    desenhar_gato_personagem(surf, w // 2, h // 2 + 16, corpo, sombra, orelha, roupa, acessorio, galatico, time.time())
    return Image.frombytes("RGB", (w, h), pygame.image.tostring(surf, "RGB"))


# --- TABULEIRO 3D COM BOT EM CIMA E JOGADOR EMBAIXO ---
TILE_W = 52.0
TILE_H = 24.0
TILE_DEPTH = 9.0
ORIGIN_X = CANVAS_W // 2
ORIGIN_Y = TOP_HUD_H + 54


def proj_3d(r: float, c: float, z: float = 0.0) -> tuple[int, int]:
    sx = ORIGIN_X + (c - r) * (TILE_W * 0.5)
    sy = ORIGIN_Y + (c + r) * (TILE_H * 0.5) - z
    return int(round(sx)), int(round(sy))


def desenhar_peca_3d(
    surf: pygame.Surface,
    r: int,
    c: int,
    cor_p: str,
    tipo_p: str,
    estilo: str,
    elevada: bool = False,
) -> None:
    z_base = 8.0 if elevada else 2.0
    cx, cy = proj_3d(r + 0.5, c + 0.5, z_base)
    _, sy_chao = proj_3d(r + 0.5, c + 0.5, 0.0)

    if estilo == "Marfim & Obsidiana":
        fill = (255, 252, 245) if cor_p == "w" else (24, 24, 32)
        lado = (210, 205, 195) if cor_p == "w" else (12, 12, 18)
        borda = (20, 20, 26) if cor_p == "w" else (245, 242, 235)
    elif estilo == "Pastel Real 3D":
        fill = (255, 240, 248) if cor_p == "w" else (122, 68, 148)
        lado = (225, 195, 215) if cor_p == "w" else (82, 42, 104)
        borda = (85, 45, 105) if cor_p == "w" else (255, 235, 248)
    else:
        fill = (252, 248, 238) if cor_p == "w" else (38, 40, 52)
        lado = (210, 204, 190) if cor_p == "w" else (20, 22, 30)
        borda = (22, 22, 28) if cor_p == "w" else (245, 242, 232)

    pygame.draw.ellipse(surf, (10, 12, 18), (cx - 12, sy_chao - 4, 24, 10))
    pygame.draw.ellipse(surf, lado, (cx - 12, cy + 5, 24, 10))
    pygame.draw.ellipse(surf, fill, (cx - 12, cy + 2, 24, 10))
    pygame.draw.ellipse(surf, borda, (cx - 12, cy + 2, 24, 10), 2)

    if tipo_p == "P":
        pygame.draw.polygon(surf, fill, [(cx - 7, cy + 6), (cx - 4, cy - 5), (cx + 4, cy - 5), (cx + 7, cy + 6)])
        pygame.draw.polygon(surf, borda, [(cx - 7, cy + 6), (cx - 4, cy - 5), (cx + 4, cy - 5), (cx + 7, cy + 6)], 2)
        pygame.draw.circle(surf, fill, (cx, cy - 10), 5)
        pygame.draw.circle(surf, borda, (cx, cy - 10), 5, 2)
    elif tipo_p == "R":
        pygame.draw.rect(surf, lado, (cx - 7, cy - 11, 17, 17), border_radius=2)
        pygame.draw.rect(surf, fill, (cx - 9, cy - 12, 17, 17), border_radius=2)
        pygame.draw.rect(surf, borda, (cx - 9, cy - 12, 17, 17), 2, border_radius=2)
    elif tipo_p == "N":
        pts = [(cx - 8, cy + 6), (cx - 7, cy - 7), (cx - 1, cy - 17), (cx + 8, cy - 13), (cx + 10, cy - 7), (cx + 4, cy - 3), (cx + 7, cy + 6)]
        pygame.draw.polygon(surf, fill, pts)
        pygame.draw.polygon(surf, borda, pts, 2)
    elif tipo_p == "B":
        pts = [(cx - 8, cy + 6), (cx - 5, cy - 12), (cx, cy - 19), (cx + 5, cy - 12), (cx + 8, cy + 6)]
        pygame.draw.polygon(surf, fill, pts)
        pygame.draw.polygon(surf, borda, pts, 2)
    elif tipo_p == "Q":
        pts = [(cx - 9, cy + 6), (cx - 11, cy - 14), (cx - 4, cy - 7), (cx, cy - 20), (cx + 4, cy - 7), (cx + 11, cy - 14), (cx + 9, cy + 6)]
        pygame.draw.polygon(surf, fill, pts)
        pygame.draw.polygon(surf, borda, pts, 2)
    elif tipo_p == "K":
        pts = [(cx - 9, cy + 6), (cx - 7, cy - 13), (cx + 7, cy - 13), (cx + 9, cy + 6)]
        pygame.draw.polygon(surf, fill, pts)
        pygame.draw.polygon(surf, borda, pts, 2)
        pygame.draw.line(surf, (255, 215, 70), (cx, cy - 23), (cx, cy - 13), 3)
        pygame.draw.line(surf, (255, 215, 70), (cx - 4, cy - 18), (cx + 4, cy - 18), 3)


def desenhar_fundo_tema(surf: pygame.Surface, tema: str, t: float) -> None:
    info = TEMAS.get(tema, TEMAS["Universo"])
    surf.fill(info["bg"])
    if tema == "Universo":
        rng = random.Random(21)
        for _ in range(55):
            pygame.draw.circle(surf, (210, 225, 255), (rng.randint(0, CANVAS_W - 1), rng.randint(TOP_HUD_H, CANVAS_H - BOT_HUD_H)), 1)
    elif tema == "Doceria":
        for i in range(7):
            cx = (i * 88 + int(t * 15)) % CANVAS_W
            pygame.draw.circle(surf, (255, 165, 200), (cx, TOP_HUD_H + 35 + (i % 3) * 145), 13)
    elif tema == "Rick and Morty":
        pygame.draw.circle(surf, (70, 235, 82), (CANVAS_W - 65, TOP_HUD_H + 52), 28, 4)
        pygame.draw.circle(surf, (175, 255, 130), (CANVAS_W - 65, TOP_HUD_H + 52), 16, 2)
    elif tema == "Nuvens":
        for i in range(4):
            nx = int((i * 150 - t * 20) % (CANVAS_W + 120)) - 60
            ny = TOP_HUD_H + 40 + (i % 2) * 45
            pygame.draw.circle(surf, (255, 255, 255), (nx, ny), 18)
            pygame.draw.circle(surf, (255, 255, 255), (nx + 16, ny - 5), 22)
            pygame.draw.circle(surf, (255, 255, 255), (nx + 34, ny), 16)


def obter_cores_tab(estado: EstadoApp) -> tuple[tuple[int, int, int], tuple[int, int, int], tuple[int, int, int]]:
    over = PALETAS_TABULEIRO.get(estado.tema_tabuleiro)
    if over is not None:
        return over
    t = TEMAS.get(estado.tema, TEMAS["Universo"])
    return t["clara"], t["escura"], t["destaque"]


def renderizar_cena_3d(estado: EstadoApp) -> Image.Image:
    pygame.init()
    surf = pygame.Surface((CANVAS_W, CANVAS_H))
    desenhar_fundo_tema(surf, estado.tema, time.time())

    clara, escura, destaque = obter_cores_tab(estado)
    fonte_hud = pygame.font.SysFont(None, 22)
    fonte_msg = pygame.font.SysFont(None, 20)

    # Faixa superior: Bot escolhido (se modo == Jogar com bot) + Placar
    pygame.draw.rect(surf, (16, 20, 32), (0, 0, CANVAS_W, TOP_HUD_H))
    pygame.draw.line(surf, destaque, (0, TOP_HUD_H - 2), (CANVAS_W, TOP_HUD_H - 2), 2)

    if estado.modo_jogo == "Jogar com bot":
        b_info = BOTS_GATO[estado.bot_escolhido]
        desenhar_gato_personagem(surf, 36, 52, b_info["cor"], b_info["sombra"], b_info["orelha"], "Nenhuma", "Nenhum")
        topo_titulo = f"Bot: {estado.bot_escolhido} ({b_info['desc']}) | Pts: {estado.pts_b}"
    else:
        topo_titulo = f"Modo: {estado.modo_jogo} (Lado Preto) | Pts: {estado.pts_b}"

    surf.blit(fonte_hud.render(topo_titulo, True, (255, 255, 255)), (72, 16))
    surf.blit(fonte_msg.render(estado.mensagem[:70], True, destaque), (72, 44))

    # Tabuleiro 3D central
    for r in range(8):
        for c in range(8):
            cor_topo = clara if (r + c) % 2 == 0 else escura
            cor_lado = tuple(max(0, ch - 55) for ch in cor_topo)
            p0 = proj_3d(r, c, 0.0)
            p1 = proj_3d(r, c + 1, 0.0)
            p2 = proj_3d(r + 1, c + 1, 0.0)
            p3 = proj_3d(r + 1, c, 0.0)

            if r == 7:
                pygame.draw.polygon(surf, cor_lado, [p3, p2, (p2[0], p2[1] + int(TILE_DEPTH)), (p3[0], p3[1] + int(TILE_DEPTH))])
            if c == 7:
                pygame.draw.polygon(surf, cor_lado, [p1, (p1[0], p1[1] + int(TILE_DEPTH)), (p2[0], p2[1] + int(TILE_DEPTH)), p2])

            pygame.draw.polygon(surf, cor_topo, [p0, p1, p2, p3])
            pygame.draw.polygon(surf, (30, 34, 48), [p0, p1, p2, p3], 1)

            if estado.selecionada == (r, c):
                pygame.draw.polygon(surf, destaque, [p0, p1, p2, p3], 3)
            elif estado.selecionada is not None:
                sr, sc = estado.selecionada
                if movimento_valido(estado.board, sr, sc, r, c):
                    mx, my = proj_3d(r + 0.5, c + 0.5, 1.0)
                    pygame.draw.circle(surf, destaque, (mx, my), 5)

    for soma in range(15):
        for r in range(8):
            c = soma - r
            if 0 <= c < 8:
                peca = estado.board[r][c]
                if peca is not None:
                    desenhar_peca_3d(surf, r, c, peca[0], peca[1], estado.estilo_pecas, elevada=(estado.selecionada == (r, c)))

    # Faixa inferior: Gato personalizado do jogador + Placar do jogador
    y_bot = CANVAS_H - BOT_HUD_H
    pygame.draw.rect(surf, (16, 20, 32), (0, y_bot, CANVAS_W, BOT_HUD_H))
    pygame.draw.line(surf, destaque, (0, y_bot), (CANVAS_W, y_bot), 2)

    c_info = CORES_GATO[estado.cat_cor]
    desenhar_gato_personagem(
        surf, 36, y_bot + 48, c_info["corpo"], c_info["sombra"], c_info["orelha"], estado.cat_roupa, estado.cat_acessorio
    )
    turno_lbl = "Sua vez!" if estado.turno == "w" else "Aguardando..."
    surf.blit(
        fonte_hud.render(f"Jogador: {estado.nome_jogador} | Pts: {estado.pts_w} | {turno_lbl}", True, (255, 255, 255)),
        (72, y_bot + 16),
    )
    surf.blit(
        fonte_msg.render(f"Cor: {estado.cat_cor} | Roupa: {estado.cat_roupa} | Acessório: {estado.cat_acessorio}", True, (200, 215, 240)),
        (72, y_bot + 42),
    )

    if estado.fim_de_jogo:
        overlay = pygame.Surface((CANVAS_W, CANVAS_H), pygame.SRCALPHA)
        overlay.fill((22, 8, 12, 185))
        surf.blit(overlay, (0, 0))
        f_g = pygame.font.SysFont(None, 46)
        f_p = pygame.font.SysFont(None, 26)
        m1 = f_g.render("FIM DE JOGO", True, (255, 100, 115))
        m2 = f_p.render(f"Vencedor: {estado.vencedor or ''}", True, (255, 235, 130))
        surf.blit(m1, (CANVAS_W // 2 - m1.get_width() // 2, CANVAS_H // 2 - 34))
        surf.blit(m2, (CANVAS_W // 2 - m2.get_width() // 2, CANVAS_H // 2 + 10))

    return Image.frombytes("RGB", (CANVAS_W, CANVAS_H), pygame.image.tostring(surf, "RGB"))


def renderizar_tabuleiro_3d_tocavel(img: Image.Image) -> None:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    components.html(
        f"""
        <div style="display:flex;justify-content:center;width:100%;">
          <img id="board3D" src="data:image/png;base64,{b64}"
               style="width:100%;max-width:{CANVAS_W}px;aspect-ratio:{CANVAS_W}/{CANVAS_H};cursor:pointer;border-radius:12px;touch-action:manipulation;" />
        </div>
        <script>
        (function() {{
            const img = document.getElementById('board3D');
            if (!img) return;
            const OX = {ORIGIN_X};
            const OY = {ORIGIN_Y};
            const TW = {TILE_W};
            const TH = {TILE_H};

            function toRC(sx, sy) {{
                const dx = sx - OX;
                const dy = sy - OY;
                const u = dx / (TW * 0.5);
                const v = dy / (TH * 0.5);
                const c = (u + v) * 0.5;
                const r = (v - u) * 0.5;
                return [Math.floor(r), Math.floor(c)];
            }}

            img.addEventListener('click', (e) => {{
                const rect = img.getBoundingClientRect();
                const sx = (e.clientX - rect.left) * ({CANVAS_W} / rect.width);
                const sy = (e.clientY - rect.top) * ({CANVAS_H} / rect.height);
                const [row, col] = toRC(sx, sy);
                if (row >= 0 && row < 8 && col >= 0 && col < 8) {{
                    const url = new URL(window.parent.location.href);
                    url.searchParams.set('casa', row + '_' + col + '_' + Date.now());
                    window.parent.history.replaceState({{}}, '', url.toString());
                }}
            }});
        }})();
        </script>
        """,
        height=640,
    )


# --- FLUXO PRINCIPAL STREAMLIT ---
estado = obter_estado()
processar_query(estado)
ponte_audio_e_teclado(estado.musica_ativa, estado.etapa)

# Botão superior discreto de música ON / OFF
_, col_som = st.columns([3, 1])
with col_som:
    lbl_som = "🔊 Música: ON" if estado.musica_ativa else "🔇 Música: OFF"
    if st.button(lbl_som, use_container_width=True):
        estado.musica_ativa = not estado.musica_ativa
        st.rerun()

# ETAPA 1: Gato Galáctico Maluco
if estado.etapa == "galatico":
    st.title("🌌 Xadrez 3D Personalizado")
    img_gal = renderizar_preview_gato(
        (155, 85, 255), (90, 42, 185), (120, 240, 255), "Camiseta Espacial", "Óculos Galácticos", galatico=True
    )
    st.image(img_gal, use_container_width=True)
    st.info("💬 **Gato Galáctico Maluco:** \"Olá, humano! que tal personalizar seu xadrex?\"")
    if st.button("➡️ Prosseguir", use_container_width=True, type="primary"):
        estado.etapa = "personalizar"
        st.rerun()

# ETAPA 2: Personalizar Gato do Jogador (começa laranja)
elif estado.etapa == "personalizar":
    st.title("🐱 Personalize seu Gato")
    c_prev, c_ctrl = st.columns([1, 1.3])
    with c_prev:
        c_info = CORES_GATO[estado.cat_cor]
        img_p = renderizar_preview_gato(
            c_info["corpo"], c_info["sombra"], c_info["orelha"], estado.cat_roupa, estado.cat_acessorio
        )
        st.image(img_p, caption=f"Gato {estado.cat_cor}", use_container_width=True)

    with c_ctrl:
        estado.cat_cor = st.selectbox("Cor do gato", list(CORES_GATO.keys()), index=list(CORES_GATO.keys()).index(estado.cat_cor))
        estado.cat_roupa = st.selectbox("Escolher roupa", ROUPAS_GATO, index=ROUPAS_GATO.index(estado.cat_roupa))
        estado.cat_acessorio = st.selectbox("Escolher acessório", ACESSORIOS_GATO, index=ACESSORIOS_GATO.index(estado.cat_acessorio))

    if st.button("Ok", use_container_width=True, type="primary"):
        estado.etapa = "nome"
        st.rerun()

# ETAPA 3: Nome do Jogador
elif estado.etapa == "nome":
    st.title("✍️ Seu Nome")
    c_prev, c_nome = st.columns([1, 1.4])
    with c_prev:
        c_info = CORES_GATO[estado.cat_cor]
        st.image(
            renderizar_preview_gato(c_info["corpo"], c_info["sombra"], c_info["orelha"], estado.cat_roupa, estado.cat_acessorio),
            use_container_width=True,
        )
    with c_nome:
        nome_digitado = st.text_input("Digite seu nome", value=estado.nome_jogador)
        if nome_digitado.strip():
            estado.nome_jogador = nome_digitado.strip()

    if st.button("Ok", use_container_width=True, type="primary"):
        estado.etapa = "modo_tema"
        st.rerun()

# ETAPA 4: Modo de Jogo, Bot, Tema e Botão "Jogar"
elif estado.etapa == "modo_tema":
    st.title("🎮 Modo e Tema do Jogo")
    estado.modo_jogo = st.radio(
        "Como deseja jogar?",
        ["Jogar com bot", "Jogar sozinho"],
        index=["Jogar com bot", "Jogar sozinho"].index(estado.modo_jogo),
        horizontal=True,
    )

    if estado.modo_jogo == "Jogar com bot":
        estado.bot_escolhido = st.selectbox(
            "Escolha o bot gato",
            list(BOTS_GATO.keys()),
            format_func=lambda k: f"{k} — {BOTS_GATO[k]['desc']}",
            index=list(BOTS_GATO.keys()).index(estado.bot_escolhido),
        )

    estado.tema = st.selectbox("Escolha o tema", list(TEMAS.keys()), index=list(TEMAS.keys()).index(estado.tema))

    t1, t2 = st.columns(2)
    with t1:
        estado.tema_tabuleiro = st.selectbox(
            "Tema do tabuleiro", list(PALETAS_TABULEIRO.keys()), index=list(PALETAS_TABULEIRO.keys()).index(estado.tema_tabuleiro)
        )
    with t2:
        estado.estilo_pecas = st.selectbox(
            "Estilo das peças", ESTILOS_PECAS, index=ESTILOS_PECAS.index(estado.estilo_pecas)
        )

    if st.button("Jogar", use_container_width=True, type="primary"):
        iniciar_partida(estado)
        st.rerun()

# ETAPA 5: Jogo de Xadrez 3D
elif estado.etapa == "jogo":
    st.title("♟️ Xadrez 3D")
    st.caption(
        f"Placar: **{estado.nome_jogador} {estado.pts_w}** x **{estado.pts_b} "
        f"{estado.bot_escolhido if estado.modo_jogo == 'Jogar com bot' else 'Lado Preto'}** | {estado.mensagem}"
    )

    img_jogo = renderizar_cena_3d(estado)
    renderizar_tabuleiro_3d_tocavel(img_jogo)

    if not estado.fim_de_jogo:
        cols_let = "abcdefgh"
        pecas_vez = []
        for r in range(8):
            for c in range(8):
                p = estado.board[r][c]
                if p is not None and p[0] == estado.turno:
                    pecas_vez.append((f"{cols_let[c]}{8 - r} ({NOME_PECA[p[1]]})", (r, c)))

        if pecas_vez:
            m1, m2, m3 = st.columns([1.2, 1.2, 1])
            with m1:
                esc_o = st.selectbox("Peça", [x[0] for x in pecas_vez], key="sel_p_vez")
                r1, c1 = pecas_vez[[x[0] for x in pecas_vez].index(esc_o)][1]

            destinos = []
            for r2 in range(8):
                for c2 in range(8):
                    if movimento_valido(estado.board, r1, c1, r2, c2):
                        alvo = estado.board[r2][c2]
                        cap = f" [captura {NOME_PECA[alvo[1]]}]" if alvo else ""
                        destinos.append((f"{cols_let[c2]}{8 - r2}{cap}", (r2, c2)))

            with m2:
                if destinos:
                    esc_d = st.selectbox("Destino", [x[0] for x in destinos], key="sel_d_vez")
                    r2, c2 = destinos[[x[0] for x in destinos].index(esc_d)][1]
                else:
                    st.selectbox("Destino", ["Sem lances"], disabled=True, key="sel_d_vazio")
                    r2, c2 = None, None

            with m3:
                st.write("")
                st.write("")
                if st.button("♟️ Mover", use_container_width=True, type="primary", disabled=(r2 is None)):
                    aplicar_lance(estado, r1, c1, r2, c2)
                    if estado.modo_jogo == "Jogar com bot" and estado.turno == "b" and not estado.fim_de_jogo:
                        lance_bot(estado)
                    st.rerun()

    if estado.fim_de_jogo:
        st.error(
            f"**Fim de jogo!** Vencedor: **{estado.vencedor}** — "
            f"Placar final: {estado.nome_jogador} **{estado.pts_w}** x **{estado.pts_b}** "
            f"{estado.bot_escolhido if estado.modo_jogo == 'Jogar com bot' else 'Lado Preto'}"
        )
        if st.button("🔄 Reiniciar", use_container_width=True, type="primary"):
            reiniciar_tudo()
            st.rerun()
